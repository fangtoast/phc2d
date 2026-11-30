"""Re-score saved candidate pools under the configured surrogate strategies.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
import math
import os
import time
from datetime import datetime
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np
import yaml

from phc2d.data import load_forward_dataset
from phc2d.inverse.candidates import candidate_pool_from_record
from phc2d.inverse.config import (
    GenerativeInverseConfig,
    load_inverse_run_config,
)
from phc2d.inverse.generative.generator_loading import resolve_sample_run
from phc2d.inverse.generative.rerank_strategies import (
    build_rerank_strategy,
    rank_with_rerank_strategy,
    rerank_strategy_specs,
    selection_overlap,
)
from phc2d.inverse.generative.run_artifacts import (
    finalize_run_meta,
    write_history,
)
from phc2d.inverse.generative.training_config import (
    device_metadata_with_peak,
    resolve_runtime_device,
)
from phc2d.inverse.runtime_support import (
    _as_mapping,
    _to_jsonable,
    require_torch,
)
from phc2d.plot import plot_metric_report
from phc2d.runs import (
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_metrics,
    write_resolved_config,
    write_results,
)
from phc2d.training import (
    collect_device_metadata,
    reset_peak_gpu_memory,
)


def target_matrix_from_record(
    cfg: GenerativeInverseConfig,
    target_record: Mapping[str, Any],
    *,
    target_shape: tuple[int, int],
) -> np.ndarray:
    condition = _as_mapping(target_record.get("condition"))
    raw = condition.get(cfg.condition_target)
    if raw is None:
        raw = condition.get("target")
    arr = np.asarray(raw, dtype=np.float32)
    if arr.shape == target_shape:
        return arr
    if arr.size == int(np.prod(target_shape)):
        return arr.reshape(target_shape)
    raise ValueError(
        f"Target {target_record.get('target_id', '<unknown>')} condition cannot be reshaped "
        f"to {target_shape}: {arr.shape}"
    )


def resolve_rerank_candidates_path(cfg: GenerativeInverseConfig) -> Path:
    rerank_cfg = _as_mapping(cfg.rerank)
    configured = rerank_cfg.get("candidates_path") or rerank_cfg.get("source_candidates_path")
    if configured:
        path = Path(str(configured))
        if not path.is_file():
            raise FileNotFoundError(f"rerank.candidates_path not found: {path}")
        return path

    sample_run = resolve_sample_run(cfg)
    if sample_run is None:
        raise FileNotFoundError("Could not resolve inverse sample candidates; set rerank.candidates_path")
    return sample_run / "candidates.json"


def mean_numeric(rows: list[Mapping[str, Any]], key: str) -> float | None:
    values: list[float] = []
    for row in rows:
        value = row.get(key)
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if math.isfinite(number):
            values.append(number)
    return float(np.mean(values)) if values else None


def run_inverse_rerank(config_path: str | Path) -> Path:
    cfg = load_inverse_run_config(config_path)
    torch = require_torch()
    device_info = resolve_runtime_device(cfg, torch)
    rerank_cfg = _as_mapping(cfg.rerank)
    source_candidates_path = resolve_rerank_candidates_path(cfg)
    run_dir = make_run_dir(cfg.experiment_id, runs_dir=cfg.runs_dir, run_dir=cfg.run_dir)
    run_start = datetime.now().astimezone()
    run_meta = {
        "script": "phc2d inverse rerank",
        "config_path": str(cfg.source_path),
        "dataset_path": str(cfg.dataset_path),
        "experiment_id": cfg.experiment_id,
        "validation_boundary": "inverse_surrogate_rerank_no_mpb_meep",
        "source_candidates_path": str(source_candidates_path),
        "pid": os.getpid(),
        "start_timestamp": run_start.isoformat(),
        **collect_device_metadata(device_info, cfg.runtime),
    }
    logger = setup_logging(log_file=run_dir / "run.log", run_meta=run_meta)
    write_resolved_config(run_dir, cfg.to_resolved_yaml())
    ensure_figures_dir(run_dir)
    reset_peak_gpu_memory(device_info.torch_device, torch_module=torch)

    candidate_text = source_candidates_path.read_text(encoding="utf-8")
    try:
        payload = json.loads(candidate_text)
    except json.JSONDecodeError:
        payload = yaml.safe_load(candidate_text)
    targets = payload.get("targets", []) if isinstance(payload, Mapping) else []
    if not isinstance(targets, list) or not targets:
        raise ValueError(f"No target records found in {source_candidates_path}")

    requested_targets = rerank_cfg.get("n_targets", rerank_cfg.get("target_limit"))
    if requested_targets is not None:
        targets = targets[: max(1, min(int(requested_targets), len(targets)))]

    bundle = load_forward_dataset(cfg.dataset_path)
    target_shape = (int(bundle.nk), int(bundle.nb))
    first_candidates = candidate_pool_from_record(targets[0])
    candidate_dim = int(first_candidates.reshape(int(first_candidates.shape[0]), -1).shape[1])
    top_m = int(rerank_cfg.get("top_m", cfg.surrogate_top_m))
    strategy_specs = rerank_strategy_specs(cfg)
    strategy_runtimes = [
        build_rerank_strategy(
            cfg,
            strategy,
            candidate_dim=candidate_dim,
            target_shape=target_shape,
            torch=torch,
            device=device_info.torch_device,
        )
        for strategy in strategy_specs
    ]
    if not strategy_runtimes:
        raise ValueError("At least one rerank strategy is required")
    primary_strategy_id = str(rerank_cfg.get("primary_strategy", strategy_runtimes[0]["id"]))

    wall_start = time.perf_counter()
    target_records: list[dict[str, Any]] = []
    per_target_rows: list[dict[str, Any]] = []
    per_band_rows: list[dict[str, Any]] = []
    component_rows: list[dict[str, Any]] = []

    for local_pos, raw_target in enumerate(targets):
        target_record = dict(raw_target)
        target_id = str(target_record.get("target_id", f"target_{local_pos:06d}"))
        target_index = int(target_record.get("target_index", local_pos))
        candidates_np = candidate_pool_from_record(target_record)
        target_matrix = target_matrix_from_record(cfg, target_record, target_shape=target_shape)
        candidates_tensor = torch.as_tensor(candidates_np, dtype=torch.float32, device=device_info.torch_device)
        target_tensor = torch.as_tensor(target_matrix.reshape(-1), dtype=torch.float32, device=device_info.torch_device)
        strategy_rankings: dict[str, Any] = {}
        target_strategy_rows: list[dict[str, Any]] = []

        for strategy in strategy_runtimes:
            strategy_id = str(strategy["id"])
            rank_payload, rank_metrics, rows = rank_with_rerank_strategy(
                candidates=candidates_tensor,
                target=target_tensor,
                strategy=strategy,
                target_shape=target_shape,
                top_m=top_m,
                torch=torch,
                device_info=device_info,
            )
            selected_indices = [int(item) for item in rank_payload["selected_indices"].tolist()]
            ranked_indices = [int(item) for item in rank_payload["ranked_indices"].tolist()]
            strategy_rankings[strategy_id] = {
                "strategy_id": strategy_id,
                "strategy_kind": str(strategy["kind"]),
                "selected_indices": selected_indices,
                "ranked_indices": ranked_indices,
                "selected_errors": rank_payload["selected_errors"],
                "selected_surrogate_predictions": rank_payload["selected_predictions"],
                "surrogate_prediction_source": "weighted_strategy_surrogate_prediction",
                "surrogate_metrics": rank_metrics,
                "components": [
                    {
                        "kind": str(component["surrogate_cfg"].get("kind", "")),
                        "model_name": str(component["surrogate_cfg"].get("model_name", "")),
                        "input_repr": str(component["surrogate_cfg"].get("input_repr", "")),
                        "weight": float(component["weight"]),
                        "checkpoint_path": str(getattr(component["surrogate"], "checkpoint_path", "")),
                    }
                    for component in strategy["components"]
                ],
            }
            row = {
                "target_id": target_id,
                "target_index": target_index,
                "local_pos": int(local_pos),
                "strategy_id": strategy_id,
                "strategy_kind": str(strategy["kind"]),
                "candidate_count": int(candidates_np.shape[0]),
                "selected_indices": json.dumps(selected_indices, ensure_ascii=False),
                "ranked_indices": json.dumps(ranked_indices, ensure_ascii=False),
                **rank_metrics,
            }
            target_strategy_rows.append(row)
            for component_row in rows:
                component = dict(component_row)
                component["target_id"] = target_id
                component["target_index"] = target_index
                component_rows.append(component)
            for band_idx in range(int(bundle.nb)):
                per_band_rows.append(
                    {
                        "target_id": target_id,
                        "target_index": target_index,
                        "strategy_id": strategy_id,
                        "band_one_based": int(band_idx + 1),
                        "surrogate_mre_pct": float(rank_payload["best_per_band_mre_pct"][band_idx]),
                        "mae": float(rank_payload["best_per_band_mae"][band_idx]),
                        "rmse": float(rank_payload["best_per_band_rmse"][band_idx]),
                        "sample_count": int(bundle.nk),
                    }
                )

        baseline_indices: list[int] = []
        if primary_strategy_id in strategy_rankings:
            baseline_indices = [int(item) for item in strategy_rankings[primary_strategy_id]["selected_indices"]]
        elif strategy_rankings:
            first_ranking = next(iter(strategy_rankings.values()))
            baseline_indices = [int(item) for item in first_ranking.get("selected_indices", [])]
        for row in target_strategy_rows:
            selected = json.loads(str(row["selected_indices"]))
            row["selection_overlap_with_primary"] = selection_overlap(baseline_indices, [int(item) for item in selected])
            per_target_rows.append(row)

        primary = strategy_rankings.get(primary_strategy_id, next(iter(strategy_rankings.values())))
        target_record["strategy_rankings"] = strategy_rankings
        target_record["selected_indices"] = primary["selected_indices"]
        target_record["ranked_indices"] = primary["ranked_indices"]
        target_record["selected_surrogate_predictions"] = primary["selected_surrogate_predictions"]
        target_record["surrogate_metrics"] = dict(primary["surrogate_metrics"])
        target_record["surrogate_metrics"]["strategy_id"] = str(primary.get("strategy_id", primary_strategy_id))
        target_records.append(target_record)

    strategy_rows: list[dict[str, Any]] = []
    for strategy in strategy_runtimes:
        strategy_id = str(strategy["id"])
        rows = [row for row in per_target_rows if row["strategy_id"] == strategy_id]
        selected_sets = [json.loads(str(row["selected_indices"])) for row in rows]
        unique_selected = {
            (str(row["target_id"]), int(index))
            for row, selected in zip(rows, selected_sets)
            for index in selected
        }
        strategy_rows.append(
            {
                "strategy_id": strategy_id,
                "strategy_kind": str(strategy["kind"]),
                "target_count": int(len(rows)),
                "selected_candidate_count": int(sum(len(selected) for selected in selected_sets)),
                "unique_target_candidate_count": int(len(unique_selected)),
                "best_of_k_surrogate_mre_bands_2_10_pct": mean_numeric(
                    rows, "best_of_k_surrogate_mre_bands_2_10_pct"
                ),
                "best_of_k_surrogate_mre_bands_1_10_pct": mean_numeric(
                    rows, "best_of_k_surrogate_mre_bands_1_10_pct"
                ),
                "best_of_k_surrogate_mre_full": mean_numeric(rows, "best_of_k_surrogate_mre_full"),
                "surrogate_ranking_time_s": mean_numeric(rows, "surrogate_ranking_time_s"),
                "inference_time_per_sample_ms": mean_numeric(rows, "inference_time_per_sample_ms"),
                "selection_overlap_with_primary": mean_numeric(rows, "selection_overlap_with_primary"),
            }
        )

    aggregate_band_rows: list[dict[str, Any]] = []
    for strategy in strategy_runtimes:
        strategy_id = str(strategy["id"])
        rows = [row for row in per_band_rows if row["strategy_id"] == strategy_id]
        for band_idx in range(int(bundle.nb)):
            band_rows = [row for row in rows if int(row["band_one_based"]) == band_idx + 1]
            aggregate_band_rows.append(
                {
                    "strategy_id": strategy_id,
                    "band_one_based": int(band_idx + 1),
                    "surrogate_mre_pct": mean_numeric(band_rows, "surrogate_mre_pct"),
                    "mae": mean_numeric(band_rows, "mae"),
                    "rmse": mean_numeric(band_rows, "rmse"),
                    "sample_count": int(sum(int(row["sample_count"]) for row in band_rows)),
                }
            )

    strategy_payload = {
        "version": 2,
        "kind": "inverse_surrogate_rerank_candidates",
        "source_candidates_path": str(source_candidates_path),
        "dataset_path": str(cfg.dataset_path),
        "validation_boundary": "inverse_surrogate_rerank_no_mpb_meep",
        "target_shape": list(target_shape),
        "top_m": int(top_m),
        "primary_strategy": primary_strategy_id,
        "strategies": [
            {
                "strategy_id": str(strategy["id"]),
                "strategy_kind": str(strategy["kind"]),
                "components": [
                    {
                        "kind": str(component["surrogate_cfg"].get("kind", "")),
                        "model_name": str(component["surrogate_cfg"].get("model_name", "")),
                        "input_repr": str(component["surrogate_cfg"].get("input_repr", "")),
                        "weight": float(component["weight"]),
                        "checkpoint_path": str(getattr(component["surrogate"], "checkpoint_path", "")),
                    }
                    for component in strategy["components"]
                ],
            }
            for strategy in strategy_runtimes
        ],
        "targets": target_records,
    }
    (run_dir / "strategy_candidates.json").write_text(
        json.dumps(_to_jsonable(strategy_payload), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    write_history(run_dir / "rerank_leaderboard.csv", strategy_rows)
    write_history(run_dir / "per_strategy_metrics.csv", strategy_rows)
    write_history(run_dir / "per_target_strategy_metrics.csv", per_target_rows)
    write_history(run_dir / "per_band_surrogate_metrics.csv", aggregate_band_rows)
    write_history(run_dir / "per_target_band_surrogate_metrics.csv", per_band_rows)
    write_history(run_dir / "component_metrics.csv", component_rows)
    write_history(
        run_dir / "history.csv",
        [
            {
                "stage": "rerank",
                "targets": int(len(target_records)),
                "strategy_count": int(len(strategy_runtimes)),
                "top_m": int(top_m),
                "wall_time_total_s": float(time.perf_counter() - wall_start),
            }
        ],
    )

    primary_rows = [row for row in strategy_rows if row["strategy_id"] == primary_strategy_id]
    primary_metrics = dict(primary_rows[0]) if primary_rows else dict(strategy_rows[0])
    metrics_payload = {
        "status": "ok",
        "stage": "inverse_surrogate_rerank",
        "validation_boundary": "inverse_surrogate_rerank_no_mpb_meep",
        "targets": int(len(target_records)),
        "strategy_count": int(len(strategy_runtimes)),
        "top_m": int(top_m),
        "primary_strategy": primary_strategy_id,
        "strategy_candidates_path": "strategy_candidates.json",
        "wall_time_total_s": float(time.perf_counter() - wall_start),
        **{f"primary_{key}": value for key, value in primary_metrics.items() if key not in {"strategy_id", "strategy_kind"}},
        **device_metadata_with_peak(device_info, torch),
    }
    write_metrics(run_dir, metrics_payload)
    write_results(
        run_dir,
        {
            "action": "inverse rerank",
            "stage": "inverse_surrogate_rerank",
            "run_dir": str(run_dir),
            "experiment_id": cfg.experiment_id,
            "dataset_path": str(cfg.dataset_path),
            "source_candidates_path": str(source_candidates_path),
            "strategy_candidates_path": "strategy_candidates.json",
            "rerank_leaderboard_path": "rerank_leaderboard.csv",
            "per_strategy_metrics_path": "per_strategy_metrics.csv",
            "per_target_strategy_metrics_path": "per_target_strategy_metrics.csv",
            "per_band_surrogate_metrics_path": "per_band_surrogate_metrics.csv",
            "validation_boundary": "inverse_surrogate_rerank_no_mpb_meep",
            "surrogate_side_no_mpb_meep": True,
        },
    )
    try:
        plot_metric_report(metrics_payload, run_dir / "figures" / "metrics.png", title="inverse rerank metrics")
    except Exception:
        logger.warning("Could not write inverse rerank metric figure.")
    run_meta.update(metrics_payload)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    logger.info("Inverse rerank finished: %s", run_dir)
    return run_dir

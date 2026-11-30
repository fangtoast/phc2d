"""Evaluate the post-repair promotion gate and its supporting evidence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.data import load_forward_dataset
from phc2d.inverse.config import config_mapping as _mapping
from phc2d.inverse.config import load_inverse_run_config
from phc2d.inverse.selection import a2_candidate_band_mre
from phc2d.surrogates import predict_bands_torch
from phc2d.workflows.inverse.generator_comparison import stage_configs
from phc2d.workflows.inverse.generator_comparison.artifacts import read_csv as _read_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_csv as _write_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    postrepair_variants as _postrepair_variants,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_screen import (
    _postrepair_selected_rows,
)
from phc2d.workflows.inverse.generator_comparison.protocol import POSTREPAIR_EVIDENCE_STATUS
from phc2d.workflows.inverse.generator_comparison.statistics import _mean_ci, _spearman_permutation


def run_a2_postrepair_promote(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Aggregate the pilot, add common-FNO diagnostics, and retain the FNO reference."""

    from phc2d.inverse.runtime_support import require_torch as _require_torch
    from phc2d.inverse.surrogate_runtime import build_surrogate as _build_surrogate
    from phc2d.training import resolve_device

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    replay_dir = run / "pilot_replay"
    metrics_path = replay_dir / "metrics.json"
    if not metrics_path.is_file():
        raise FileNotFoundError("pilot_replay/metrics.json is required before promotion")
    replay_metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    if str(replay_metrics.get("replay_backend")) != "real_mpb":
        raise RuntimeError("post-repair promotion requires replay_backend=real_mpb")
    if int(replay_metrics.get("targets", 0)) != 20:
        raise RuntimeError("post-repair promotion requires complete 20-target coverage")
    if float(replay_metrics.get("mpb_replay_success_rate", 0.0)) != 1.0:
        raise RuntimeError("post-repair promotion requires solver success rate 1.0")

    selected_rows = _postrepair_selected_rows(run)
    selected_ids = [str(item["variant_id"]) for item in selected_rows]
    target_rows = _read_csv(replay_dir / "per_target_replay_metrics.csv")
    if len(target_rows) != 20 * len(selected_ids):
        raise RuntimeError("post-repair pilot target/strategy coverage is incomplete")
    replay_by_key = {
        (str(row["strategy_id"]), int(row["target_index"])): row for row in target_rows
    }
    candidates = json.loads(
        (run / "screen" / "strategy_candidates.json").read_text(encoding="utf-8")
    )
    pilot_indices = set(
        json.loads((run / "pilot_target_manifest.json").read_text(encoding="utf-8"))[
            "target_indices"
        ]
    )

    variants = {str(item["id"]): item for item in _postrepair_variants(cfg)}
    first_variant = variants[selected_ids[0]]
    first_checkpoint = {
        "epoch": int(selected_rows[0]["epoch"]),
        "path": str(selected_rows[0]["selected_checkpoint_path"]),
    }
    common_config_payload = stage_configs.postrepair_checkpoint_eval_config(
        cfg,
        variant=first_variant,
        checkpoint=first_checkpoint,
        run_dir=run / "common_fno_diagnostic",
    )
    common_entry = {
        key: value
        for key, value in _mapping(
            cfg.get("common_diagnostic_ranker"),
            name="common_diagnostic_ranker",
        ).items()
        if key not in {"sha256", "read_only", "id", "k_path_sha256"}
    }
    common_config_payload["surrogate"] = common_entry
    common_config_path = run / "common_fno_diagnostic.yaml"
    common_config_path.write_text(
        yaml.safe_dump(common_config_payload, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    inverse_cfg = load_inverse_run_config(common_config_path)
    torch = _require_torch()
    device_info = resolve_device(inverse_cfg.runtime, torch_module=torch)
    bundle = load_forward_dataset(inverse_cfg.dataset_path)
    candidate_dim = int(np.asarray(bundle.rho).reshape(len(bundle.rho), -1).shape[1])
    common_surrogate = _build_surrogate(
        inverse_cfg,
        input_dim=candidate_dim,
        target_shape=tuple(int(item) for item in np.asarray(bundle.Wh).shape[1:]),
        torch=torch,
        device=device_info.torch_device,
    )
    lineage = _read_csv(run / "candidate_lineage.csv")
    membership: dict[tuple[int, str], set[int]] = {}
    for row in lineage:
        membership.setdefault((int(row["target_index"]), str(row["variant_id"])), set()).add(
            int(row["union_candidate_index"])
        )

    detailed: list[dict[str, Any]] = []
    common_overlap_rows: list[dict[str, Any]] = []
    for target in candidates["targets"]:
        target_index = int(target["target_index"])
        if target_index not in pilot_indices:
            continue
        pool = np.asarray(target["candidates"], dtype=np.float32)
        pool_tensor = torch.as_tensor(pool, dtype=torch.float32, device=device_info.torch_device)
        common_prediction = predict_bands_torch(common_surrogate, pool_tensor, no_grad=True).detach().cpu().numpy()
        target_matrix = np.asarray(bundle.Wh[target_index], dtype=np.float32)
        common_errors = a2_candidate_band_mre(common_prediction, target_matrix)
        for variant_id in selected_ids:
            ranking = _mapping(
                target["strategy_rankings"][variant_id],
                name=f"strategy_rankings.{variant_id}",
            )
            selected_indices = [int(item) for item in ranking["selected_indices"]]
            primary_predictions = np.asarray(
                ranking["selected_surrogate_predictions"],
                dtype=np.float32,
            )
            primary_errors = a2_candidate_band_mre(primary_predictions, target_matrix)
            common_selected_errors = common_errors[np.asarray(selected_indices, dtype=np.int64)]
            replay = replay_by_key[(variant_id, target_index)]
            replay_mre = float(replay["best_of_k_replay_mre_bands_2_10_pct"])
            primary_mre = float(np.min(primary_errors) * 100.0)
            common_mre = float(np.min(common_selected_errors) * 100.0)
            detailed.append(
                {
                    "variant_id": variant_id,
                    "target_index": target_index,
                    "replay_mre_pct": replay_mre,
                    "primary_surrogate_mre_pct": primary_mre,
                    "common_fno_mre_pct": common_mre,
                    "primary_replay_gap_pct": replay_mre - primary_mre,
                    "common_fno_replay_gap_pct": replay_mre - common_mre,
                }
            )
            arm_indices = membership[(target_index, variant_id)]
            primary_ranked = [
                int(item) for item in ranking["ranked_indices"] if int(item) in arm_indices
            ]
            common_ranked = sorted(arm_indices, key=lambda item: float(common_errors[item]))
            common_top = common_ranked[: int(_protocol(cfg)["replay_top_m"])]
            primary_top = primary_ranked[: int(_protocol(cfg)["replay_top_m"])]
            common_overlap_rows.append(
                {
                    "comparison": "primary_vs_common_fno",
                    "target_index": target_index,
                    "variant_id": variant_id,
                    "reference_id": "common_fno_diagnostic",
                    "top_m_overlap_count": len(set(primary_top) & set(common_top)),
                    "top_m_overlap_fraction": float(
                        len(set(primary_top) & set(common_top))
                        / max(len(set(primary_top) | set(common_top)), 1)
                    ),
                    "paired_rank_spearman": _spearman_permutation(
                        primary_ranked,
                        common_ranked,
                    ),
                }
            )
    _write_csv(replay_dir / "primary_common_per_target_metrics.csv", detailed)
    existing_overlap = _read_csv(run / "selection_overlap.csv")
    _write_csv(run / "selection_overlap.csv", [*existing_overlap, *common_overlap_rows])

    statistics = _mapping(cfg.get("statistics"), name="statistics")
    seed = int(statistics.get("bootstrap_seed", 0))
    iterations = int(statistics.get("bootstrap_iterations", 10_000))
    selection_by_id = {str(row["variant_id"]): row for row in selected_rows}
    replay_strategy_by_id = {
        str(row["strategy_id"]): row
        for row in _read_csv(replay_dir / "per_strategy_replay_metrics.csv")
    }
    reference_id = str(_mapping(cfg["promotion"], name="promotion")["reference_id"])
    reference_by_target = {
        int(row["target_index"]): float(row["replay_mre_pct"])
        for row in detailed
        if str(row["variant_id"]) == reference_id
    }
    aggregate: list[dict[str, Any]] = []
    for variant_id in selected_ids:
        rows = [row for row in detailed if str(row["variant_id"]) == variant_id]
        replay_values = [float(row["replay_mre_pct"]) for row in rows]
        ci_low, ci_high = _mean_ci(replay_values, seed=seed, iterations=iterations)
        paired_deltas = [
            float(row["replay_mre_pct"]) - reference_by_target[int(row["target_index"])]
            for row in rows
        ]
        paired_ci_low, paired_ci_high = _mean_ci(
            paired_deltas,
            seed=seed,
            iterations=iterations,
        )
        selected = selection_by_id[variant_id]
        sample_metrics = json.loads(
            (run / "candidate_pools" / variant_id / "metrics.json").read_text(
                encoding="utf-8"
            )
        )
        allocated_replay_time = float(
            replay_strategy_by_id[variant_id]["mpb_replay_time_s"]
        )
        total_runtime = (
            float(sample_metrics["wall_time_total_s"])
            + float(selected["common_fno_diagnostic_ranking_time_s"])
            + allocated_replay_time
        )
        aggregate.append(
            {
                "variant_id": variant_id,
                "role_group": str(selected["role_group"]),
                "target_count": len(rows),
                "replay_mre_mean_pct": float(np.mean(replay_values)),
                "replay_mre_ci_low_pct": ci_low,
                "replay_mre_ci_high_pct": ci_high,
                "paired_replay_delta_vs_fno_mean_pct": float(np.mean(paired_deltas)),
                "paired_replay_delta_vs_fno_ci_low_pct": paired_ci_low,
                "paired_replay_delta_vs_fno_ci_high_pct": paired_ci_high,
                "primary_surrogate_mre_mean_pct": float(
                    np.mean([float(row["primary_surrogate_mre_pct"]) for row in rows])
                ),
                "common_fno_mre_mean_pct": float(
                    np.mean([float(row["common_fno_mre_pct"]) for row in rows])
                ),
                "primary_replay_gap_mean_pct": float(
                    np.mean([float(row["primary_replay_gap_pct"]) for row in rows])
                ),
                "common_fno_replay_gap_mean_pct": float(
                    np.mean([float(row["common_fno_replay_gap_pct"]) for row in rows])
                ),
                "solver_success_rate": 1.0,
                "candidate_sampling_time_s": float(sample_metrics["candidate_sampling_time_s"]),
                "primary_surrogate_ranking_time_s": float(
                    sample_metrics["surrogate_ranking_time_s"]
                ),
                "common_fno_diagnostic_ranking_time_s": float(
                    selected["common_fno_diagnostic_ranking_time_s"]
                ),
                "allocated_mpb_replay_time_s": allocated_replay_time,
                "shared_mpb_wall_time_s": float(replay_metrics["mpb_replay_time_s"]),
                "total_runtime_s": total_runtime,
                "peak_gpu_memory_mb": float(sample_metrics["peak_gpu_memory_mb"]),
            }
        )
    _write_csv(run / "pilot_replay_metrics.csv", aggregate)

    reference = next(row for row in aggregate if str(row["variant_id"]) == reference_id)
    challengers = [row for row in aggregate if str(row["variant_id"]) != reference_id]
    if challengers:
        replay_best = min(challengers, key=lambda row: float(row["replay_mre_mean_pct"]))
        overlap = [
            row
            for row in challengers
            if float(row["replay_mre_ci_low_pct"]) <= float(replay_best["replay_mre_ci_high_pct"])
            and float(row["replay_mre_ci_high_pct"]) >= float(replay_best["replay_mre_ci_low_pct"])
        ]
        best_challenger = min(
            overlap,
            key=lambda row: (
                max(
                    abs(float(row["primary_replay_gap_mean_pct"])),
                    abs(float(row["common_fno_replay_gap_mean_pct"])),
                ),
                -float(row["solver_success_rate"]),
                float(row["total_runtime_s"]),
            ),
        )
    else:
        best_challenger = None
    supports_replacement = bool(
        best_challenger is not None
        and float(best_challenger["replay_mre_mean_pct"])
        < float(reference["replay_mre_mean_pct"])
    )
    blocked_ids = [
        str(item["variant_id"])
        for item in json.loads(
            (run / "validation_selected_checkpoints.json").read_text(encoding="utf-8")
        )["variants"]
        if str(item["selection_status"]) != "selected"
    ]
    promotion_cfg = _mapping(cfg.get("promotion"), name="promotion")
    decision = {
        "version": 2,
        "status": "pass",
        "evidence_status": POSTREPAIR_EVIDENCE_STATUS,
        "reference_id": reference_id,
        "reference_retained": True,
        "reference": reference,
        "best_challenger": best_challenger,
        "blocked_candidate_health_ids": blocked_ids,
        "supports_replacing_fno": supports_replacement,
        "conclusion": (
            f"pilot evidence supports challenger {best_challenger['variant_id']}"
            if supports_replacement and best_challenger is not None
            else str(promotion_cfg["no_replacement_message"])
        ),
        "formal_or_multiseed_authorized": False,
        "automatic_100_target_expansion_authorized": False,
    }
    _atomic_json(run / "promotion_decision.json", decision)
    return run

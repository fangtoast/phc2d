"""Select forward checkpoints on the prespecified validation protocol.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import time
from dataclasses import replace
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.data import load_forward_dataset
from phc2d.forward.config import ForwardRunConfig
from phc2d.forward.evaluation.band_errors import compute_per_band_metrics
from phc2d.forward.evaluation.native import evaluate_forward_config
from phc2d.forward.inference import registered_model_params
from phc2d.forward.native_dataset import load_arrays
from phc2d.forward.training.native import fit_forward_config
from phc2d.forward.training.run_context import (
    finalize_run_meta,
    prepare_run,
    require_torch,
    resolve_runtime_device,
)
from phc2d.models import build_model
from phc2d.plot.forward_metrics import save_metric_figure
from phc2d.runs import (
    write_metrics,
    write_resolved_config,
    write_results,
)
from phc2d.training import collect_device_metadata
from phc2d.workflows.forward.benchmark.evidence import (
    load_json_payload,
    write_case_json,
    write_rows_csv,
)
from phc2d.workflows.forward.benchmark.protocol import (
    as_mapping,
    canonical_json,
    case_config_hash,
    identity_payload,
    parse_benchmark_cases,
    sha256,
)
from phc2d.workflows.forward.benchmark.protocol import (
    dataset_hash as _dataset_hash,
)
from phc2d.workflows.forward.benchmark.protocol import (
    split_signature as _split_signature,
)


def mean_std(values: list[float]) -> tuple[float, float]:
    """Return the strict three-seed summary used by A1 reports."""

    if not values:
        return (float("nan"), float("nan"))
    return (float(np.mean(values)), float(np.std(values, ddof=1)) if len(values) > 1 else 0.0)


def run_forward_fair_selection(config: ForwardRunConfig, raw: Mapping[str, Any]) -> Path:
    """Run a validation-selected forward matrix without test-driven LR choice."""

    wall_start = time.perf_counter()
    torch, _, _ = require_torch()
    device_info = resolve_runtime_device(config, torch)
    run_dir, logger, run_meta = prepare_run(config, action="forward fair benchmark", run_dir_override=config.run_dir, device_info=device_info)
    write_resolved_config(run_dir, config.to_resolved_yaml())
    cases = parse_benchmark_cases(config, raw)
    if not cases:
        raise ValueError("Fair forward benchmark requires an explicit benchmark matrix.")
    seeds = tuple(int(item) for item in config.seeds)
    learning_rates = tuple(float(item) for item in config.learning_rates) or (float(config.learning_rate),)
    if len(seeds) != 3:
        raise ValueError("Fair forward benchmark requires exactly three configured seeds.")
    bundle = load_forward_dataset(config.dataset_path)
    dataset_hash = _dataset_hash(config.dataset_path)
    split_signature = _split_signature(bundle)
    fair_cfg = as_mapping(raw.get("fair_selection"), name="fair_selection")
    expected_hash = fair_cfg.get("expected_dataset_sha256")
    if expected_hash and str(expected_hash) != dataset_hash:
        raise ValueError("Fair forward benchmark dataset hash does not match the frozen protocol.")
    expected_sizes = as_mapping(fair_cfg.get("expected_split_sizes"), name="fair_selection.expected_split_sizes")
    actual_sizes = {"train": len(bundle.idx_train), "val": len(bundle.idx_val), "test": len(bundle.idx_test)}
    if expected_sizes and any(int(expected_sizes[name]) != actual_sizes[name] for name in actual_sizes):
        raise ValueError("Fair forward benchmark split sizes do not match the frozen protocol.")
    validation_rows: list[dict[str, Any]] = []
    selections: list[dict[str, Any]] = []
    test_rows: list[dict[str, Any]] = []
    per_band_rows: list[dict[str, Any]] = []
    model_identity_rows: list[dict[str, Any]] = []

    for case_index, case in enumerate(cases, start=1):
        model_name = str(case["model"])
        input_repr = str(case["input_repr"])
        output_target = str(case.get("output_target", config.representation.output_target))
        model_params = registered_model_params(model_name, dict(case.get("model_params", {})))
        representation = replace(config.representation, input_repr=input_repr, output_target=output_target)
        base_case_id = f"{input_repr}_{model_name}_{case_index}"
        lr_rows: dict[float, list[dict[str, Any]]] = {}
        for learning_rate in learning_rates:
            for seed in seeds:
                case_id = f"{base_case_id}_lr{learning_rate:.0e}_seed{seed}".replace("-", "m")
                train_config = replace(
                    config,
                    experiment_id=f"{config.experiment_id}_{case_id}", representation=representation,
                    model_name=model_name, model_params=model_params, seed=seed, learning_rate=learning_rate,
                    eval_split="val", run_dir=run_dir / "cases" / case_id / "train",
                )
                train_dir = fit_forward_config(train_config, run_dir_override=train_config.run_dir)
                metrics = load_json_payload(train_dir / "metrics.json")
                row = {
                    "phase": "validation", "base_case_id": base_case_id, "case_id": case_id,
                    "model": model_name, "input_repr": input_repr, "output_target": output_target,
                    "seed": seed, "learning_rate": learning_rate, "checkpoint_path": str(train_dir / "model.pt"),
                    "train_run_dir": str(train_dir), "dataset_hash": dataset_hash, "split_signature": split_signature,
                    **metrics,
                }
                validation_rows.append(row)
                lr_rows.setdefault(learning_rate, []).append(row)
        candidates = []
        for learning_rate, rows in lr_rows.items():
            valid = [row for row in rows if row.get("avg_MRE_bands_2_10_pct") is not None]
            if len(valid) != len(seeds):
                continue
            mean, std = mean_std([float(row["avg_MRE_bands_2_10_pct"]) for row in valid])
            candidates.append((mean, learning_rate, std, valid))
        if not candidates:
            raise RuntimeError(f"No complete three-seed validation candidate for {base_case_id}.")
        mean, selected_lr, std, selected_rows = min(candidates, key=lambda item: item[0])
        selection = {
            "base_case_id": base_case_id, "model": model_name, "input_repr": input_repr,
            "output_target": output_target, "selected_learning_rate": selected_lr,
            "selection_metric": "avg_MRE_bands_2_10_pct", "validation_mean": mean,
            "validation_std": std, "seed_count": len(selected_rows),
            "selection_split": "val", "final_evaluation_split": "test",
            "checkpoint_paths": [row["checkpoint_path"] for row in selected_rows],
        }
        selections.append(selection)
        for selected in selected_rows:
            test_config = replace(
                config, experiment_id=f"{config.experiment_id}_{selected['case_id']}_test",
                representation=representation, model_name=model_name, model_params=model_params,
                seed=int(selected["seed"]), learning_rate=selected_lr, eval_split="test",
                checkpoint_path=Path(str(selected["checkpoint_path"])), run_dir=run_dir / "cases" / str(selected["case_id"]) / "test",
            )
            test_dir = evaluate_forward_config(test_config, run_dir_override=test_config.run_dir)
            metrics = load_json_payload(test_dir / "metrics.json")
            _, x, y = load_arrays(test_config)
            identity_model = build_model(model_name, input_shape=tuple(int(value) for value in x.shape[1:]), output_shape=tuple(int(value) for value in y.shape[1:]), **model_params)
            model_identity = identity_payload(model_name, identity_model, model_params=model_params, config_hash=case_config_hash(test_config), split_hash=sha256(canonical_json(split_signature)), dataset_hash=dataset_hash)
            test_row = {**selected, "phase": "test", "test_run_dir": str(test_dir), **metrics, **model_identity}
            test_rows.append(test_row)
            model_identity_rows.append({"base_case_id": base_case_id, "seed": int(selected["seed"]), "learning_rate": selected_lr, **model_identity})
            arrays = load_json_payload(test_dir / "results.json").get("band_array_artifacts", {})
            target_path = arrays.get("target_bands")
            pred_path = arrays.get("surrogate_pred_bands")
            if target_path and pred_path:
                target_file = Path(str(target_path.get("path"))) if isinstance(target_path, Mapping) else Path(str(target_path))
                pred_file = Path(str(pred_path.get("path"))) if isinstance(pred_path, Mapping) else Path(str(pred_path))
                if not target_file.is_absolute():
                    target_file = test_dir / target_file
                if not pred_file.is_absolute():
                    pred_file = test_dir / pred_file
                per_band_rows.extend(
                    {"base_case_id": base_case_id, "model": model_name, "seed": int(selected["seed"]), "learning_rate": selected_lr, "evaluation_split": "test", **row}
                    for row in compute_per_band_metrics(np.load(target_file), np.load(pred_file), floor=config.relative_error_floor)
                )

    summary_rows: list[dict[str, Any]] = []
    for selection in selections:
        rows = [row for row in test_rows if row["base_case_id"] == selection["base_case_id"]]
        if len(rows) != 3:
            raise RuntimeError(f"Selected test aggregation for {selection['base_case_id']} does not have n=3.")
        summary = {**selection, "evaluation_split": "test", "n_seeds": len(rows)}
        for metric in ("avg_MRE_bands_2_10_pct", "mae", "rmse", "train_time_s", "eval_time_s", "inference_time_per_sample_ms", "throughput_samples_per_s", "parameter_count", "peak_gpu_memory_mb"):
            values = [float(row[metric]) for row in rows if row.get(metric) is not None]
            if len(values) == len(rows):
                summary[f"{metric}_mean"], summary[f"{metric}_std"] = mean_std(values)
        summary_rows.append(summary)
    write_rows_csv(run_dir / "validation_history.csv", validation_rows)
    write_rows_csv(run_dir / "history.csv", test_rows)
    write_rows_csv(run_dir / "leaderboard.csv", summary_rows)
    write_rows_csv(run_dir / "per_band_metrics.csv", per_band_rows)
    write_case_json(run_dir / "validation_selection_manifest.json", {"protocol": "validation_selected_lr_v1", "selections": selections})
    write_case_json(run_dir / "integrity_summary.json", {"dataset_hash": dataset_hash, "split_signature": split_signature, "selection_split": "val", "test_split": "test", "all_summary_rows_n3": all(row["n_seeds"] == 3 for row in summary_rows), "test_driven_selection": False})
    write_case_json(run_dir / "model_identity_summary.json", {"identity_rows": model_identity_rows})
    metrics = {"status": "ok", "stage": "forward_a1_fair_selection", "case_count": len(summary_rows), "wall_time_total_s": float(time.perf_counter() - wall_start), **collect_device_metadata(device_info, config.runtime)}
    write_metrics(run_dir, metrics)
    write_results(run_dir, {"status": "ok", "stage": "forward_a1_fair_selection", "neural_surrogate_no_mpb_meep": True, "test_driven_selection": False, "run_dir": str(run_dir)})
    save_metric_figure(run_dir, metrics)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    logger.info("Finished validation-selected forward fair benchmark: %s", run_dir)
    return run_dir

"""Train generator variants and evaluate objective-bridge checkpoints."""

from __future__ import annotations

import csv
import json
import math
import time
from dataclasses import replace
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import yaml

from phc2d.data import load_forward_dataset
from phc2d.inverse.config import config_mapping as _mapping
from phc2d.inverse.config import load_inverse_run_config
from phc2d.inverse.runtime_support import learning_rate_label as _lr_label
from phc2d.inverse.selection import (
    a2_candidate_band_mre,
    continuous_candidate_diagnostics,
    select_separated_binary_candidates,
)
from phc2d.surrogates import predict_bands_torch
from phc2d.workflows.inverse.generator_comparison import stage_configs
from phc2d.workflows.inverse.generator_comparison.artifacts import write_csv as _write_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    evidence_status as _evidence_status,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_objective_bridge as _is_objective_bridge,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_objective_bridge_test625 as _is_objective_bridge_test625,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    sha256_file as _sha256_file,
)
from phc2d.workflows.inverse.generator_comparison.protocol import TRAINABLE_METHODS


def _evaluate_checkpoint(
    config_path: Path,
    checkpoint_path: Path,
    *,
    target_limit: int | None = None,
    warm_start_path: Path | None = None,
    diagnostic_surrogate_cfg: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    from phc2d.inverse.generative.targets import load_targets as _load_targets
    from phc2d.inverse.generator_runtime import TrainedConditionalGenerator
    from phc2d.inverse.runtime_support import require_torch as _require_torch
    from phc2d.inverse.surrogate_runtime import build_surrogate as _build_surrogate
    from phc2d.training import resolve_device, synchronize_device

    inverse_cfg = load_inverse_run_config(config_path)
    torch = _require_torch()
    device_info = resolve_device(inverse_cfg.runtime, torch_module=torch)
    device = device_info.torch_device
    bundle = load_forward_dataset(inverse_cfg.dataset_path)
    indices, all_targets, candidate_dim, _ = _load_targets(inverse_cfg)
    if target_limit is not None:
        indices = indices[: int(target_limit)]
    generator = TrainedConditionalGenerator(inverse_cfg, checkpoint_path, torch=torch, device=device)
    parameter_count = int(sum(int(parameter.numel()) for parameter in generator.net.parameters()))
    target_shape = tuple(int(item) for item in np.asarray(all_targets).shape[1:])
    surrogate = _build_surrogate(
        inverse_cfg,
        input_dim=int(candidate_dim),
        target_shape=target_shape,
        torch=torch,
        device=device,
    )
    objective = _mapping(inverse_cfg.ranking.get("objective"), name="inverse.ranking.objective")
    secondary_entry = _mapping(objective.get("secondary_surrogate"), name="secondary_surrogate")
    diagnostic_surrogate = None
    resolved_diagnostic = dict(diagnostic_surrogate_cfg or secondary_entry)
    if resolved_diagnostic:
        diagnostic_cfg = replace(inverse_cfg, surrogate=resolved_diagnostic)
        diagnostic_surrogate = _build_surrogate(
            diagnostic_cfg,
            input_dim=int(candidate_dim),
            target_shape=target_shape,
            torch=torch,
            device=device,
        )
    minimum_hamming = 1.0 / float(np.asarray(bundle.rho).reshape(len(bundle.rho), -1).shape[1])
    errors: list[float] = []
    diagnostic_errors: list[float] = []
    cross_gaps: list[float] = []
    validity: list[float] = []
    unique: list[float] = []
    hamming: list[float] = []
    continuous_std: list[float] = []
    threshold_margin_fraction: list[float] = []
    mode_separation: list[float] = []
    sampling_times: list[float] = []
    primary_ranking_times: list[float] = []
    diagnostic_ranking_times: list[float] = []
    started = time.perf_counter()
    for index in indices:
        target = np.asarray(bundle.Wh[int(index)], dtype=np.float32)
        condition = torch.as_tensor(target.reshape(-1), dtype=torch.float32, device=device)
        sample_started = time.perf_counter()
        raw = generator.sample_tensor(condition, target_id=f"val_{int(index)}", target_index=int(index))
        synchronize_device(device, torch_module=torch)
        sampling_times.append(float(time.perf_counter() - sample_started))
        raw_array = raw.detach().cpu().numpy()
        candidates, metrics = select_separated_binary_candidates(
            raw_array,
            threshold=float(inverse_cfg.threshold),
            minimum_hamming=minimum_hamming,
        )
        mode_count = max(1, int(getattr(generator.net, "mode_count", 1)))
        continuous = continuous_candidate_diagnostics(
            raw_array,
            threshold=float(inverse_cfg.threshold),
            mode_count=mode_count,
        )
        continuous_std.append(float(continuous["continuous_candidate_std"]))
        threshold_margin_fraction.append(float(continuous["threshold_margin_fraction"]))
        mode_separation.append(float(continuous["mode_center_separation"]))
        if candidates.size == 0:
            errors.append(float("inf"))
            diagnostic_errors.append(float("inf"))
            cross_gaps.append(float("inf"))
        else:
            candidate_tensor = torch.as_tensor(candidates, dtype=torch.float32, device=device)
            primary_started = time.perf_counter()
            prediction = predict_bands_torch(surrogate, candidate_tensor, no_grad=True)
            synchronize_device(device, torch_module=torch)
            primary_ranking_times.append(float(time.perf_counter() - primary_started))
            primary_errors = a2_candidate_band_mre(prediction.detach().cpu().numpy(), target)
            best_index = int(np.argmin(primary_errors))
            synchronize_device(device, torch_module=torch)
            errors.append(float(primary_errors[best_index]))
            if diagnostic_surrogate is None:
                diagnostic_errors.append(float(primary_errors[best_index]))
                cross_gaps.append(0.0)
            else:
                diagnostic_started = time.perf_counter()
                diagnostic_prediction = predict_bands_torch(diagnostic_surrogate, candidate_tensor, no_grad=True)
                synchronize_device(device, torch_module=torch)
                diagnostic_ranking_times.append(float(time.perf_counter() - diagnostic_started))
                common_errors = a2_candidate_band_mre(
                    diagnostic_prediction.detach().cpu().numpy(),
                    target,
                )
                diagnostic_errors.append(float(common_errors[best_index]))
                cross_gaps.append(
                    float(abs(float(common_errors[best_index]) - float(primary_errors[best_index])))
                )
        validity.append(float(metrics["validity_rate"]))
        unique.append(float(metrics["effective_unique_k"]))
        hamming.append(float(metrics["hamming_mean"]))
    latent_weight_change = 0.0
    if warm_start_path is not None:
        warm_payload = torch.load(warm_start_path, map_location="cpu", weights_only=False)
        checkpoint_payload = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
        warm_state = warm_payload["state_dict"]
        checkpoint_state = checkpoint_payload["state_dict"]
        latent_dim = int(checkpoint_payload.get("latent_dim", 0))
        if latent_dim > 0 and "decoder" in checkpoint_state:
            warm_weight = warm_state["decoder"]["0.weight"][:, -latent_dim:]
            checkpoint_weight = checkpoint_state["decoder"]["0.weight"][:, -latent_dim:]
            latent_weight_change = float((checkpoint_weight - warm_weight).abs().max().item())
    return {
        "checkpoint_path": str(checkpoint_path),
        "checkpoint_sha256": _sha256_file(checkpoint_path),
        "parameter_count": parameter_count,
        "validation_target_count": int(len(indices)),
        "validation_best_of_k_surrogate_mre": float(np.mean(errors)),
        "validation_primary_selected_common_fno_mre": float(np.mean(diagnostic_errors)),
        "cross_surrogate_gap_mean": float(np.mean(cross_gaps)),
        "validity_rate": float(np.mean(validity)),
        "effective_unique_k": float(np.mean(unique)),
        "effective_unique_k_p10": float(np.percentile(unique, 10.0)),
        "hamming_mean": float(np.mean(hamming)),
        "continuous_candidate_std": float(np.mean(continuous_std)),
        "threshold_margin_fraction": float(np.mean(threshold_margin_fraction)),
        "mode_center_separation": float(np.mean(mode_separation)),
        "latent_weight_change_max": latent_weight_change,
        "candidate_sampling_time_s": float(np.sum(sampling_times)),
        "primary_surrogate_ranking_time_s": float(np.sum(primary_ranking_times)),
        "common_fno_diagnostic_ranking_time_s": float(np.sum(diagnostic_ranking_times)),
        "eval_time_s": float(time.perf_counter() - started),
    }


def _bridge_gate_failures(
    row: Mapping[str, Any],
    *,
    method: str,
    training: Mapping[str, Any],
) -> list[str]:
    gates = _mapping(training.get("candidate_health_gates"), name="training.candidate_health_gates")
    baselines = _mapping(training.get("baseline_validation_mre"), name="training.baseline_validation_mre")
    failures: list[str] = []
    checks = (
        ("validity_rate", float(row["validity_rate"]), float(gates["validity_rate_min"]), "min"),
        (
            "effective_unique_k",
            float(row["effective_unique_k"]),
            float(gates["effective_k_mean_min"]),
            "min",
        ),
        (
            "effective_unique_k_p10",
            float(row["effective_unique_k_p10"]),
            float(gates["effective_k_p10_min"]),
            "min",
        ),
        (
            "continuous_candidate_std",
            float(row["continuous_candidate_std"]),
            float(gates["continuous_candidate_std_min"]),
            "min",
        ),
        (
            "threshold_margin_fraction",
            float(row["threshold_margin_fraction"]),
            float(gates["threshold_margin_fraction_max"]),
            "max",
        ),
        (
            "latent_weight_change_max",
            float(row["latent_weight_change_max"]),
            float(gates["latent_weight_change_min"]),
            "min",
        ),
        (
            "latent_input_gradient_norm",
            float(row.get("latent_input_gradient_norm", 0.0)),
            float(gates["latent_gradient_norm_min"]),
            "min",
        ),
        (
            "mode_coverage_fraction",
            float(row.get("mode_coverage_fraction", 0.0)),
            float(gates["mode_coverage_fraction_min"]),
            "min",
        ),
        (
            "cross_surrogate_gap_mean",
            float(row["cross_surrogate_gap_mean"]),
            float(gates["cross_surrogate_gap_max"]),
            "max",
        ),
    )
    for name, value, threshold, direction in checks:
        if not math.isfinite(value):
            failures.append(f"{name}: non_finite")
        elif direction == "min" and value < threshold:
            failures.append(f"{name}: {value} < {threshold}")
        elif direction == "max" and value > threshold:
            failures.append(f"{name}: {value} > {threshold}")
    relative_improvement = float(gates["validation_mre_relative_improvement_min"])
    maximum_mre = float(baselines[method]) * (1.0 - relative_improvement)
    actual_mre = float(row["validation_best_of_k_surrogate_mre"])
    if not math.isfinite(actual_mre) or actual_mre > maximum_mre:
        failures.append(
            f"validation_best_of_k_surrogate_mre: {actual_mre} > {maximum_mre}"
        )
    return failures


def _history_row_for_epoch(path: Path, *, epoch: int) -> dict[str, Any]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    matches = [row for row in rows if int(row["epoch"]) == int(epoch)]
    if len(matches) != 1:
        raise ValueError(f"expected one objective history row for epoch {epoch}, got {len(matches)}")
    return matches[0]


def _run_a2_objective_bridge_train(
    cfg: Mapping[str, Any],
    *,
    run: Path,
    config_path: str | Path,
) -> Path:
    from phc2d.inverse.generative.objective_training import run_inverse_objective_train

    training = _mapping(cfg.get("training"), name="training")
    training_root = run / "train"
    training_root.mkdir(parents=True, exist_ok=True)
    methods_to_train = [str(item) for item in training["methods_to_train"]]
    checkpoint_epochs = [int(item) for item in training["checkpoint_epochs"]]
    learning_rate = float(training["learning_rate"])
    validation_limit = training.get("validation_target_limit")
    selection_rows: list[dict[str, Any]] = []
    selections: list[dict[str, Any]] = []
    blocked_methods: list[str] = []

    direct_dir = training_root / "direct_inverse"
    direct_dir.mkdir(parents=True, exist_ok=True)
    direct_cfg = stage_configs.method_train_config(cfg, "direct_inverse", run_dir=direct_dir)
    direct_cfg_path = training_root / "direct_inverse.yaml"
    direct_cfg_path.write_text(yaml.safe_dump(direct_cfg, sort_keys=False), encoding="utf-8")
    direct_warm = _mapping(
        _mapping(training["warm_start"], name="training.warm_start")["direct_inverse"],
        name="training.warm_start.direct_inverse",
    )
    direct_selection = {
        "method": "direct_inverse",
        "checkpoint_path": str(direct_warm["path"]),
        "checkpoint_sha256": str(direct_warm["sha256"]),
        "frozen_baseline": True,
        "selection_split": "historical_a2_validation",
    }
    _atomic_json(direct_dir / "selected_checkpoint.json", direct_selection)
    selections.append(direct_selection)

    for method in methods_to_train:
        method_dir = training_root / method
        stage_cfg = stage_configs.method_objective_bridge_config(cfg, method, run_dir=method_dir)
        method_cfg_path = training_root / f"{method}.yaml"
        method_cfg_path.write_text(yaml.safe_dump(stage_cfg, sort_keys=False), encoding="utf-8")
        if not (method_dir / "results.json").is_file():
            run_inverse_objective_train(method_cfg_path)
        warm_start = Path(
            str(
                _mapping(
                    _mapping(training["warm_start"], name="training.warm_start")[method],
                    name=f"training.warm_start.{method}",
                )["path"]
            )
        )
        method_rows: list[dict[str, Any]] = []
        for epoch in checkpoint_epochs:
            checkpoint = method_dir / f"objective_checkpoint_epoch_{epoch}_seed0_{_lr_label(learning_rate)}.pt"
            if not checkpoint.is_file():
                raise FileNotFoundError(f"missing objective validation checkpoint: {checkpoint}")
            cache_path = method_dir / "validation" / f"{checkpoint.stem}.json"
            if cache_path.is_file():
                row = json.loads(cache_path.read_text(encoding="utf-8"))
            else:
                row = _evaluate_checkpoint(
                    method_cfg_path,
                    checkpoint,
                    target_limit=int(validation_limit) if validation_limit is not None else None,
                    warm_start_path=warm_start,
                )
                history_row = _history_row_for_epoch(method_dir / "history.csv", epoch=epoch)
                row.update(
                    {
                        "method": method,
                        "learning_rate": learning_rate,
                        "epoch": epoch,
                        "latent_input_gradient_norm": float(
                            history_row.get("latent_input_gradient_norm", 0.0)
                        ),
                        "mode_coverage_fraction": float(
                            history_row.get("mode_coverage_fraction", 0.0)
                        ),
                    }
                )
                failures = _bridge_gate_failures(row, method=method, training=training)
                row["candidate_health_pass"] = not failures
                row["candidate_health_failures"] = failures
                _atomic_json(cache_path, row)
            method_rows.append(row)
            selection_rows.append(row)
        eligible = [row for row in method_rows if bool(row.get("candidate_health_pass", False))]
        if not eligible:
            blocked_methods.append(method)
            continue
        best = min(eligible, key=lambda row: float(row["validation_best_of_k_surrogate_mre"]))
        _atomic_json(method_dir / "selected_checkpoint.json", best)
        selections.append(best)

    _write_csv(training_root / "validation_history.csv", selection_rows)
    gate_decision = {
        "protocol": str(_protocol(cfg)["id"]),
        "config_path": str(config_path),
        "status": "pass" if not blocked_methods else "blocked_candidate_health",
        "blocked_methods": blocked_methods,
        "methods_to_train": methods_to_train,
        "seed": 0,
        "evidence_status": _evidence_status(cfg),
        "selection_split": "val",
        "test_accessed_for_selection": False,
    }
    _atomic_json(training_root / "candidate_health_decision.json", gate_decision)
    if blocked_methods:
        _atomic_json(
            training_root / "results.json",
            {"status": "blocked_candidate_health", "blocked_methods": blocked_methods},
        )
        _atomic_json(
            training_root / "metrics.json",
            {
                "candidate_health_pass": False,
                "blocked_method_count": len(blocked_methods),
                "checkpoint_evaluation_count": len(selection_rows),
            },
        )
        return training_root

    manifest = {
        "protocol": "a2_single_seed_objective_bridge_validation_v1",
        "selection_split": "val",
        "final_evaluation_split": "test",
        "test_accessed_for_selection": False,
        "seed": 0,
        "evidence_status": _evidence_status(cfg),
        "selections": selections,
    }
    _atomic_json(training_root / "validation_selection_manifest.json", manifest)
    _atomic_json(
        training_root / "metrics.json",
        {
            "candidate_health_pass": True,
            "checkpoint_evaluation_count": len(selection_rows),
            "selected_method_count": len(selections),
        },
    )
    _atomic_json(training_root / "results.json", {"status": "validation_selection_completed"})
    return training_root


def run_a2_train(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Train 3 LR x seed 0 for each trainable method and select on validation only."""

    from phc2d.inverse.generative.training import run_inverse_train

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    if not (run / "preflight_decision.json").is_file():
        raise FileNotFoundError("preflight_decision.json is required before A2 training")
    if _is_objective_bridge_test625(cfg):
        raise RuntimeError("test625 objective-bridge extension is evaluation-only; training is prohibited")
    if _is_objective_bridge(cfg):
        return _run_a2_objective_bridge_train(cfg, run=run, config_path=config_path)
    training_root = run / "train"
    training_root.mkdir(parents=True, exist_ok=True)
    selection_rows: list[dict[str, Any]] = []
    validation_limit = _mapping(cfg.get("training"), name="training").get("validation_target_limit")
    for method in TRAINABLE_METHODS:
        method_dir = training_root / method
        stage_cfg = stage_configs.method_train_config(cfg, method, run_dir=method_dir)
        config_out = training_root / f"{method}.yaml"
        config_out.write_text(yaml.safe_dump(stage_cfg, sort_keys=False), encoding="utf-8")
        if not (method_dir / "results.json").is_file():
            run_inverse_train(config_out)
        checkpoint_epochs = [int(item) for item in _mapping(cfg.get("training"))["checkpoint_epochs"]]
        learning_rates = [float(item) for item in _mapping(cfg.get("training"))["learning_rates"]]
        method_rows: list[dict[str, Any]] = []
        for learning_rate in learning_rates:
            for epoch in checkpoint_epochs:
                checkpoint = method_dir / f"checkpoint_epoch_{epoch}_seed0_{_lr_label(learning_rate)}.pt"
                if not checkpoint.is_file():
                    raise FileNotFoundError(f"missing validation checkpoint: {checkpoint}")
                cache_path = method_dir / "validation" / f"{checkpoint.stem}.json"
                if cache_path.is_file():
                    row = json.loads(cache_path.read_text(encoding="utf-8"))
                else:
                    row = _evaluate_checkpoint(
                        config_out,
                        checkpoint,
                        target_limit=int(validation_limit) if validation_limit is not None else None,
                    )
                    row.update({"method": method, "learning_rate": learning_rate, "epoch": epoch})
                    _atomic_json(cache_path, row)
                method_rows.append(row)
                selection_rows.append(row)
        best = min(method_rows, key=lambda row: float(row["validation_best_of_k_surrogate_mre"]))
        _atomic_json(method_dir / "selected_checkpoint.json", best)

    selected = []
    for method in TRAINABLE_METHODS:
        selected.append(json.loads((training_root / method / "selected_checkpoint.json").read_text(encoding="utf-8")))
    manifest = {
        "protocol": "a2_single_seed_validation_selected_checkpoint_v1",
        "selection_split": "val",
        "final_evaluation_split": "test",
        "test_accessed_for_selection": False,
        "seed": 0,
        "evidence_status": _evidence_status(cfg),
        "selections": selected,
    }
    _write_csv(training_root / "validation_history.csv", selection_rows)
    _atomic_json(training_root / "validation_selection_manifest.json", manifest)
    _atomic_json(
        training_root / "metrics.json",
        {
            "validation_case_count": len(TRAINABLE_METHODS)
            * len(_mapping(cfg.get("training"))["learning_rates"]),
            "expected_validation_case_count": 9,
            "checkpoint_evaluation_count": len(selection_rows),
            "selected_method_count": len(selected),
        },
    )
    _atomic_json(training_root / "results.json", {"status": "validation_selection_completed"})
    return training_root

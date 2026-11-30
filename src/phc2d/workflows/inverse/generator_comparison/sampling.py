"""Materialize generated and retrieval candidates under the frozen target roster."""

from __future__ import annotations

import json
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.data import load_forward_dataset
from phc2d.inverse.config import (
    GenerativeInverseConfig,
    load_inverse_run_config,
)
from phc2d.inverse.config import (
    config_mapping as _mapping,
)
from phc2d.inverse.selection import (
    a2_candidate_band_mre,
    continuous_candidate_diagnostics,
    select_separated_binary_candidates,
)
from phc2d.surrogates import predict_bands_torch
from phc2d.workflows.inverse.generator_comparison.artifacts import write_csv as _write_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    METHODS,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config as _dataset_cfg,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    evidence_status as _evidence_status,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_objective_bridge as _is_objective_bridge,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    require_file_hash as _require_hash,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    selected_training_run as _selected_training_run,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    sha256_file as _sha256_file,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)
from phc2d.workflows.inverse.generator_comparison.protocol import TRAINABLE_METHODS


def _load_selected_generators(
    cfg: Mapping[str, Any],
    run: Path,
    *,
    methods: Sequence[str] = TRAINABLE_METHODS,
) -> tuple[Any, dict[str, Any], dict[str, GenerativeInverseConfig]]:
    from phc2d.inverse.generator_runtime import TrainedConditionalGenerator
    from phc2d.inverse.runtime_support import require_torch as _require_torch
    from phc2d.training import resolve_device

    torch = _require_torch()
    configs: dict[str, GenerativeInverseConfig] = {}
    generators: dict[str, Any] = {}
    selected_run = _selected_training_run(cfg, run=run)
    for method in methods:
        method_cfg_path = selected_run / "train" / f"{method}.yaml"
        selected_path = selected_run / "train" / method / "selected_checkpoint.json"
        if not selected_path.is_file():
            raise FileNotFoundError(f"selection manifest missing for {method}: {selected_path}")
        inverse_cfg = load_inverse_run_config(method_cfg_path)
        device = resolve_device(inverse_cfg.runtime, torch_module=torch).torch_device
        selected = json.loads(selected_path.read_text(encoding="utf-8"))
        checkpoint = Path(str(selected["checkpoint_path"]))
        _require_hash(checkpoint, str(selected["checkpoint_sha256"]), label=f"{method} selected checkpoint")
        configs[method] = inverse_cfg
        generators[method] = TrainedConditionalGenerator(
            inverse_cfg,
            checkpoint,
            torch=torch,
            device=device,
        )
    return torch, generators, configs


def _fake_candidates(method: str, *, candidate_dim: int, requested_k: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    if method in {"retrieval", "direct_inverse"}:
        row = rng.integers(0, 2, size=(1, candidate_dim), dtype=np.int8).astype(np.float32)
        return np.repeat(row, requested_k if method == "direct_inverse" else 1, axis=0)
    base = rng.random((requested_k, candidate_dim), dtype=np.float32)
    if method == "single_mode_generator":
        base = 0.7 * base + 0.3 * base[:1]
    return base


def _candidate_manifest_arrays(
    *,
    candidates: np.ndarray,
    predictions: np.ndarray,
    diagnostic_predictions: np.ndarray,
    errors: np.ndarray,
    diagnostic_errors: np.ndarray,
    cross_surrogate_gap: np.ndarray,
    ranking: np.ndarray,
    top: np.ndarray,
    storage: str,
) -> dict[str, np.ndarray]:
    if storage == "top_m_only":
        return {
            "candidates": candidates[top],
            "surrogate_predictions": predictions[top],
            "diagnostic_query_predictions": diagnostic_predictions[top],
            "surrogate_errors_bands_2_10": errors[top],
            "diagnostic_query_errors_bands_2_10": diagnostic_errors[top],
            "cross_surrogate_gap_bands_2_10": cross_surrogate_gap[top],
            "ranked_indices": np.arange(len(top), dtype=np.int64),
            "selected_indices": np.arange(len(top), dtype=np.int64),
            "selected_source_indices": top,
        }
    return {
        "candidates": candidates,
        "surrogate_predictions": predictions,
        "diagnostic_query_predictions": diagnostic_predictions,
        "surrogate_errors_bands_2_10": errors,
        "diagnostic_query_errors_bands_2_10": diagnostic_errors,
        "cross_surrogate_gap_bands_2_10": cross_surrogate_gap,
        "ranked_indices": ranking,
        "selected_indices": top,
        "selected_source_indices": top,
    }


def run_a2_sample(
    config_path: str | Path,
    *,
    run_dir: str | Path,
    fake_models: bool = False,
    target_limit: int | None = None,
) -> Path:
    """Create and atomically freeze 4-method candidate records for paired targets."""

    from phc2d.inverse.runtime_support import require_torch as _require_torch
    from phc2d.inverse.surrogate_runtime import ForwardFrozenSurrogate, QueryFrozenSurrogate
    from phc2d.training import resolve_device, synchronize_device

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    candidate_dir = run / ("smoke_fake" if fake_models else "candidates")
    candidate_dir.mkdir(parents=True, exist_ok=True)
    frozen_path = candidate_dir / "candidate_manifest.frozen.json"
    if frozen_path.is_file():
        return candidate_dir
    dataset = load_forward_dataset(_dataset_cfg(cfg)["path"])
    indices = _target_indices(cfg)
    if target_limit is not None:
        indices = indices[: int(target_limit)]
    protocol = _protocol(cfg)
    sampling_cfg = _mapping(cfg.get("sampling"), name="sampling")
    sample_methods = tuple(str(item) for item in sampling_cfg.get("methods", METHODS))
    if not sample_methods or len(set(sample_methods)) != len(sample_methods):
        raise ValueError("sampling.methods must be a non-empty unique method list")
    if any(method not in METHODS for method in sample_methods):
        raise ValueError(f"sampling.methods must be a subset of {list(METHODS)!r}")
    manifest_candidate_storage = str(
        sampling_cfg.get("manifest_candidate_storage", "all_unique")
    ).strip().lower()
    if manifest_candidate_storage not in {"all_unique", "top_m_only"}:
        raise ValueError("sampling.manifest_candidate_storage must be all_unique or top_m_only")
    requested_k = int(protocol["requested_k"])
    replay_top_m = int(protocol["replay_top_m"])
    threshold = float(protocol["threshold"])
    candidate_dim = int(np.asarray(dataset.rho).reshape(len(dataset.rho), -1).shape[1])
    min_hamming = 1.0 / float(candidate_dim)
    torch = _require_torch()
    ranking_entry = _mapping(_mapping(cfg.get("checkpoints"))["ranking_forward"])
    selected_run = _selected_training_run(cfg, run=run)
    runtime_method = next(
        (method for method in sample_methods if method in TRAINABLE_METHODS),
        "direct_inverse",
    )
    base_inverse_cfg = GenerativeInverseConfig(
        dataset_path=Path(str(_dataset_cfg(cfg)["path"])),
        output_repr="rho_wedge",
        surrogate={
            "kind": "forward",
            "checkpoint_path": str(ranking_entry["path"]),
            "model_name": str(ranking_entry["model_name"]),
            "input_repr": str(ranking_entry.get("input_repr", "epsilon_grid")),
        },
        runtime=load_inverse_run_config(selected_run / "train" / f"{runtime_method}.yaml").runtime
        if not fake_models
        else GenerativeInverseConfig().runtime,
        allow_mock_surrogate=False,
    )
    device_info = resolve_device(base_inverse_cfg.runtime, torch_module=torch)
    surrogate = None if fake_models else ForwardFrozenSurrogate(
        base_inverse_cfg,
        torch=torch,
        device=device_info.torch_device,
    )
    diagnostic_surrogate = None
    diagnostic_entry = _mapping(_mapping(cfg.get("checkpoints"))["diagnostic_query"])
    if not fake_models:
        diagnostic_cfg = replace(
            base_inverse_cfg,
            surrogate={
                "kind": "query",
                "checkpoint_path": str(diagnostic_entry["path"]),
                "model_name": str(diagnostic_entry["model_name"]),
                "input_repr": str(diagnostic_entry.get("input_repr", "epsilon_grid")),
                "protocol": str(diagnostic_entry.get("protocol", "unseen_structure_all_k")),
            },
        )
        diagnostic_surrogate = QueryFrozenSurrogate(
            diagnostic_cfg,
            torch=torch,
            device=device_info.torch_device,
        )
    generators: dict[str, Any] = {}
    method_configs: dict[str, GenerativeInverseConfig] = {}
    if not fake_models:
        generator_methods = [method for method in sample_methods if method in TRAINABLE_METHODS]
        torch, generators, method_configs = _load_selected_generators(
            cfg,
            run,
            methods=generator_methods,
        )

    train_indices = np.asarray(dataset.idx_train, dtype=np.int64)
    train_targets = np.asarray(dataset.Wh[train_indices], dtype=np.float32)
    train_rho = np.asarray(dataset.rho[train_indices], dtype=np.float32)
    test_set = {int(item) for item in np.asarray(dataset.idx_test, dtype=np.int64)}
    if any(int(item) not in test_set for item in indices):
        raise ValueError("candidate targets must remain inside the test split")

    records: list[dict[str, Any]] = []
    runtime_rows: list[dict[str, Any]] = []
    for target_position, target_index in enumerate(indices):
        target = np.asarray(dataset.Wh[int(target_index)], dtype=np.float32)
        for method_position, method in enumerate(sample_methods):
            started = time.perf_counter()
            if fake_models:
                raw = _fake_candidates(
                    method,
                    candidate_dim=candidate_dim,
                    requested_k=requested_k,
                    seed=target_position * 100 + method_position,
                )
                sampling_time = time.perf_counter() - started
            elif method == "retrieval":
                errors = a2_candidate_band_mre(train_targets, target)
                nearest_train_local = np.argsort(errors, kind="stable")[:requested_k]
                raw = train_rho[np.asarray(nearest_train_local, dtype=np.int64)].reshape(
                    len(nearest_train_local),
                    -1,
                )
                sampling_time = time.perf_counter() - started
            else:
                condition = torch.as_tensor(
                    target.reshape(-1),
                    dtype=torch.float32,
                    device=generators[method].device,
                )
                raw_tensor = generators[method].sample_tensor(
                    condition,
                    target_id=f"test_{int(target_index)}",
                    target_index=int(target_index),
                )
                synchronize_device(generators[method].device, torch_module=torch)
                raw = raw_tensor.detach().cpu().numpy()
                sampling_time = time.perf_counter() - started
            mode_count = (
                max(1, int(getattr(generators[method].net, "mode_count", 1)))
                if method in generators
                else 1
            )
            continuous_diagnostics = continuous_candidate_diagnostics(
                raw,
                threshold=threshold,
                mode_count=mode_count,
            )
            candidates, uniqueness = select_separated_binary_candidates(
                raw,
                threshold=threshold,
                minimum_hamming=min_hamming,
            )
            if candidates.size == 0:
                raise ValueError(f"{method} target {target_index} has no valid unique candidates")
            ranking_started = time.perf_counter()
            if fake_models:
                rng = np.random.default_rng(target_position * 1000 + method_position)
                predictions = target[None, :, :] * (
                    1.0 + rng.normal(0.0, 0.02, size=(len(candidates), *target.shape))
                )
            else:
                tensor = torch.as_tensor(candidates, dtype=torch.float32, device=device_info.torch_device)
                predictions = predict_bands_torch(surrogate, tensor, no_grad=True).detach().cpu().numpy().reshape(
                    len(candidates), *target.shape
                )
                diagnostic_predictions = predict_bands_torch(diagnostic_surrogate, tensor, no_grad=True).detach().cpu().numpy().reshape(
                    len(candidates), *target.shape
                )
                synchronize_device(device_info.torch_device, torch_module=torch)
            if fake_models:
                diagnostic_predictions = predictions.copy()
            errors = a2_candidate_band_mre(predictions, target)
            diagnostic_errors = a2_candidate_band_mre(diagnostic_predictions, target)
            cross_surrogate_gap = np.mean(
                np.abs(
                    np.asarray(predictions, dtype=np.float64)[:, :, 1:10]
                    - np.asarray(diagnostic_predictions, dtype=np.float64)[:, :, 1:10]
                )
                / np.maximum(np.abs(target[None, :, 1:10]), 1.0e-8),
                axis=(1, 2),
            )
            ranking = np.argsort(errors, kind="stable")
            top = ranking[: min(replay_top_m, len(ranking))]
            ranking_time = time.perf_counter() - ranking_started
            manifest_arrays = _candidate_manifest_arrays(
                candidates=candidates,
                predictions=predictions,
                diagnostic_predictions=diagnostic_predictions,
                errors=errors,
                diagnostic_errors=diagnostic_errors,
                cross_surrogate_gap=cross_surrogate_gap,
                ranking=ranking,
                top=top,
                storage=manifest_candidate_storage,
            )
            record = {
                "record_id": f"{method}_target_{int(target_index)}",
                "method": method,
                "target_id": f"test_{int(target_index)}",
                "target_index": int(target_index),
                "target_position": int(target_position),
                "split": "test",
                "condition": {"Wh": target},
                "requested_k": requested_k,
                "raw_k": int(uniqueness["raw_k"]),
                "effective_unique_k": int(uniqueness["effective_unique_k"]),
                "manifest_candidate_storage": manifest_candidate_storage,
                **manifest_arrays,
                "best_of_k_surrogate_mre": float(np.min(errors)),
                "best_of_k_diagnostic_query_mre": float(np.min(diagnostic_errors)),
                "best_of_k_cross_surrogate_gap": float(np.min(cross_surrogate_gap)),
                **continuous_diagnostics,
                "sampling_time_s": float(sampling_time),
                "ranking_time_s": float(ranking_time),
                "lineage": {
                    "dataset_sha256": str(_dataset_cfg(cfg)["expected_sha256"]),
                    "target_manifest_sha256": str(_dataset_cfg(cfg)["target_manifest_sha256"]),
                    "ranking_checkpoint_path": str(ranking_entry["path"]),
                    "ranking_checkpoint_sha256": str(ranking_entry["sha256"]),
                    "diagnostic_query_checkpoint_path": str(diagnostic_entry["path"]),
                    "diagnostic_query_checkpoint_sha256": str(diagnostic_entry["sha256"]),
                    "generator_checkpoint": None
                    if method == "retrieval" or fake_models
                    else json.loads(
                        (selected_run / "train" / method / "selected_checkpoint.json").read_text(
                            encoding="utf-8"
                        )
                    ),
                    "retrieval_library_split": "train" if method == "retrieval" else None,
                },
                **uniqueness,
            }
            records.append(record)
            runtime_rows.append(
                {
                    "method": method,
                    "target_index": int(target_index),
                    "candidate_sampling_time_s": sampling_time,
                    "surrogate_ranking_time_s": ranking_time,
                    "effective_unique_k": int(uniqueness["effective_unique_k"]),
                }
            )

    manifest = {
        "version": 1,
        "status": "frozen",
        "frozen_at": datetime.now().astimezone().isoformat(),
        "evidence_status": "fake_mpb_smoke" if fake_models else _evidence_status(cfg),
        "seed": 0,
        "methods": list(sample_methods),
        "target_count": len(indices),
        "record_count": len(records),
        "requested_k": requested_k,
        "replay_top_m": replay_top_m,
        "threshold": threshold,
        "minimum_normalized_hamming": min_hamming,
        "manifest_candidate_storage": manifest_candidate_storage,
        "ranking_checkpoint_path": str(ranking_entry["path"]),
        "ranking_checkpoint_sha256": str(ranking_entry["sha256"]),
        "records": records,
    }
    candidate_health: dict[str, Any] = {}
    candidate_blocked_methods: list[str] = []
    if _is_objective_bridge(cfg) and not fake_models:
        training_cfg = _mapping(cfg.get("training"), name="training")
        gates = _mapping(
            training_cfg.get("candidate_health_gates"),
            name="training.candidate_health_gates",
        )
        for method in [str(item) for item in training_cfg["methods_to_train"]]:
            method_records = [record for record in records if record["method"] == method]
            effective = np.asarray(
                [float(record["effective_unique_k"]) for record in method_records],
                dtype=np.float64,
            )
            health_row = {
                "method": method,
                "target_count": len(method_records),
                "validity_rate": float(
                    np.mean(
                        [
                            float(record["valid_k"]) / max(float(record["raw_k"]), 1.0)
                            for record in method_records
                        ]
                    )
                ),
                "effective_k_mean": float(np.mean(effective)),
                "effective_k_p10": float(np.percentile(effective, 10.0)),
                "continuous_candidate_std": float(
                    np.mean([float(record["continuous_candidate_std"]) for record in method_records])
                ),
                "threshold_margin_fraction": float(
                    np.mean([float(record["threshold_margin_fraction"]) for record in method_records])
                ),
            }
            failures = []
            for name, value, threshold_value, direction in (
                (
                    "validity_rate",
                    health_row["validity_rate"],
                    float(gates["validity_rate_min"]),
                    "min",
                ),
                (
                    "effective_k_mean",
                    health_row["effective_k_mean"],
                    float(gates["effective_k_mean_min"]),
                    "min",
                ),
                (
                    "effective_k_p10",
                    health_row["effective_k_p10"],
                    float(gates["effective_k_p10_min"]),
                    "min",
                ),
                (
                    "continuous_candidate_std",
                    health_row["continuous_candidate_std"],
                    float(gates["continuous_candidate_std_min"]),
                    "min",
                ),
                (
                    "threshold_margin_fraction",
                    health_row["threshold_margin_fraction"],
                    float(gates["threshold_margin_fraction_max"]),
                    "max",
                ),
            ):
                if direction == "min" and value < threshold_value:
                    failures.append(f"{name}: {value} < {threshold_value}")
                elif direction == "max" and value > threshold_value:
                    failures.append(f"{name}: {value} > {threshold_value}")
            health_row["pass"] = not failures
            health_row["failures"] = failures
            candidate_health[method] = health_row
            if failures:
                candidate_blocked_methods.append(method)
    _atomic_json(frozen_path, manifest)
    _atomic_json(candidate_dir / "candidate_manifest.sha256.json", {"sha256": _sha256_file(frozen_path)})
    _write_csv(candidate_dir / "runtime_ledger.csv", runtime_rows)
    _atomic_json(
        candidate_dir / "metrics.json",
        {
            "target_count": len(indices),
            "record_count": len(records),
            "expected_record_count": len(indices) * len(sample_methods),
            "candidate_sampling_time_s": float(sum(row["candidate_sampling_time_s"] for row in runtime_rows)),
            "surrogate_ranking_time_s": float(sum(row["surrogate_ranking_time_s"] for row in runtime_rows)),
        },
    )
    if _is_objective_bridge(cfg) and not fake_models:
        _atomic_json(
            candidate_dir / "candidate_health_decision.json",
            {
                "status": "pass" if not candidate_blocked_methods else "blocked_candidate_health",
                "blocked_methods": candidate_blocked_methods,
                "methods": candidate_health,
                "test_mpb_accessed": False,
            },
        )
    _atomic_json(
        candidate_dir / "results.json",
        {
            "status": "candidate_manifest_frozen"
            if not candidate_blocked_methods
            else "blocked_candidate_health",
            "blocked_methods": candidate_blocked_methods,
        },
    )
    return candidate_dir

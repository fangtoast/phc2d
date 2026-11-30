"""Execute comparable training and validation cases on one frozen dataset.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import logging
from dataclasses import (
    dataclass,
    replace,
)
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

from phc2d.data import validate_representation_compatibility
from phc2d.forward.config import ForwardRunConfig
from phc2d.forward.evaluation.band_errors import compute_per_band_metrics
from phc2d.forward.evaluation.native import (
    evaluate_forward_config,
    evaluate_model,
)
from phc2d.forward.inference import (
    build_forward_eval_model,
    registered_model_params,
)
from phc2d.forward.native_dataset import (
    sample_rows,
    split_indices,
)
from phc2d.forward.training.native import fit_forward_config
from phc2d.forward.training.run_context import set_seed
from phc2d.workflows.forward.benchmark.evidence import (
    load_json_payload,
    merge_json_file,
)
from phc2d.workflows.forward.benchmark.protocol import (
    case_config_hash as _case_config_hash,
)
from phc2d.workflows.forward.benchmark.protocol import (
    identity_payload,
)


@dataclass(frozen=True)
class BenchmarkDataset:
    """Frozen data and transform identities shared by every model/seed case."""

    bundle: Any
    schema: Any
    dataset_hash: str
    split_hash: str
    sample_signature: Mapping[str, Any]
    split_signature: Mapping[str, Any]
    reference_transform_signature: Mapping[str, Any]


@dataclass
class BenchmarkRows:
    """Measured case rows and their per-band/model identity evidence."""

    cases: list[dict[str, Any]]
    per_band: list[dict[str, Any]]
    identities: list[dict[str, Any]]
    completed: list[dict[str, Any]]
    failures: int


def execute_matrix(config: ForwardRunConfig, benchmark_cases, *, dataset: BenchmarkDataset,
                   seeds, learning_rates, run_dir: Path, device_info, torch) -> BenchmarkRows:
    """Fit and score each registered combination using the same frozen input contract."""
    case_rows = []
    per_band_rows = []
    model_identity_rows = []
    case_output_rows = []
    failed_cases = 0
    sample_cache = {}
    eval_device = device_info.torch_device
    metric_field_order = (
        "avg_MRE_pct",
        "avg_MRE_bands_2_10_pct",
        "inference_time_per_sample_ms",
        "throughput_samples_per_s",
        "setup_time_s",
        "parameter_count",
        "wall_time_total_s",
        "train_time_s",
        "eval_time_s",
        "resolved_device",
        "device_name",
        "precision",
        "peak_gpu_memory_mb",
        "batch_size",
        "effective_batch_size",
        "num_workers",
        "pin_memory",
        "non_blocking_transfer",
        "requested_device",
        "accelerator_required",
    )
    for case_index, case in enumerate(benchmark_cases, start=1):
        case_input = str(case["input_repr"])
        case_model = str(case["model"])
        case_params = dict(case.get("model_params", {}))
        case_params = registered_model_params(case_model, case_params)
        case_output = str(case.get("output_target", config.representation.output_target))
        case_spec = replace(config.representation, input_repr=case_input, output_target=case_output)
        case_problems = validate_representation_compatibility(dataset.schema, case_spec)
        if case_problems:
            joined = "; ".join(case_problems)
            raise ValueError(f"Benchmark case '{case_input}_{case_model}_{case_index}' is incompatible: {joined}")

        base_case_id = f"{case_input}_{case_model}_{case_index}"
        if case_output != str(config.representation.output_target):
            base_case_id = f"{base_case_id}_{case_output}"
        sample_cache_key = (case_input, case_output)
        if sample_cache_key not in sample_cache:
            sample_cache[sample_cache_key] = sample_rows(dataset.bundle, case_spec)
        x, y = sample_cache[sample_cache_key]
        model_kwargs_base = dict(
            case_params,
            input_shape=tuple(int(v) for v in x.shape[1:]),
            output_shape=tuple(int(v) for v in y.shape[1:]),
        )

        for learning_rate in learning_rates:
            lr_label = f"lr{float(learning_rate):.0e}".replace("+", "").replace("-", "m")
            lr_case_id = base_case_id if len(learning_rates) == 1 else f"{base_case_id}_{lr_label}"
            for seed in seeds:
                seed_case_id = lr_case_id if len(seeds) == 1 else f"{lr_case_id}_seed{seed}"
                case_dir = run_dir / "cases" / seed_case_id
                case_dataset = replace(
                    config,
                    experiment_id=f"{config.experiment_id}_{seed_case_id}",
                    representation=case_spec,
                    model_name=case_model,
                    model_params=case_params,
                    seed=int(seed),
                    learning_rate=float(learning_rate),
                )
                seed_row: dict[str, Any] = {
                    "base_case_id": base_case_id,
                    "case_id": seed_case_id,
                    "seed": int(seed),
                    "learning_rate": float(learning_rate),
                    "input_repr": case_input,
                    "output_target": case_output,
                    "model": case_model,
                    "status": "failed",
                    "dataset_hash": dataset.dataset_hash,
                    "idx_train_hash": dataset.split_signature["idx_train_hash"],
                    "idx_val_hash": dataset.split_signature["idx_val_hash"],
                    "idx_test_hash": dataset.split_signature["idx_test_hash"],
                    "sample_id_signature": dataset.sample_signature,
                    "split_hash": dataset.split_hash,
                    "split_signature": dataset.split_signature,
                    "dataset_path": str(config.dataset_path),
                    "train_run_dir": str(case_dir / "train"),
                    "eval_run_dir": str(case_dir / "eval"),
                }
                try:
                    set_seed(seed, torch)
                    train_run = case_dir / "train"
                    eval_run = case_dir / "eval"
                    checkpoint = train_run / "model.pt"
                    resumed_case = checkpoint.is_file() and (eval_run / "metrics.json").is_file()
                    if not resumed_case:
                        train_run = fit_forward_config(
                            case_dataset,
                            run_dir_override=case_dir / "train",
                            torch_module=torch,
                        )
                        checkpoint = train_run / "model.pt"
                        eval_config = replace(case_dataset, checkpoint_path=checkpoint)
                        eval_run = evaluate_forward_config(
                            eval_config,
                            run_dir_override=case_dir / "eval",
                            torch_module=torch,
                        )
                    else:
                        eval_config = replace(case_dataset, checkpoint_path=checkpoint)

                    eval_metrics = load_json_payload(eval_run / "metrics.json")
                    train_metrics = load_json_payload(train_run / "metrics.json")
                    eval_idx = split_indices(dataset.bundle, case_dataset.eval_split)
                    eval_model, _ = build_forward_eval_model(
                        eval_config,
                        tuple(int(v) for v in x.shape[1:]),
                        tuple(int(v) for v in y.shape[1:]),
                        torch,
                        eval_device,
                        checkpoint_path=checkpoint,
                    )
                    _, prediction = evaluate_model(
                        model=eval_model,
                        x=x,
                        y=y,
                        indices=eval_idx,
                        device=eval_device,
                        device_info=device_info,
                        torch=torch,
                        floor=config.relative_error_floor,
                    )
                    eval_band_metrics = compute_per_band_metrics(
                        y[eval_idx],
                        prediction,
                        floor=config.relative_error_floor,
                    )
                    per_band_rows.extend(
                        {
                            "case_id": seed_case_id,
                            "base_case_id": base_case_id,
                            "seed": int(seed),
                            "learning_rate": float(learning_rate),
                            "input_repr": case_input,
                            "output_target": case_output,
                            "model": case_model,
                            "band": int(item["band"]),
                            **item,
                        }
                        for item in eval_band_metrics
                    )
                    case_config_hash = _case_config_hash(eval_config)
                    model_identity = identity_payload(
                        request_model=case_model,
                        model=eval_model,
                        model_params=model_kwargs_base,
                        config_hash=case_config_hash,
                        split_hash=dataset.split_hash,
                        dataset_hash=dataset.dataset_hash,
                    )
                    seed_row.update(
                        {
                            "status": "ok",
                            "resumed_from_case_artifacts": bool(resumed_case),
                            "train_run": str(train_run),
                            "eval_run": str(eval_run),
                            "n_train": int(train_metrics.get("n_train", 0)),
                            "n_eval": int(eval_metrics.get("n_eval", 0)),
                            "wall_time_total_s": float(eval_metrics.get("wall_time_total_s", 0.0)),
                            "train_time_s": float(train_metrics.get("train_time_s", 0.0)),
                            "eval_time_s": float(eval_metrics.get("eval_time_s", 0.0)),
                            "mse": float(eval_metrics.get("mse", 0.0)),
                            "mae": float(eval_metrics.get("mae", 0.0)),
                            "rmse": float(eval_metrics.get("rmse", 0.0)),
                            "config_hash": case_config_hash,
                            "split_hash": dataset.split_hash,
                            "config_metric_domain": dataset.reference_transform_signature,
                            "requested_model_name": model_identity["requested_model_name"],
                            "canonical_model_name": model_identity["canonical_model_name"],
                            "model_implementation_module": model_identity["implementation_module"],
                            "model_implementation_class": model_identity["implementation_class"],
                            "model_factory": model_identity["registry_factory"],
                            "model_source_file": model_identity["model_source_file"],
                            "model_kwargs": model_identity["model_kwargs"],
                            "state_dict_key_names": model_identity["state_dict_key_names"],
                            "state_dict_schema_hash": model_identity["state_dict_schema_hash"],
                            "state_dict_key_hash": model_identity["state_dict_schema_hash"],
                            "factory_function_identity": model_identity["factory_function_identity"],
                            "architecture_fingerprint": model_identity["architecture_fingerprint"],
                            "parameter_count": model_identity["parameter_count"],
                            "trainable_parameter_count": model_identity["trainable_parameter_count"],
                            "checkpoint_path": str(checkpoint),
                            "requested_device": eval_metrics.get("requested_device"),
                            "resolved_device": eval_metrics.get("resolved_device"),
                            "accelerator_required": eval_metrics.get("accelerator_required"),
                            "device_name": eval_metrics.get("device_name"),
                            "device_index": eval_metrics.get("device_index"),
                            "torch_version": eval_metrics.get("torch_version"),
                            "torch_cuda_version": eval_metrics.get("torch_cuda_version"),
                            "cudnn_version": eval_metrics.get("cudnn_version"),
                            "precision": eval_metrics.get("precision"),
                            "amp_enabled": eval_metrics.get("amp_enabled"),
                            "amp_dtype": eval_metrics.get("amp_dtype"),
                            "tf32_enabled": eval_metrics.get("tf32_enabled"),
                            "peak_gpu_memory_mb": eval_metrics.get("peak_gpu_memory_mb"),
                            "batch_size": eval_metrics.get("batch_size"),
                            "effective_batch_size": eval_metrics.get("effective_batch_size"),
                            "num_workers": eval_metrics.get("num_workers"),
                            "pin_memory": eval_metrics.get("pin_memory"),
                            "non_blocking_transfer": eval_metrics.get("non_blocking_transfer"),
                        }
                    )
                    for extra in metric_field_order:
                        extra_value = eval_metrics.get(extra)
                        if isinstance(extra_value, (int, float)):
                            seed_row[extra] = float(extra_value)
                        elif extra_value is not None:
                            seed_row[extra] = extra_value
                        elif extra not in seed_row:
                            seed_row[extra] = None
                    identity_update = {"model_identity": model_identity}
                    merge_json_file(train_run / "run.meta.json", identity_update)
                    merge_json_file(train_run / "results.json", identity_update)
                    merge_json_file(eval_run / "run.meta.json", identity_update)
                    merge_json_file(eval_run / "results.json", identity_update)
                    model_identity_rows.append(
                        {
                            "case_id": seed_case_id,
                            "base_case_id": base_case_id,
                            "seed": int(seed),
                            "learning_rate": float(learning_rate),
                            "input_repr": case_input,
                            "output_target": case_output,
                            **model_identity,
                        }
                    )
                except Exception as exc:
                    failed_cases += 1
                    seed_row["error"] = str(exc)
                    logging.getLogger(__name__).exception(
                        "Benchmark case failed (case=%s, seed=%s)", seed_case_id, seed
                    )
                case_rows.append(seed_row)
                if seed_row["status"] == "ok":
                    case_output_rows.append(seed_row)
    return BenchmarkRows(case_rows, per_band_rows, model_identity_rows, case_output_rows, failed_cases)

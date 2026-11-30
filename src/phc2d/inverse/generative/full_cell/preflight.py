"""Check train-split codec, single-batch gradients and checkpoint recovery.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import (
    Any,
    Sequence,
)

import numpy as np
import yaml

from phc2d.inverse.generative.full_cell.artifacts import (
    sha256_array,
    sha256_file,
)
from phc2d.inverse.generative.full_cell.codec import (
    FULL_CELL_VARIANTS,
    FullCellAnalyticCodec,
    save_full_cell_analytic_codecs,
)
from phc2d.inverse.generative.full_cell.config import load_full_cell_stage_a_preflight_config
from phc2d.inverse.generative.full_cell.datasets import (
    FullCellInverseVariantDataset,
    load_full_cell_inverse_variant_datasets,
)
from phc2d.inverse.generative.full_cell.epochs import unit_circle_loss
from phc2d.inverse.generative.run_artifacts import (
    torch_save_atomic as _atomic_torch_save,
)
from phc2d.inverse.generative.run_artifacts import (
    write_history,
)
from phc2d.models.generative.analytic_stage_a import (
    FULL_CELL_STAGE_A_METHODS,
    AnalyticStageAModel,
    model_parameters,
)
from phc2d.runs import (
    RUN_LOG_NAME,
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    validate_run_artifacts,
    write_metrics,
    write_resolved_config,
    write_results,
    write_run_meta,
)
from phc2d.training import (
    DeviceConfig,
    peak_gpu_memory_mb,
    reset_peak_gpu_memory,
    resolve_device,
)


def prepare_routes(selected_variants, dataset_cfg, out):
    """Load both routes, freeze train-split normalization and persist the selected codecs."""
    route_variants = {
        "binary": tuple(item for item in selected_variants if item.startswith("binary_")),
        "graded": tuple(item for item in selected_variants if item.startswith("graded_")),
    }
    route_data: dict[str, dict[str, FullCellInverseVariantDataset]] = {}
    dataset_contracts: dict[str, Any] = {}
    all_codecs: dict[str, FullCellAnalyticCodec] = {}
    for route, variants in route_variants.items():
        if not variants:
            continue
        path = Path(str(dict(dataset_cfg[route])["path"]))
        expected_dataset_sha256 = str(
            dict(dataset_cfg[route]).get("expected_dataset_sha256", "")
        ).lower()
        dataset_sha256 = sha256_file(path)
        if expected_dataset_sha256 and dataset_sha256.lower() != expected_dataset_sha256:
            raise ValueError(
                f"Dataset SHA-256 mismatch for {route}: "
                f"{dataset_sha256} != {expected_dataset_sha256}"
            )
        loaded = load_full_cell_inverse_variant_datasets(path, variants=variants)
        if tuple(loaded) != tuple(variants):
            raise ValueError(f"Dataset route {route} does not contain its frozen variants")
        route_data[route] = loaded
        all_codecs.update({key: value.codec for key, value in loaded.items()})
        representative = next(iter(loaded.values()))
        dataset_contracts[route] = {
            "path": str(path),
            "sha256": dataset_sha256,
            "Wh_shape": list(representative.condition_mean.shape),
            "condition_mean_sha256": sha256_array(representative.condition_mean),
            "condition_std_sha256": sha256_array(representative.condition_std),
            "variants": {
                key: {
                    "samples": len(value.structures),
                    "train": int(value.idx_train.size),
                    "val": int(value.idx_val.size),
                    "test": int(value.idx_test.size),
                    "physical_width": value.codec.physical_width,
                    "encoded_width": value.codec.encoded_width,
                }
                for key, value in loaded.items()
            },
        }
        np.savez(
            out / f"condition_normalization_{route}.npz",
            mean=representative.condition_mean,
            std=representative.condition_std,
        )
    save_full_cell_analytic_codecs(all_codecs, out / "codec.resolved.json")
    return route_data, dataset_contracts


def run_full_cell_stage_a_preflight(
    config_path: str | Path,
    *,
    run_dir: str | Path | None = None,
    variants: Sequence[str] | None = None,
    methods: Sequence[str] | None = None,
    seed: int | None = None,
) -> Path:
    """Run selected single-batch Stage-A cases and write auditable artifacts."""

    config_file = Path(config_path)
    config = load_full_cell_stage_a_preflight_config(config_file)
    experiment = dict(config.get("experiment") or {})
    dataset_cfg = dict(config["datasets"])
    models_cfg = dict(config.get("models") or {})
    training_cfg = dict(config.get("training") or {})
    output_cfg = dict(config.get("output") or {})
    runtime = DeviceConfig.from_mapping(config.get("runtime"))
    selected_variants = tuple(str(item) for item in (variants or FULL_CELL_VARIANTS))
    selected_methods = tuple(str(item) for item in (methods or FULL_CELL_STAGE_A_METHODS))
    unknown_variants = sorted(set(selected_variants) - set(FULL_CELL_VARIANTS))
    unknown_methods = sorted(set(selected_methods) - set(FULL_CELL_STAGE_A_METHODS))
    if not selected_variants or unknown_variants:
        raise ValueError(f"Invalid Stage-A preflight variants: {unknown_variants}")
    if not selected_methods or unknown_methods:
        raise ValueError(f"Invalid Stage-A preflight methods: {unknown_methods}")
    if len(set(selected_variants)) != len(selected_variants):
        raise ValueError("Stage-A preflight variants must be unique")
    if len(set(selected_methods)) != len(selected_methods):
        raise ValueError("Stage-A preflight methods must be unique")
    selected_seed = int(training_cfg.get("seed", 0) if seed is None else seed)
    if selected_seed < 0:
        raise ValueError("Stage-A preflight seed must be non-negative")
    filtered = (
        selected_variants != FULL_CELL_VARIANTS
        or selected_methods != FULL_CELL_STAGE_A_METHODS
        or seed is not None
    )
    task = str(experiment.get("experiment_id", "full_cell_inverse_stage_a_preflight"))
    out = make_run_dir(task, runs_dir=output_cfg.get("runs_dir", "runs"), run_dir=run_dir)
    logger = setup_logging(
        log_file=out / RUN_LOG_NAME,
        run_meta={
            "script": "phc2d inverse full-cell-preflight",
            "config_path": str(config_file),
            "validation_boundary": "full_cell_inverse_stage_a_single_batch_no_formal_training_no_mpb",
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
        },
    )
    resolved_config = dict(config)
    resolved_config["selection"] = {
        "variants": list(selected_variants),
        "methods": list(selected_methods),
        "seed": selected_seed,
    }
    write_resolved_config(
        out,
        yaml.safe_dump(resolved_config, sort_keys=False, allow_unicode=True),
    )
    ensure_figures_dir(out)
    try:
        import torch
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError("torch is required for full-cell Stage-A preflight") from exc
    if int(dict(config.get("runtime") or {}).get("cpu_threads", 0)) > 0:
        torch.set_num_threads(int(dict(config.get("runtime") or {})["cpu_threads"]))
    device_info = resolve_device(runtime, torch_module=torch)
    device = device_info.torch_device
    batch_size = int(training_cfg["batch_size"])
    raster_shape = tuple(int(item) for item in training_cfg["raster_shape"])
    binary_temperature = float(training_cfg.get("binary_temperature", 0.01))
    raster_weight = float(training_cfg.get("raster_weight", 0.1))
    unit_circle_weight = float(training_cfg.get("unit_circle_weight", 0.05))
    learning_rate = float(training_cfg.get("learning_rate", 1.0e-4))
    weight_decay = float(training_cfg.get("weight_decay", 1.0e-5))
    torch.manual_seed(selected_seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(selected_seed)

    wall_start = time.perf_counter()
    route_data, dataset_contracts = prepare_routes(selected_variants, dataset_cfg, out)

    overrides = dict(models_cfg.get("overrides") or {})
    history: list[dict[str, Any]] = []
    checkpoint_paths: list[str] = []
    for route, datasets in route_data.items():
        for variant, dataset in datasets.items():
            local_indices = dataset.idx_train[:batch_size]
            if int(local_indices.size) != batch_size:
                raise ValueError(f"Variant {variant} has fewer than batch_size={batch_size} train rows")
            condition_np = dataset.normalized_conditions(local_indices)
            target_np = dataset.encoded_parameters[local_indices]
            condition = torch.as_tensor(condition_np, dtype=torch.float32, device=device)
            target = torch.as_tensor(target_np, dtype=torch.float32, device=device)
            reference_raster = dataset.codec.decode_soft_raster_tensor(
                target,
                grid_shape=raster_shape,
                binary_temperature=binary_temperature,
                torch=torch,
            ).detach()
            for method in selected_methods:
                case_cfg = dict(overrides.get(method) or {})
                model_args = model_parameters(
                    method=method, condition_dim=int(condition.shape[1]), output_dim=dataset.codec.encoded_width, overrides=case_cfg,
                )
                torch.manual_seed(selected_seed)
                model = AnalyticStageAModel(**model_args, torch=torch).to(device)
                optimizer = torch.optim.AdamW(
                    model.parameters(),
                    lr=learning_rate,
                    weight_decay=weight_decay,
                )
                reset_peak_gpu_memory(device, torch_module=torch)
                model.train()
                optimizer.zero_grad(set_to_none=True)
                case_start = time.perf_counter()
                prediction = model.reconstruct(condition, torch=torch)
                predicted_raster = dataset.codec.decode_soft_raster_tensor(
                    prediction,
                    grid_shape=raster_shape,
                    binary_temperature=binary_temperature,
                    torch=torch,
                )
                encoded_loss = torch.mean(torch.square(prediction - target))
                raster_loss = torch.mean(torch.square(predicted_raster - reference_raster))
                circle_loss = unit_circle_loss(prediction, dataset.codec, torch=torch)
                total_loss = encoded_loss + raster_weight * raster_loss + unit_circle_weight * circle_loss
                total_loss.backward()
                gradients = [parameter.grad.reshape(-1) for parameter in model.parameters() if parameter.grad is not None]
                if not gradients:
                    raise RuntimeError(f"No gradients produced for {variant}/{method}")
                gradient_vector = torch.cat(gradients)
                gradient_finite = bool(torch.all(torch.isfinite(gradient_vector)).item())
                gradient_norm = float(torch.linalg.vector_norm(gradient_vector).detach().cpu())
                if not gradient_finite or gradient_norm <= 0.0 or not bool(torch.isfinite(total_loss).item()):
                    raise RuntimeError(f"Invalid Stage-A backward result for {variant}/{method}")
                optimizer.step()
                model.eval()
                with torch.no_grad():
                    saved_prediction = model.reconstruct(condition, torch=torch).detach().cpu()
                case_dir = out / "cases" / variant / method
                case_dir.mkdir(parents=True, exist_ok=True)
                checkpoint = case_dir / "preflight.pt"
                _atomic_torch_save(
                    {
                        "stage": "full_cell_inverse_stage_a_preflight",
                        "variant_id": variant,
                        "method": method,
                        "model_args": model_args,
                        "state_dict": model.state_dict(),
                        "optimizer_state_dict": optimizer.state_dict(),
                        "codec": dataset.codec.to_mapping(),
                        "condition_mean": dataset.condition_mean,
                        "condition_std": dataset.condition_std,
                        "dataset_path": str(dataset.dataset_path),
                        "dataset_sha256": dataset_contracts[route]["sha256"],
                        "global_indices": dataset.global_indices[local_indices],
                        "seed": selected_seed,
                    },
                    checkpoint,
                    torch=torch,
                )
                try:
                    restored_payload = torch.load(checkpoint, map_location=device, weights_only=False)
                except TypeError:  # pragma: no cover - older torch
                    restored_payload = torch.load(checkpoint, map_location=device)
                restored = AnalyticStageAModel(**dict(restored_payload["model_args"]), torch=torch).to(device)
                restored.load_state_dict(restored_payload["state_dict"])
                restored.eval()
                with torch.no_grad():
                    restored_prediction = restored.reconstruct(condition, torch=torch).detach().cpu()
                checkpoint_match = bool(torch.equal(saved_prediction, restored_prediction))
                if not checkpoint_match:
                    raise RuntimeError(f"Checkpoint reload mismatch for {variant}/{method}")
                elapsed = float(time.perf_counter() - case_start)
                row = {
                    "route": route,
                    "variant_id": variant,
                    "method": method,
                    "batch_size": batch_size,
                    "condition_dim": int(condition.shape[1]),
                    "encoded_width": dataset.codec.encoded_width,
                    "parameter_count": int(sum(parameter.numel() for parameter in model.parameters())),
                    "encoded_loss": float(encoded_loss.detach().cpu()),
                    "raster_loss": float(raster_loss.detach().cpu()),
                    "unit_circle_loss": float(circle_loss.detach().cpu()),
                    "total_loss": float(total_loss.detach().cpu()),
                    "gradient_norm": gradient_norm,
                    "gradient_finite": gradient_finite,
                    "checkpoint_reload_exact_match": checkpoint_match,
                    "checkpoint_path": str(checkpoint),
                    "checkpoint_sha256": sha256_file(checkpoint),
                    "peak_gpu_memory_mb": peak_gpu_memory_mb(device, torch_module=torch) or 0.0,
                    "wall_time_s": elapsed,
                }
                history.append(row)
                checkpoint_paths.append(str(checkpoint))
                logger.info(
                    "Stage-A preflight pass %s/%s loss=%.6g grad=%.6g",
                    variant,
                    method,
                    row["total_loss"],
                    gradient_norm,
                )

    expected_cases = len(selected_variants) * len(selected_methods)
    if len(history) != expected_cases:
        raise RuntimeError(f"Expected {expected_cases} Stage-A cases, got {len(history)}")
    wall_time = float(time.perf_counter() - wall_start)
    if device_info.is_cuda:
        status = (
            "n40_concurrency_case_preflight_pass"
            if filtered
            else "n40_single_card_preflight_pass"
        )
    else:
        status = "cpu_case_preflight_pass" if filtered else "cpu_contract_preflight_pass"
    metrics = {
        "status": status,
        "validation_boundary": "full_cell_inverse_stage_a_single_batch_no_formal_training_no_mpb",
        "case_count": len(history),
        "selected_variants": list(selected_variants),
        "selected_methods": list(selected_methods),
        "seed": selected_seed,
        "batch_size": batch_size,
        "raster_shape": list(raster_shape),
        "all_gradients_finite_nonzero": all(
            bool(row["gradient_finite"]) and float(row["gradient_norm"]) > 0.0 for row in history
        ),
        "all_checkpoint_reloads_exact": all(bool(row["checkpoint_reload_exact_match"]) for row in history),
        "wall_time_total_s": wall_time,
        **device_info.metadata(peak_gpu_memory_mb=peak_gpu_memory_mb(device, torch_module=torch)),
    }
    write_history(out / "history.csv", history)
    write_metrics(out, metrics)
    write_results(
        out,
        {
            "status": status,
            "formal_training_started": False,
            "mpb_meep_used": False,
            "dataset_contracts": dataset_contracts,
            "case_results": history,
            "checkpoint_paths": checkpoint_paths,
            "next_gate": (
                "n40_single_card_preflight_authorization"
                if not device_info.is_cuda
                else (
                    "n40_concurrency_manifest_audit"
                    if filtered
                    else "n40_18_job_concurrency_admission"
                )
            ),
        },
    )
    write_run_meta(
        out,
        {
            "script": "phc2d inverse full-cell-preflight",
            "config_path": str(config_file),
            "validation_boundary": metrics["validation_boundary"],
            "status": status,
            "wall_time_total_s": wall_time,
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
        },
    )
    missing = validate_run_artifacts(out)
    if missing:
        raise RuntimeError(f"Full-cell Stage-A preflight artifacts are incomplete: {missing}")
    logger.info("Full-cell Stage-A preflight passed: %s", out)
    return out

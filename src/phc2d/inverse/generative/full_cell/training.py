"""Train or resume one full-cell analytic inverse generator.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import numpy as np
import yaml

from phc2d.inverse.generative.full_cell.artifacts import (
    code_revision,
    read_history,
    sha256_array,
    sha256_file,
)
from phc2d.inverse.generative.full_cell.artifacts import (
    codec_sha256 as _codec_sha256,
)
from phc2d.inverse.generative.full_cell.checkpoints import (
    publish_best_model,
    restore_progress,
)
from phc2d.inverse.generative.full_cell.codec import FULL_CELL_VARIANTS
from phc2d.inverse.generative.full_cell.config import load_full_cell_stage_a_train_config
from phc2d.inverse.generative.full_cell.datasets import (
    load_full_cell_inverse_variant_datasets,
    split_tensors,
)
from phc2d.inverse.generative.full_cell.epochs import run_epoch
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
from phc2d.plot.inverse_stage_a import plot_stage_a_history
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


def run_full_cell_stage_a_train(
    config_path: str | Path,
    *,
    variant: str,
    method: str,
    seed: int,
    run_dir: str | Path | None = None,
    stop_after_epoch: int | None = None,
) -> Path:
    """Train one full-cell Stage-A variant/method/seed with validation and resume."""

    config_file = Path(config_path)
    config = load_full_cell_stage_a_train_config(config_file)
    if variant not in FULL_CELL_VARIANTS:
        raise ValueError(f"Unknown full-cell inverse variant: {variant}")
    if method not in FULL_CELL_STAGE_A_METHODS:
        raise ValueError(f"Unknown full-cell Stage-A method: {method}")
    if int(seed) < 0:
        raise ValueError("seed must be non-negative")
    experiment = dict(config.get("experiment") or {})
    datasets_cfg = dict(config["datasets"])
    models_cfg = dict(config["models"])
    training = dict(config["training"])
    runtime = DeviceConfig.from_mapping(config.get("runtime"))
    output = dict(config.get("output") or {})
    route = "binary" if variant.startswith("binary_") else "graded"
    dataset_path = Path(str(dict(datasets_cfg[route])["path"]))
    task = (
        f"{str(experiment.get('experiment_id', 'full_cell_inverse_stage_a'))}_"
        f"{variant}_{method}_seed{int(seed)}"
    )
    out = make_run_dir(task, runs_dir=output.get("runs_dir", "runs"), run_dir=run_dir)
    validation_boundary = "full_cell_inverse_stage_a_train_no_stage_b_no_mpb"
    logger = setup_logging(
        log_file=out / RUN_LOG_NAME,
        run_meta={
            "script": "phc2d inverse full-cell-train",
            "config_path": str(config_file),
            "dataset_path": str(dataset_path),
            "variant_id": variant,
            "method": method,
            "seed": int(seed),
            "validation_boundary": validation_boundary,
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
        },
    )
    write_resolved_config(out, yaml.safe_dump(config, sort_keys=False, allow_unicode=True))
    ensure_figures_dir(out)
    try:
        import torch
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError("torch is required for full-cell Stage-A training") from exc
    runtime_raw = dict(config.get("runtime") or {})
    if int(runtime_raw.get("cpu_threads", 0)) > 0:
        torch.set_num_threads(int(runtime_raw["cpu_threads"]))
    device_info = resolve_device(runtime, torch_module=torch)
    device = device_info.torch_device
    torch.manual_seed(int(seed))
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(int(seed))

    data = load_full_cell_inverse_variant_datasets(
        dataset_path,
        variants=(variant,),
    )[variant]
    config_sha256 = sha256_file(config_file)
    dataset_sha256 = sha256_file(dataset_path)
    expected_dataset_sha256 = str(
        dict(datasets_cfg[route]).get("expected_dataset_sha256", "")
    ).lower()
    if expected_dataset_sha256 and dataset_sha256.lower() != expected_dataset_sha256:
        raise ValueError(
            f"Dataset SHA-256 mismatch for {route}: {dataset_sha256} != {expected_dataset_sha256}"
        )
    codec_sha256 = _codec_sha256(data.codec)
    revision = code_revision()
    identity = {
        "variant_id": variant,
        "method": method,
        "seed": int(seed),
        "config_sha256": config_sha256,
        "dataset_sha256": dataset_sha256,
        "codec_sha256": codec_sha256,
        "code_revision": revision,
    }
    model_cfg = dict(dict(models_cfg.get("overrides") or {}).get(method) or {})
    condition_dim = int(np.prod(data.Wh.shape[1:]))
    model_args = model_parameters(
        method=method, condition_dim=condition_dim, output_dim=data.codec.encoded_width, overrides=model_cfg,
    )
    model = AnalyticStageAModel(**model_args, torch=torch).to(device)
    learning_rate = float(dict(training["learning_rates"])[method])
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=learning_rate,
        weight_decay=float(training.get("weight_decay", 1.0e-5)),
    )
    epochs = int(training["epochs"])
    batch_size = int(training["batch_size"])
    val_batch_size = int(training["val_batch_size"])
    patience = int(training["early_stopping_patience"])
    checkpoint_epochs = {int(item) for item in training.get("checkpoint_epochs", ())}
    raster_shape = tuple(int(item) for item in training["raster_shape"])
    binary_temperature = float(training.get("binary_temperature", 0.01))
    raster_weight = float(training.get("raster_weight", 0.1))
    unit_circle_weight = float(training.get("unit_circle_weight", 0.05))
    forward_surrogate_status = str(
        dict(config.get("gates") or {}).get("forward_surrogate_status", "not_trained")
    )
    history_path = out / "history.csv"
    history = read_history(history_path)
    last_checkpoint = out / "last.pt"
    start_epoch, best_val, best_epoch, stale_epochs, history, resumed = restore_progress(
        last_checkpoint, identity, model_args, model, optimizer, history, device, torch,
    )
    if resumed:
        logger.info("Resuming Stage-A run from epoch %d", start_epoch - 1)

    train_conditions, train_targets, val_conditions, val_targets = split_tensors(data, batch_size, torch)
    reset_peak_gpu_memory(device, torch_module=torch)
    wall_start = time.perf_counter()
    completed = False
    stop_reason = "max_epochs"
    epoch_limit = epochs if stop_after_epoch is None else min(epochs, int(stop_after_epoch))
    loss_options = dict(codec=data.codec, raster_shape=raster_shape, binary_temperature=binary_temperature,
                        raster_weight=raster_weight, unit_circle_weight=unit_circle_weight)
    for epoch in range(start_epoch, epoch_limit + 1):
        epoch_start = time.perf_counter()
        epoch_metrics, epoch_train_time, epoch_eval_time = run_epoch(
            model, optimizer, train_conditions=train_conditions, train_targets=train_targets,
            val_conditions=val_conditions, val_targets=val_targets, seed=seed, epoch=epoch,
            batch_size=batch_size, val_batch_size=val_batch_size, device=device,
            non_blocking=device_info.non_blocking_transfer, loss_options=loss_options, torch=torch,
        )
        current_val = float(epoch_metrics["val_total_loss"])
        is_best = current_val < best_val
        if is_best:
            best_val = current_val
            best_epoch = epoch
            stale_epochs = 0
        else:
            stale_epochs += 1
        row = {
            "stage": "stage_a",
            "variant_id": variant,
            "method": method,
            "seed": int(seed),
            "epoch": epoch,
            "learning_rate": learning_rate,
            **epoch_metrics,
            "is_best": is_best,
            "best_epoch": best_epoch,
            "stale_epochs": stale_epochs,
            "train_time_s": epoch_train_time,
            "eval_time_s": epoch_eval_time,
            "epoch_time_s": float(time.perf_counter() - epoch_start),
        }
        history.append(row)
        write_history(history_path, history)
        checkpoint_payload = {
            **identity,
            "stage": "full_cell_inverse_stage_a",
            "epoch": epoch,
            "best_epoch": best_epoch,
            "best_val_total_loss": best_val,
            "stale_epochs": stale_epochs,
            "model_args": model_args,
            "state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "learning_rate": learning_rate,
            "condition_mean": data.condition_mean,
            "condition_std": data.condition_std,
            "codec": data.codec.to_mapping(),
            "train_global_indices_sha256": sha256_array(data.global_indices[data.idx_train]),
            "val_global_indices_sha256": sha256_array(data.global_indices[data.idx_val]),
            "test_split_touched": False,
        }
        _atomic_torch_save(checkpoint_payload, last_checkpoint, torch=torch)
        if epoch in checkpoint_epochs:
            _atomic_torch_save(
                checkpoint_payload,
                out / f"checkpoint_epoch_{epoch}.pt",
                torch=torch,
            )
        if is_best:
            _atomic_torch_save(checkpoint_payload, out / "best.pt", torch=torch)
        logger.info(
            "Stage-A epoch %d/%d train=%.6g val=%.6g best=%d stale=%d",
            epoch,
            epochs,
            float(epoch_metrics["train_total_loss"]),
            current_val,
            best_epoch,
            stale_epochs,
        )
        if stale_epochs >= patience:
            completed = True
            stop_reason = "early_stopping"
            break
    if stop_after_epoch is None and not completed:
        completed = bool(history and int(history[-1]["epoch"]) >= epochs)
    if stop_after_epoch is not None and epoch_limit < epochs:
        stop_reason = "requested_partial_stop"

    checkpoint_reload_exact = False
    model_path = out / "model.pt"
    if completed:
        probe = val_conditions[:val_batch_size].to(device)
        publish_best_model(out, model_path, model, probe, device, torch)
        checkpoint_reload_exact = True

    plot_stage_a_history(out, history)
    wall_time = float(time.perf_counter() - wall_start)
    train_time = float(sum(float(row["train_time_s"]) for row in history))
    eval_time = float(sum(float(row["eval_time_s"]) for row in history))
    status = "stage_a_train_complete" if completed else "stage_a_train_partial"
    checkpoint_files = sorted(
        path for path in out.glob("*.pt") if path.name != "last.pt" or not completed
    )
    metrics = {
        "status": status,
        "validation_boundary": validation_boundary,
        "variant_id": variant,
        "method": method,
        "seed": int(seed),
        "epochs_completed": int(history[-1]["epoch"]) if history else 0,
        "best_epoch": best_epoch,
        "best_val_total_loss": best_val,
        "stop_reason": stop_reason,
        "resumed_from_checkpoint": resumed,
        "checkpoint_reload_exact_match": checkpoint_reload_exact if completed else None,
        "train_time_s": train_time,
        "eval_time_s": eval_time,
        "wall_time_total_s": wall_time,
        "train_samples_per_s": (
            float(data.idx_train.size * len(history) / train_time) if train_time > 0.0 else 0.0
        ),
        **device_info.metadata(peak_gpu_memory_mb=peak_gpu_memory_mb(device, torch_module=torch)),
    }
    write_metrics(out, metrics)
    write_results(
        out,
        {
            "status": status,
            "formal_training_started": bool(runtime.require_accelerator),
            "mpb_meep_used": False,
            "variant_id": variant,
            "method": method,
            "seed": int(seed),
            "dataset_path": str(dataset_path),
            "dataset_sha256": dataset_sha256,
            "config_sha256": config_sha256,
            "codec_sha256": codec_sha256,
            "condition_normalization": "route_train_per_k_band",
            "train_count": int(data.idx_train.size),
            "val_count": int(data.idx_val.size),
            "test_count": int(data.idx_test.size),
            "test_split_touched": False,
            "forward_surrogate_status": forward_surrogate_status,
            "stage_b_admitted": False,
            "candidate_ranking_admitted": False,
            "inverse_mpb_replay_admitted": False,
            "best_checkpoint": str(model_path) if completed else None,
            "best_checkpoint_sha256": sha256_file(model_path) if completed else None,
            "checkpoint_files": [str(path) for path in checkpoint_files],
            "next_gate": (
                "forward_surrogate_acceptance_then_stage_b_authorization"
                if completed
                else "resume_same_run_dir"
            ),
        },
    )
    write_run_meta(
        out,
        {
            "script": "phc2d inverse full-cell-train",
            "config_path": str(config_file),
            "dataset_path": str(dataset_path),
            "variant_id": variant,
            "method": method,
            "seed": int(seed),
            "status": status,
            "validation_boundary": validation_boundary,
            "wall_time_total_s": wall_time,
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
        },
    )
    missing = validate_run_artifacts(out)
    if missing:
        raise RuntimeError(f"Full-cell Stage-A run artifacts are incomplete: {missing}")
    logger.info("Full-cell Stage-A run %s: %s", status, out)
    return out

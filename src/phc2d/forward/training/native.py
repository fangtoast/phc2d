"""Fit a registered forward model with dataset and checkpoint validation.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.artifacts import save_forward_band_arrays
from phc2d.forward.config import (
    ForwardRunConfig,
    load_forward_run_config,
)
from phc2d.forward.evaluation.native import evaluate_model
from phc2d.forward.field_prediction.schema_smoke import (
    run_forward_schema_smoke,
)
from phc2d.forward.inference import registered_model_params
from phc2d.forward.losses.native import make_forward_loss
from phc2d.forward.native_dataset import (
    is_schema_smoke,
    load_arrays,
    split_indices,
)
from phc2d.forward.training.checkpoint_io import (
    latest_epoch_checkpoint,
    save_forward_checkpoint,
)
from phc2d.forward.training.optimizer import make_optimizer
from phc2d.forward.training.run_context import (
    device_metadata_with_peak,
    finalize_run_meta,
    parameter_count,
    prepare_run,
    require_torch,
    resolve_runtime_device,
    set_seed,
    write_history,
)
from phc2d.models import build_model
from phc2d.plot.forward_metrics import save_metric_figure
from phc2d.runs import (
    write_metrics,
    write_results,
)
from phc2d.training import (
    autocast_context,
    create_grad_scaler,
    move_batch_to_device,
    reset_peak_gpu_memory,
    synchronize_device,
)


def fit_forward_config(
    config: ForwardRunConfig,
    *,
    run_dir_override: Path | None = None,
    torch_module: Any | None = None,
) -> Path:
    """Train a registered forward model from resolved config."""

    if is_schema_smoke(config):
        return run_forward_schema_smoke(config, run_dir_override=run_dir_override)

    wall_start = time.perf_counter()
    torch, DataLoader, TensorDataset = require_torch() if torch_module is None else (torch_module, torch_module.utils.data.DataLoader, torch_module.utils.data.TensorDataset)
    set_seed(config.seed, torch)
    device_info = resolve_runtime_device(config, torch)
    device = device_info.torch_device
    reset_peak_gpu_memory(device, torch_module=torch)
    run_dir, logger, run_meta = prepare_run(
        config,
        action="train",
        run_dir_override=run_dir_override,
        device_info=device_info,
    )
    logger.info("Starting local forward smoke train; this is not MPB/Meep validation.")

    setup_start = time.perf_counter()
    bundle, x, y = load_arrays(config)
    model = build_model(
        config.model_name,
        input_shape=tuple(int(v) for v in x.shape[1:]),
        output_shape=tuple(int(v) for v in y.shape[1:]),
        **registered_model_params(config.model_name, config.model_params),
    ).to(device)
    resume_checkpoint = latest_epoch_checkpoint(run_dir)
    resumed_from_checkpoint = False
    resumed_checkpoint_path: Path | None = None
    resumed_checkpoint_epoch: int | None = None
    start_epoch = 1
    if resume_checkpoint is not None and not (run_dir / "model.pt").is_file():
        checkpoint_epoch, checkpoint_path = resume_checkpoint
        payload = torch.load(checkpoint_path, map_location=device, weights_only=False)
        model.load_state_dict(payload["state_dict"])
        resumed_from_checkpoint = True
        resumed_checkpoint_path = checkpoint_path
        resumed_checkpoint_epoch = int(payload.get("epoch", checkpoint_epoch))
        start_epoch = min(int(resumed_checkpoint_epoch) + 1, config.epochs + 1)
        logger.info(
            "Resuming forward train from %s at epoch %s",
            checkpoint_path,
            resumed_checkpoint_epoch,
        )
    optimizer = make_optimizer(config, model, torch=torch)
    loss_fn = make_forward_loss(config, torch=torch)
    scaler = create_grad_scaler(device_info, device, torch_module=torch)
    train_idx = split_indices(bundle, "train")
    val_idx = split_indices(bundle, "val")
    train_loader = DataLoader(
        TensorDataset(
            torch.as_tensor(x[train_idx], dtype=torch.float32),
            torch.as_tensor(y[train_idx], dtype=torch.float32),
        ),
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=device_info.num_workers,
        pin_memory=device_info.pin_memory,
    )
    setup_time_s = time.perf_counter() - setup_start

    history: list[dict[str, Any]] = []
    train_start = time.perf_counter()
    for epoch in range(start_epoch, config.epochs + 1):
        model.train()
        batch_losses: list[float] = []
        for xb, yb in train_loader:
            xb, yb = move_batch_to_device(
                (xb, yb),
                device,
                non_blocking=device_info.non_blocking_transfer,
            )
            optimizer.zero_grad(set_to_none=True)
            with autocast_context(device_info, device, torch_module=torch):
                loss = loss_fn(model(xb), yb)
            if bool(getattr(scaler, "is_enabled", lambda: False)()):
                scaler.scale(loss).backward()
                scaler.step(optimizer)
                scaler.update()
            else:
                loss.backward()
                optimizer.step()
            batch_losses.append(float(loss.detach().cpu().item()))
        val_metrics, _ = evaluate_model(
            model=model,
            x=x,
            y=y,
            indices=val_idx,
            device=device,
            device_info=device_info,
            torch=torch,
            floor=config.relative_error_floor,
        )
        history.append(
            {
                "epoch": epoch,
                "train_loss": float(np.mean(batch_losses)) if batch_losses else 0.0,
                "val_mse": val_metrics["mse"],
                "val_mae": val_metrics["mae"],
                "val_rmse": val_metrics["rmse"],
            }
        )
        if epoch in set(config.checkpoint_epochs):
            save_forward_checkpoint(
                run_dir / f"checkpoint_epoch_{epoch}.pt",
                model=model,
                config=config,
                x=x,
                y=y,
                device_metadata=device_metadata_with_peak(device_info, torch),
                epoch=epoch,
                torch=torch,
            )
    synchronize_device(device, torch_module=torch)
    train_time_s = time.perf_counter() - train_start

    eval_idx = split_indices(bundle, config.eval_split)
    metrics, prediction = evaluate_model(
        model=model,
        x=x,
        y=y,
        indices=eval_idx,
        device=device,
        device_info=device_info,
        torch=torch,
        floor=config.relative_error_floor,
    )
    device_metadata = device_metadata_with_peak(device_info, torch)
    metrics.update(
        {
            "setup_time_s": float(setup_time_s),
            "train_time_s": float(train_time_s),
            "wall_time_total_s": float(time.perf_counter() - wall_start),
            "parameter_count": parameter_count(model),
            "n_train": int(len(train_idx)),
            "n_eval": int(len(eval_idx)),
            "input_shape": list(x.shape[1:]),
            "target_shape": list(y.shape[1:]),
            "batch_size": int(config.batch_size),
            "effective_batch_size": int(config.batch_size),
            "resumed_from_checkpoint": bool(resumed_from_checkpoint),
            "resumed_checkpoint_epoch": resumed_checkpoint_epoch,
            "resumed_checkpoint_path": str(resumed_checkpoint_path) if resumed_checkpoint_path else None,
            **device_metadata,
        }
    )
    band_artifacts = save_forward_band_arrays(
        run_dir,
        target_bands=y[eval_idx],
        surrogate_pred_bands=prediction,
    )
    checkpoint_path = run_dir / "model.pt"
    save_forward_checkpoint(
        checkpoint_path,
        model=model,
        config=config,
        x=x,
        y=y,
        device_metadata=device_metadata,
        epoch=config.epochs,
        torch=torch,
    )
    write_history(run_dir / "history.csv", history)
    write_metrics(run_dir, metrics)
    write_results(
        run_dir,
        {
            "status": "ok",
            "stage": "forward_train",
            "run_dir": str(run_dir),
            "checkpoint_path": str(checkpoint_path),
            "resumed_from_checkpoint": bool(resumed_from_checkpoint),
            "resumed_checkpoint_epoch": resumed_checkpoint_epoch,
            "resumed_checkpoint_path": str(resumed_checkpoint_path) if resumed_checkpoint_path else None,
            "model_name": config.model_name,
            "dataset_path": str(config.dataset_path),
            "smoke_only_no_mpb_meep": True,
            "band_array_artifacts": band_artifacts,
            "metrics": {key: value for key, value in metrics.items() if isinstance(value, (int, float))},
        },
    )
    save_metric_figure(run_dir, metrics)
    logger.info("Finished forward smoke train: %s", run_dir)
    run_meta.update(device_metadata)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    return run_dir


def run_forward_train(config_path: str | Path) -> Path:
    """Train a registered forward model on a tiny/smoke NPZ dataset."""
    from phc2d.forward.field_prediction.active_components import (
        is_field_eigen_v2_config,
        run_field_eigen_v2_train,
    )
    if is_field_eigen_v2_config(config_path):
        return run_field_eigen_v2_train(config_path)
    from phc2d.forward.field_prediction.supervised import (
        is_field_eigen_config,
        run_field_eigen_train,
    )
    if is_field_eigen_config(config_path):
        return run_field_eigen_train(config_path)
    return fit_forward_config(load_forward_run_config(config_path))

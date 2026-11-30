"""Evaluate a registered forward checkpoint on a named dataset split.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import time
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.artifacts import save_forward_band_arrays
from phc2d.forward.config import (
    ForwardRunConfig,
    load_forward_run_config,
)
from phc2d.forward.evaluation.band_errors import compute_metrics
from phc2d.forward.inference import build_forward_eval_model
from phc2d.forward.native_dataset import (
    is_schema_smoke,
    load_arrays,
    split_indices,
)
from phc2d.forward.training.checkpoint_io import (
    latest_checkpoint_for_config,
)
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
from phc2d.plot.forward_metrics import save_metric_figure
from phc2d.runs import (
    write_metrics,
    write_results,
)
from phc2d.training import (
    ResolvedDeviceInfo,
    autocast_context,
    reset_peak_gpu_memory,
    synchronize_device,
)


def evaluate_forward_config(
    config: ForwardRunConfig,
    *,
    run_dir_override: Path | None = None,
    torch_module: Any | None = None,
) -> Path:
    """Evaluate a registered forward model or checkpoint from resolved config."""

    if is_schema_smoke(config):
        raise RuntimeError("Schema-only mode is for train-side smoke only in this repository stage.")

    wall_start = time.perf_counter()
    torch = require_torch()[0] if torch_module is None else torch_module
    set_seed(config.seed, torch)
    device_info = resolve_runtime_device(config, torch)
    device = device_info.torch_device
    reset_peak_gpu_memory(device, torch_module=torch)
    discovered_checkpoint = latest_checkpoint_for_config(config)
    if discovered_checkpoint is not None and config.checkpoint_path is None:
        config = replace(config, checkpoint_path=discovered_checkpoint)
    run_dir, logger, run_meta = prepare_run(
        config,
        action="eval",
        run_dir_override=run_dir_override,
        device_info=device_info,
    )
    logger.info("Starting local forward smoke eval; this is not MPB/Meep validation.")

    setup_start = time.perf_counter()
    bundle, x, y = load_arrays(config)
    model, model_name = build_forward_eval_model(
        config,
        tuple(int(v) for v in x.shape[1:]),
        tuple(int(v) for v in y.shape[1:]),
        torch,
        device,
    )
    checkpoint_loaded = config.checkpoint_path is not None
    setup_time_s = time.perf_counter() - setup_start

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
            "wall_time_total_s": float(time.perf_counter() - wall_start),
            "parameter_count": parameter_count(model),
            "n_eval": int(len(eval_idx)),
            "input_shape": list(x.shape[1:]),
            "target_shape": list(y.shape[1:]),
            "checkpoint_loaded": checkpoint_loaded,
            "batch_size": int(config.batch_size),
            "effective_batch_size": int(config.batch_size),
            **device_metadata,
        }
    )
    band_artifacts = save_forward_band_arrays(
        run_dir,
        target_bands=y[eval_idx],
        surrogate_pred_bands=prediction,
    )
    write_history(
        run_dir / "history.csv",
        [
            {
                "split": config.eval_split,
                "mse": metrics["mse"],
                "mae": metrics["mae"],
                "rmse": metrics["rmse"],
            }
        ],
    )
    write_metrics(run_dir, metrics)
    write_results(
        run_dir,
        {
            "status": "ok",
            "stage": "forward_eval",
            "run_dir": str(run_dir),
            "checkpoint_path": str(config.checkpoint_path) if config.checkpoint_path else None,
            "checkpoint_loaded": checkpoint_loaded,
            "model_name": model_name,
            "dataset_path": str(config.dataset_path),
            "smoke_only_no_mpb_meep": True,
            "band_array_artifacts": band_artifacts,
            "metrics": {key: value for key, value in metrics.items() if isinstance(value, (int, float))},
        },
    )
    save_metric_figure(run_dir, metrics)
    logger.info("Finished forward smoke eval: %s", run_dir)
    run_meta.update(device_metadata)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    return run_dir


def run_forward_eval(config_path: str | Path) -> Path:
    """Evaluate a frozen forward model or checkpoint on a configured split."""
    from phc2d.forward.field_prediction.active_components import (
        is_field_eigen_v2_config,
        run_field_eigen_v2_eval,
    )
    if is_field_eigen_v2_config(config_path):
        return run_field_eigen_v2_eval(config_path)
    from phc2d.forward.field_prediction.supervised import (
        is_field_eigen_config,
        run_field_eigen_eval,
    )
    if is_field_eigen_config(config_path):
        return run_field_eigen_eval(config_path)
    return evaluate_forward_config(load_forward_run_config(config_path))


def evaluate_model(
    *,
    model: Any,
    x: np.ndarray,
    y: np.ndarray,
    indices: np.ndarray,
    device: Any,
    device_info: ResolvedDeviceInfo | None = None,
    torch: Any,
    floor: float,
) -> tuple[dict[str, Any], np.ndarray]:
    model.eval()
    x_tensor = torch.as_tensor(x[indices], dtype=torch.float32, device=device)
    synchronize_device(device, torch_module=torch)
    start = time.perf_counter()
    with torch.no_grad():
        amp_context = autocast_context(device_info, device, torch_module=torch) if device_info is not None else nullcontext()
        with amp_context:
            pred_tensor = model(x_tensor)
    synchronize_device(device, torch_module=torch)
    pred = pred_tensor.detach().cpu().numpy()
    elapsed = time.perf_counter() - start
    metrics = compute_metrics(y[indices], pred, floor=floor, elapsed_s=elapsed)
    return metrics, pred

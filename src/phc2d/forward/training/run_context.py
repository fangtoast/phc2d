"""Runtime placement, seeds and run metadata for native forward execution.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import csv
import logging
import os
import random
from datetime import datetime
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.forward.config import ForwardRunConfig
from phc2d.runs import (
    RUN_LOG_NAME,
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_resolved_config,
    write_run_meta,
)
from phc2d.training import (
    ResolvedDeviceInfo,
    collect_device_metadata,
    peak_gpu_memory_mb,
    resolve_device,
)


def require_torch() -> Any:
    try:
        import torch
        from torch.utils.data import DataLoader, TensorDataset
    except ImportError as exc:
        raise ImportError(
            "Native forward train/eval requires optional dependency 'torch'. "
            "Install the train extra or run in WSL Ubuntu conda meep_env."
        ) from exc
    return torch, DataLoader, TensorDataset


def resolve_runtime_device(config: ForwardRunConfig, torch: Any) -> ResolvedDeviceInfo:
    return resolve_device(config.runtime, torch_module=torch)


def set_seed(seed: int, torch: Any) -> None:
    random.seed(int(seed))
    np.random.seed(int(seed))
    torch.manual_seed(int(seed))
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(int(seed))


def parameter_count(model: Any) -> int:
    return int(sum(int(param.numel()) for param in model.parameters()))


def write_history(path: Path, rows: list[Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(key)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def prepare_run(
    config: ForwardRunConfig,
    action: str,
    *,
    run_dir_override: Path | None = None,
    device_info: ResolvedDeviceInfo | None = None,
) -> tuple[Path, logging.Logger, dict[str, Any]]:
    run_dir = make_run_dir(
        config.experiment_id,
        runs_dir=config.runs_dir,
        run_dir=run_dir_override or config.run_dir,
    )
    run_start = datetime.now().astimezone()
    run_meta = {
        "script": f"phc2d forward {action}",
        "config_path": str(config.source_path),
        "dataset_path": str(config.dataset_path),
        "experiment_id": config.experiment_id,
        "validation_boundary": "local_smoke_no_mpb_meep",
        "pid": os.getpid(),
        "start_timestamp": run_start.isoformat(),
    }
    if device_info is not None:
        run_meta.update(collect_device_metadata(device_info, config.runtime))
    logger = setup_logging(
        log_file=run_dir / RUN_LOG_NAME,
        run_meta=run_meta,
    )
    write_resolved_config(run_dir, config.to_resolved_yaml())
    ensure_figures_dir(run_dir)
    return run_dir, logger, run_meta


def device_metadata_with_peak(device_info: ResolvedDeviceInfo, torch: Any) -> dict[str, Any]:
    return device_info.metadata(
        peak_gpu_memory_mb=peak_gpu_memory_mb(device_info.torch_device, torch_module=torch)
        if device_info.record_peak_memory
        else None
    )


def finalize_run_meta(run_dir: Path, run_meta: Mapping[str, Any], *, wall_time_s: float | None = None) -> None:
    payload = dict(run_meta)
    payload["end_timestamp"] = datetime.now().astimezone().isoformat()
    if wall_time_s is not None:
        payload["wall_time_total_s"] = float(wall_time_s)
    write_run_meta(run_dir, payload)

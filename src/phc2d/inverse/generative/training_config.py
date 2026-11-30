"""Optimizer schedules, runtime placement and peak memory for inverse training.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any

from phc2d.inverse.config import GenerativeInverseConfig
from phc2d.inverse.runtime_support import learning_rate_label
from phc2d.training import (
    ResolvedDeviceInfo,
    peak_gpu_memory_mb,
    resolve_device,
)


def configured_learning_rates(cfg: GenerativeInverseConfig) -> tuple[float, ...]:
    return tuple(float(item) for item in cfg.learning_rates) or (float(cfg.learning_rate),)


def seed_lr_suffix(cfg: GenerativeInverseConfig, seed: int) -> str:
    suffix = f"seed{int(seed)}"
    if len(configured_learning_rates(cfg)) > 1:
        suffix = f"{suffix}_{learning_rate_label(cfg.learning_rate)}"
    return suffix


def make_inverse_optimizer(cfg: GenerativeInverseConfig, parameters: Any, *, torch: Any) -> Any:
    name = str(cfg.optimizer).lower()
    if name == "adamw":
        return torch.optim.AdamW(parameters, lr=float(cfg.learning_rate), weight_decay=float(cfg.weight_decay))
    if name == "adam":
        return torch.optim.Adam(parameters, lr=float(cfg.learning_rate), weight_decay=float(cfg.weight_decay))
    raise ValueError(f"Unsupported inverse optimizer: {cfg.optimizer!r}")


def resolve_runtime_device(cfg: GenerativeInverseConfig, torch: Any) -> ResolvedDeviceInfo:
    return resolve_device(cfg.runtime, torch_module=torch)


def device_metadata_with_peak(device_info: ResolvedDeviceInfo, torch: Any) -> dict[str, Any]:
    return device_info.metadata(
        peak_gpu_memory_mb=peak_gpu_memory_mb(device_info.torch_device, torch_module=torch)
        if device_info.record_peak_memory
        else None
    )

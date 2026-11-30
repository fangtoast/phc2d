"""Construct the configured native forward optimizer.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any

from phc2d.forward.config import ForwardRunConfig


def make_optimizer(config: ForwardRunConfig, model: Any, *, torch: Any) -> Any:
    """Build the configured optimizer."""

    name = config.optimizer.lower()
    if name == "adamw":
        return torch.optim.AdamW(
            model.parameters(),
            lr=float(config.learning_rate),
            weight_decay=float(config.weight_decay),
        )
    if name == "adam":
        return torch.optim.Adam(
            model.parameters(),
            lr=float(config.learning_rate),
            weight_decay=float(config.weight_decay),
        )
    raise ValueError(f"Unsupported optimizer: {config.optimizer!r}")

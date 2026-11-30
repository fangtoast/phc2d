"""Save and resolve compatible native forward checkpoints.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.forward.config import ForwardRunConfig


def save_forward_checkpoint(
    path: Path,
    *,
    model: Any,
    config: ForwardRunConfig,
    x: np.ndarray,
    y: np.ndarray,
    device_metadata: Mapping[str, Any],
    epoch: int,
    torch: Any,
) -> None:
    """Save a forward model checkpoint with the unified payload schema."""

    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "model_name": config.model_name,
            "model_params": config.model_params,
            "input_shape": tuple(int(v) for v in x.shape[1:]),
            "output_shape": tuple(int(v) for v in y.shape[1:]),
            "state_dict": model.state_dict(),
            "resolved_config": config.to_resolved_dict(),
            "device_metadata": dict(device_metadata),
            "epoch": int(epoch),
        },
        path,
    )


def latest_epoch_checkpoint(run_dir: Path) -> tuple[int, Path] | None:
    """Return the highest numbered epoch checkpoint in a run directory."""

    best: tuple[int, Path] | None = None
    for path in run_dir.glob("checkpoint_epoch_*.pt"):
        stem = path.stem
        try:
            epoch = int(stem.rsplit("_", 1)[1])
        except (IndexError, ValueError):
            continue
        if best is None or epoch > best[0]:
            best = (epoch, path)
    return best


def latest_checkpoint_for_config(config: ForwardRunConfig) -> Path | None:
    """Return the newest checkpoint from a prior run with the same experiment id."""

    if config.checkpoint_path is not None:
        return config.checkpoint_path
    candidates = []
    for path in config.runs_dir.glob(f"*/{config.experiment_id}_*/model.pt"):
        if path.is_file():
            candidates.append(path)
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.stat().st_mtime)

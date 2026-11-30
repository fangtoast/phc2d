"""Read full-cell surrogate checkpoints and their training-target statistics.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

import numpy as np


def read_full_cell_weights(path: Path, *, device: Any, torch: Any) -> Any:
    """Read weights on the requested device, including on legacy Torch builds."""

    try:
        return torch.load(path, map_location=device, weights_only=True)
    except TypeError:
        return torch.load(path, map_location=device)


def load_full_cell_checkpoint(path: Path, *, device: Any, torch: Any) -> dict[str, Any]:
    """Read a frozen full-cell training payload with its model state dictionary."""

    payload = read_full_cell_weights(path, device=device, torch=torch)
    if not isinstance(payload, dict) or "state_dict" not in payload:
        raise ValueError(f"invalid checkpoint payload: {path}")
    return payload


def checkpoint_array(value: Any, *, dtype: Any = np.float32) -> np.ndarray:
    """Convert a saved tensor or array to a CPU array of the requested dtype."""

    if hasattr(value, "detach"):
        value = value.detach().cpu().numpy()
    return np.asarray(value, dtype=dtype)


def full_cell_target_normalizer(
    payload: Mapping[str, Any], *, lane: str | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Return the source training statistics, selecting the named lane for a joint checkpoint."""

    if lane is None:
        return checkpoint_array(payload["target_mean"]), checkpoint_array(payload["target_std"])
    normalizer = dict(payload["target_normalizers"])[lane]
    return checkpoint_array(normalizer["mean"]), checkpoint_array(normalizer["std"])

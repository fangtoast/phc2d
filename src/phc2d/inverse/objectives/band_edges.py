"""Smooth band-edge and target-margin objectives on sampled dispersion bands.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import math
from typing import Any


def smooth_target_margin(bands: Any, *, lower_band: int, target_frequency: float,
                         beta: float) -> Any:
    """Conservative smooth sampled margin for a batch of band matrices.

    Band numbers are one-based. Exact max/min should be used to rank hard
    geometries; this smooth objective is only an optimization approximation.
    """
    import torch

    if (not math.isfinite(target_frequency) or target_frequency <= 0
            or not math.isfinite(beta) or beta <= 0):
        raise ValueError('target frequency and beta must be finite and positive')
    if (bands.ndim != 3 or bands.shape[0] == 0 or bands.shape[1] == 0
            or isinstance(lower_band, bool) or not isinstance(lower_band, int)
            or not 1 <= lower_band < bands.shape[2]):
        raise ValueError('expected batch, k and adjacent band dimensions')
    edges = smooth_band_edges(bands, lower_band=lower_band, beta=beta)
    margins = torch.stack((target_frequency - edges[:, 0], edges[:, 1] - target_frequency), dim=1)
    return -2 * torch.logsumexp(-beta * margins, dim=1) / (beta * target_frequency)


def smooth_band_edges(bands: Any, *, lower_band: int, beta: float) -> Any:
    """Return differentiable upper/lower extrema of an adjacent band pair."""
    import torch

    if (bands.ndim != 3 or bands.shape[0] == 0 or bands.shape[1] == 0
            or isinstance(lower_band, bool) or not isinstance(lower_band, int)
            or not 1 <= lower_band < bands.shape[2] or not math.isfinite(beta) or beta <= 0):
        raise ValueError('invalid bands, band pair, or smoothing parameter')
    lower = torch.logsumexp(beta * bands[:, :, lower_band - 1], dim=1) / beta
    upper = -torch.logsumexp(-beta * bands[:, :, lower_band], dim=1) / beta
    return torch.stack((lower, upper), dim=1)

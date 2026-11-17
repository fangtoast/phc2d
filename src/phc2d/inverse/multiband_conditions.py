"""Encoding of optional bandgap conditions for two-stage diffusion.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import math
import numpy as np
from phc2d.data.target_specs import InverseTargetSpec


def encode_bandgap_target(target: InverseTargetSpec | None, *, num_bands: int,
                          frequency_scale: float = 1.0, gap_scale: float = 1.0) -> np.ndarray:
    """Encode band pair, optional continuous values and explicit presence flags."""
    if num_bands < 2 or frequency_scale <= 0 or gap_scale <= 0:
        raise ValueError('invalid band count or scale')
    result = np.zeros(num_bands - 1 + 4, dtype=np.float32)
    if target is None:
        return result
    lower, upper = target.band_indices
    if upper != lower + 1 or lower < 1 or upper > num_bands:
        raise ValueError('target must name an available adjacent band pair')
    result[lower - 1] = 1.0
    for offset, value, scale in ((0, target.target_frequency, frequency_scale),
                                 (2, target.target_gap, gap_scale)):
        if value is not None:
            if not math.isfinite(value) or value < 0:
                raise ValueError('condition values must be finite and non-negative')
            result[num_bands - 1 + offset] = value / scale
            result[num_bands + offset] = 1.0
    return result


def positive_gap_records(bands: np.ndarray, *, min_width: float = 0.0) -> list[dict]:
    """Extract every sampled-BZ adjacent positive gap from frequency-sorted bands."""
    values = np.asarray(bands)
    if values.ndim != 3 or values.shape[1] == 0 or values.shape[2] < 2:
        raise ValueError('bands must have shape [samples,k,bands]')
    if not np.isfinite(values).all() or np.any(np.diff(values, axis=-1) < -1e-6):
        raise ValueError('bands must be finite and frequency sorted')
    if not math.isfinite(min_width) or min_width < 0:
        raise ValueError('min_width must be finite and non-negative')
    lower = values[:, :, :-1].max(axis=1)
    upper = values[:, :, 1:].min(axis=1)
    samples, pairs = np.nonzero((upper > lower) & ((upper - lower) >= min_width))
    return [{'sample_index': int(i), 'lower_band': int(j + 1),
             'lower_edge': float(lower[i, j]), 'upper_edge': float(upper[i, j])}
            for i, j in zip(samples, pairs)]


def encode_bandgap_targets(targets, *, num_bands: int, frequency_scale: float = 1.0,
                           gap_scale: float = 1.0) -> np.ndarray:
    """Build a batch containing unconditional and adjacent-band conditions."""
    encode_bandgap_target(None, num_bands=num_bands, frequency_scale=frequency_scale, gap_scale=gap_scale)
    encoded = [encode_bandgap_target(item, num_bands=num_bands,
                                    frequency_scale=frequency_scale, gap_scale=gap_scale)
               for item in targets]
    if not encoded:
        return np.empty((0, num_bands + 3), dtype=np.float32)
    return np.stack(encoded)

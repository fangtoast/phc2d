"""Conservative model-predicted adjacent-band degeneracy screening."""
from __future__ import annotations

import numpy as np


def near_degenerate_mask(frequencies, bands_one_based, *, threshold=1e-4):
    """Flag small adjacent gaps and the highest band lacking an upper guard."""
    w = np.asarray(frequencies, dtype=float)
    bands = np.asarray(bands_one_based, dtype=int)
    if (w.ndim != 2 or w.shape[1] < 2 or bands.shape != (len(w),) or not np.isfinite(w).all()
            or (bands < 1).any() or (bands > w.shape[1]).any() or threshold <= 0):
        raise ValueError('invalid predicted degeneracy inputs')
    result = np.zeros(len(w), dtype=bool)
    for i, one_based in enumerate(bands):
        j = one_based-1
        if j == w.shape[1]-1:
            result[i] = True  # Upper neighbor was not predicted.
        for neighbor in (j-1, j+1):
            if 0 <= neighbor < w.shape[1]:
                scale = max(abs(w[i, j]), abs(w[i, neighbor]), 1e-8)
                result[i] |= abs(w[i, j]-w[i, neighbor])/scale <= threshold
    return result

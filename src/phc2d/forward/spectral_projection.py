"""Shared operations on standardized training spectra."""

from __future__ import annotations

import numpy as np


def training_pca(standardized_train):
    """Fit only to supplied training rows in decreasing variance order."""
    z = np.asarray(standardized_train, dtype=np.float64)
    if z.ndim != 2 or len(z) < 2 or not np.isfinite(z).all():
        raise ValueError("expected finite training spectra [cell, frequency]")
    center = z.mean(axis=0)
    z = z - center
    _, basis = np.linalg.eigh(z.T @ z)
    return center, basis[:, ::-1]

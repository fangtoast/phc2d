"""Fit small correction heads on paired physical-frequency band edges."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def _edge_matrix(values):
    edges = np.asarray(values, dtype=np.float64)
    if edges.ndim != 2 or edges.shape[1] != 2 or not np.isfinite(edges).all():
        raise ValueError("band edges must be finite (n, 2) pairs")
    return edges


@dataclass(frozen=True)
class EdgeCorrection:
    """Add a fitted two-output residual without imposing a positive band gap."""

    center: np.ndarray
    scale: np.ndarray
    slopes: np.ndarray
    offset: np.ndarray

    def predict(self, predicted):
        predicted = _edge_matrix(predicted)
        standardized = (predicted - self.center) / self.scale
        return predicted + standardized @ self.slopes + self.offset


def fit_edge_correction(predicted, observed, *, method: str, ridge_strength: float):
    """Fit a constant or regularized affine residual using calibration rows only."""
    predicted = _edge_matrix(predicted)
    observed = _edge_matrix(observed)
    if predicted.shape != observed.shape or not len(predicted):
        raise ValueError("expected matching nonempty predicted and observed edge pairs")
    if not np.isfinite(ridge_strength) or ridge_strength <= 0:
        raise ValueError("ridge strength must be finite and positive")
    residual = observed - predicted
    center = predicted.mean(axis=0)
    scale = predicted.std(axis=0)
    scale[scale <= np.finfo(np.float64).eps] = 1.0
    slopes = np.zeros((2, 2))
    offset = np.zeros(2)
    if method == "median_offset":
        offset = np.median(residual, axis=0)
    elif method == "affine_residual":
        standardized = (predicted - center) / scale
        gram = standardized.T @ standardized + len(predicted) * ridge_strength * np.eye(2)
        offset = residual.mean(axis=0)
        slopes = np.linalg.solve(gram, standardized.T @ (residual - offset))
    elif method != "identity":
        raise ValueError(f"unknown edge correction method {method!r}")
    return EdgeCorrection(center, scale, slopes, offset)

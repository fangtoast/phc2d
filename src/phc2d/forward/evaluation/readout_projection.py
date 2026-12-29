"""Least-squares representation diagnostics using known spectra, never forward predictions."""

from __future__ import annotations

import numpy as np

from phc2d.forward.spectral_projection import training_pca as training_pca


def affine_space(weight, bias, scale, offset):
    """Return the relaxed affine output space of a linear readout after LayerNorm."""
    weight, bias, scale, offset = (np.asarray(x, dtype=np.float64)
                                   for x in (weight, bias, scale, offset))
    if (weight.ndim != 2 or bias.shape != (weight.shape[0],)
            or scale.shape != (weight.shape[1],) or offset.shape != scale.shape):
        raise ValueError("incompatible readout and LayerNorm dimensions")
    centered = weight * scale
    centered -= centered.mean(axis=1, keepdims=True)
    u, s, _ = np.linalg.svd(centered, full_matrices=False)
    tol = max(centered.shape) * np.finfo(s.dtype).eps * s.max()
    return bias + weight @ offset, u[:, s > tol]


def reconstruct(physical, mean, std, center, basis):
    """Project a known spectrum using the training loss metric, then restore physical units."""
    mean, std = (np.asarray(x, dtype=np.float64) for x in (mean, std))
    if physical.shape[1:] != mean.shape or mean.shape != std.shape or not (std > 0).all():
        raise ValueError("normalizer must match the physical spectrum")
    z = ((physical - mean) / std).reshape(len(physical), -1)
    fitted = center + ((z - center) @ basis) @ basis.T
    return fitted.reshape(physical.shape) * std + mean

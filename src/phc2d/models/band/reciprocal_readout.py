"""Fold time reversal into a dense band readout for reciprocal media."""

from __future__ import annotations

import numpy as np


def opposite_wavevector_indices(k_points, *, atol=1e-6):
    """Pair fractional reciprocal-lattice coordinates up to integer translations."""
    k = np.asarray(k_points, dtype=np.float64)
    if k.ndim != 2 or min(k.shape) == 0 or not np.isfinite(k).all() or not 0 < atol < 0.5:
        raise ValueError("expected finite fractional wavevectors and a tolerance below 1/2")
    total = k[:, None, :] + k[None, :, :]
    matches = np.max(np.abs(total - np.rint(total)), axis=-1) <= atol
    if not (matches.sum(axis=1) == 1).all():
        raise ValueError("each wavevector must have a unique opposite partner")
    return np.argmax(matches, axis=1)


def fold_reciprocal_readout_(linear, mean, std, partners):
    """Modify only the final Linear in memory; paired physical frequencies coincide."""
    import torch

    if not isinstance(linear, torch.nn.Linear) or linear.bias is None:
        raise ValueError("expected the final affine projection of a dense band head")
    weight = linear.weight.detach()
    opts = {"device": weight.device, "dtype": torch.float64}
    mu = torch.as_tensor(mean, **opts)
    sigma = torch.as_tensor(std, **opts)
    if (mu.ndim != 2 or mu.shape != sigma.shape or mu.numel() != linear.out_features
            or not torch.isfinite(mu).all() or not torch.isfinite(sigma).all() or (sigma <= 0).any()):
        raise ValueError("expected finite per-output statistics with positive scales")
    p = torch.as_tensor(partners, device=weight.device)
    if (p.dtype not in (torch.int32, torch.int64) or p.shape != (mu.shape[0],)
            or (p < 0).any() or (p >= len(p)).any()
            or not torch.equal(p[p], torch.arange(len(p), device=p.device))):
        raise ValueError("invalid reciprocal partner mapping")
    weights = weight.double().reshape(*mu.shape, -1)
    physical_weights = weights * sigma[..., None]
    physical_bias = linear.bias.detach().double().reshape_as(mu) * sigma + mu
    averaged_weights = (physical_weights + physical_weights[p]) / (2 * sigma[..., None])
    averaged_bias = ((physical_bias + physical_bias[p]) * 0.5 - mu) / sigma
    with torch.no_grad():
        linear.weight.copy_(averaged_weights.reshape_as(weight))
        linear.bias.copy_(averaged_bias.reshape_as(linear.bias))

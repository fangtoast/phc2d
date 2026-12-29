"""Cache per-structure neural features for repeated physical-k queries."""
from __future__ import annotations

from typing import Any

import numpy as np


class ContinuousBandOracle:
    """A frozen continuous head with physical-frequency output and slopes."""

    def __init__(self, model: Any, structure: Any, mean: Any, std: Any):
        import torch

        self.model = model.eval()
        device = next(model.parameters()).device
        x = torch.as_tensor(structure, dtype=torch.float32, device=device)
        if x.ndim == 2:
            x = x[None]
        if x.ndim != 3 or len(x) != 1:
            raise ValueError('oracle expects exactly one structure')
        self.mean = torch.as_tensor(mean, dtype=x.dtype, device=device)
        self.std = torch.as_tensor(std, dtype=x.dtype, device=device)
        if self.mean.ndim != 1 or self.std.shape != self.mean.shape or not bool((self.std > 0).all()):
            raise ValueError('normalization must contain one positive scale per band')
        with torch.no_grad():
            self.latent = self.model.encode_structure(x).detach()

    def frequencies(self, points):
        import torch

        k = torch.as_tensor(np.asarray(points), dtype=self.latent.dtype, device=self.latent.device)
        if k.ndim != 2 or k.shape[1] != 2:
            raise ValueError('expected k points with shape (K, 2)')
        with torch.no_grad():
            y = self.model.head(self.latent, k)[0] * self.std + self.mean
        return y.detach().cpu().numpy()

    def frequency_and_gradient(self, point, band_one_based):
        import torch

        if not 1 <= int(band_one_based) <= len(self.mean):
            raise ValueError('invalid band')
        k = torch.as_tensor(point, dtype=self.latent.dtype, device=self.latent.device).reshape(1, 2)
        with torch.enable_grad():
            k = k.detach().requires_grad_(True)
            y = self.model.head(self.latent, k)[0, 0, int(band_one_based) - 1]
            y = y * self.std[int(band_one_based) - 1] + self.mean[int(band_one_based) - 1]
            gradient = torch.autograd.grad(y, k)[0][0]
        return float(y.detach()), gradient.detach().cpu().numpy()

    def frequencies_and_gradients(self, points, bands_one_based):
        """Evaluate independent point-band derivatives in one autograd call."""
        import torch

        points = np.asarray(points)
        bands = np.asarray(bands_one_based, dtype=np.int64)
        if (points.ndim != 2 or points.shape[1] != 2 or bands.shape != (len(points),) or not np.isfinite(points).all()
                or not len(points) or (bands < 1).any() or (bands > len(self.mean)).any()):
            raise ValueError('invalid point-band gradient batch')
        k = torch.as_tensor(points, dtype=self.latent.dtype, device=self.latent.device).detach().requires_grad_(True)
        index = torch.as_tensor(bands-1, dtype=torch.long, device=self.latent.device)
        with torch.enable_grad():
            outputs = self.model.head(self.latent, k)[0]
            chosen = outputs[torch.arange(len(k), device=k.device), index]*self.std[index]+self.mean[index]
            gradients = torch.autograd.grad(chosen.sum(), k)[0]
        return chosen.detach().cpu().numpy(), gradients.detach().cpu().numpy()


class HybridBandOracle:
    """A frozen F-Eigen model with a reusable corrected material tensor."""

    def __init__(self, model: Any, structure: Any):
        import torch

        self.model = model.eval()
        device = next(model.parameters()).device
        x = torch.as_tensor(structure, dtype=torch.float32, device=device)
        if x.ndim == 2:
            x = x[None]
        if x.ndim != 3 or len(x) != 1:
            raise ValueError('oracle expects exactly one structure')
        with torch.no_grad():
            self.theta = self.model.corrected_tensor(x)
        self.device = device

    def frequencies(self, points):
        import torch

        k = torch.as_tensor(np.asarray(points), dtype=torch.float64, device=self.device)
        if k.ndim != 2 or k.shape[1] != 2:
            raise ValueError('expected k points with shape (K, 2)')
        with torch.no_grad():
            y = self.model.dispersion_from_tensor(self.theta, k_points=k)[0]
        return y.detach().cpu().numpy()

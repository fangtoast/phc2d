"""Differentiable finite plane-wave TE edges on a square periodic cell."""

from __future__ import annotations


class BlochEdgeOperator:
    """Apply the sampled Hz eigenproblem to material fractions in [0, 1].

    Wavevectors use reciprocal-lattice units (x, y); grids use (row y, column x).
    The cutoff retains integer components from -cutoff through cutoff along each axis.
    Edges use a/lambda. Autograd gives a local derivative at simple isolated extrema.
    """

    def __init__(self, shape, k_points, *, cutoff, lower_band=4, epsilon=(1.0, 8.9)):
        import torch

        self.shape = tuple(shape)
        if len(self.shape) != 2 or cutoff < 1 or min(shape) <= 4 * cutoff:
            raise ValueError("material grid must resolve differences of retained reciprocal vectors")
        if lower_band < 1 or lower_band + 2 > (2 * cutoff + 1) ** 2:
            raise ValueError("requested band pair needs a higher guard mode")
        if not 0 < epsilon[0] < epsilon[1]:
            raise ValueError("expected increasing positive dielectric constants")
        self.epsilon = epsilon
        self.band = lower_band - 1
        k = torch.as_tensor(k_points, dtype=torch.float64)
        if k.ndim != 2 or k.shape[1] != 2 or not len(k) or not torch.isfinite(k).all():
            raise ValueError("k_points must contain finite reduced wavevectors of shape (K, 2)")
        axis = torch.arange(-cutoff, cutoff + 1, device=k.device)
        g = torch.cartesian_prod(axis, axis)
        diff = g[:, None] - g[None]
        self.indices = (diff[..., 1] % shape[0], diff[..., 0] % shape[1])
        q = k[:, None] + g
        self.products = q @ q.transpose(1, 2)

    def evaluate(self, fraction):
        """Return edges, active k indices, and frequency separation from competing modes and extrema."""
        import torch

        if fraction.ndim != 3 or tuple(fraction.shape[-2:]) != self.shape:
            raise ValueError("expected a batch of material fractions on the configured grid")
        if not fraction.is_floating_point():
            fraction = fraction.to(torch.float64)
        a, b = self.epsilon
        eta = (a + (b - a) * fraction).reciprocal()
        coefficients = torch.fft.fft2(eta, norm="forward")
        row, col = self.indices
        matrix = coefficients[:, row.to(fraction.device), col.to(fraction.device)][:, None] * self.products.to(fraction)
        squared = torch.linalg.eigvalsh(matrix)
        frequencies = squared.clamp_min(torch.finfo(squared.dtype).tiny).sqrt()
        low, kl = frequencies[:, :, self.band].max(1)
        high, ku = frequencies[:, :, self.band + 1].min(1)
        index = torch.arange(len(fraction), device=fraction.device)
        gaps = []
        for band, active, sign in ((self.band, kl, 1), (self.band + 1, ku, -1)):
            f = frequencies[index, active]
            separation = f[:, band + 1] - f[:, band]
            if band:
                separation = torch.minimum(separation, f[:, band] - f[:, band - 1])
            if frequencies.shape[1] > 1:
                top = (sign * frequencies[:, :, band]).topk(2).values
                separation = torch.minimum(separation, top[:, 0] - top[:, 1])
            gaps.append(separation)
        return torch.stack([low, high], 1), torch.stack([kl, ku], 1), torch.stack(gaps, 1)

"""Smooth kinetic windows for reciprocal-space Bloch operators."""

import math


def kinetic_weights(k, g, r0_sq, rcut_sq):
    """Return wavevectors, window and two smooth kinetic weights."""
    import torch

    if not 0 < r0_sq < rcut_sq:
        raise ValueError("Expected 0 < r0_sq < rcut_sq")
    # Leave the two boundary representatives distinct for periodicity tests.
    k = torch.where(k.abs() > 0.5 + 1e-9, k - torch.round(k), k)
    q = k[:, None, :] + g[None, :, :]
    q2 = q.square().sum(-1)
    t = ((q2 - r0_sq) / (rcut_sq - r0_sq)).clamp(0, 1)
    w = 1 - t.pow(3) * (10 - 15 * t + 6 * t.square())
    xi = (q2 / r0_sq).clamp(0, 1)
    return q, w, w * torch.cos(math.pi * xi / 2), w * torch.sin(math.pi * xi / 2)


def validate_enclosure(g, rcut_sq):
    """Require every active shifted vector to belong to the outer disk."""
    max_g2 = int(g.square().sum(-1).max().item())
    radius = math.isqrt(max_g2) + 2
    present = {tuple(v) for v in g.detach().cpu().tolist()}
    excluded = min(
        x * x + y * y
        for x in range(-radius, radius + 1)
        for y in range(-radius, radius + 1)
        if (x, y) not in present
    )
    if math.sqrt(rcut_sq) + math.sqrt(0.5) >= math.sqrt(excluded):
        raise ValueError("Kinetic window is not enclosed by the reciprocal basis")

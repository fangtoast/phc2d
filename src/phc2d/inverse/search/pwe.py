"""Propose binary field variants with differentiable finite PWE guidance."""
from __future__ import annotations

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.physics.bloch_edges import BlochEdgeOperator
from phc2d.physics.guided_objective import target_band_objective


def optimize(masks: np.ndarray, *, lower_band: int, target_frequency: float, target_gap: float,
             cutoff: int, k_grid_side: int, steps: int, learning_rate: float,
             binary_penalty: float, tv_penalty: float, device: str,
             projection_mode: str = 'soft') -> tuple[np.ndarray, dict]:
    """Optimize soft fractions or binary forward values with a surrogate gradient.

    Straight-through gradients are approximations, not derivatives through the
    binary threshold. Both modes return the final thresholded raster.
    """
    import torch

    masks = np.asarray(masks)
    if (masks.ndim != 3 or masks.shape[1] != masks.shape[2] or not np.isin(masks, (0, 1)).all()
            or steps < 1 or learning_rate <= 0 or binary_penalty < 0 or tv_penalty < 0
            or projection_mode not in ('soft', 'straight_through')):
        raise ValueError('invalid binary masks or optimization settings')
    points, _ = build_full_bz_grid(k_grid_side)
    operator = BlochEdgeOperator(masks.shape[1:], points, cutoff=cutoff, lower_band=lower_band)
    initial = torch.as_tensor(masks, dtype=torch.float32, device=device)
    logits = torch.nn.Parameter((initial * 2 - 1) * 2.)
    optimizer = torch.optim.Adam([logits], lr=learning_rate)
    with torch.no_grad():
        before = operator.evaluate(initial)[0].cpu().numpy()
    for _ in range(steps):
        optimizer.zero_grad(set_to_none=True)
        fraction = torch.sigmoid(logits)
        projected = fraction
        if projection_mode == 'straight_through':
            hard = (fraction >= .5).to(fraction.dtype)
            projected = fraction + (hard - fraction).detach()
        edges = operator.evaluate(projected)[0]
        objective, _ = target_band_objective(edges, target_center=target_frequency, target_gap=target_gap)
        binary = (fraction * (1 - fraction)).mean(dim=(1, 2))
        tv = (fraction - fraction.roll(1, 1)).abs().mean(dim=(1, 2))
        tv += (fraction - fraction.roll(1, 2)).abs().mean(dim=(1, 2))
        loss = (objective + binary_penalty * binary + tv_penalty * tv).mean()
        if not torch.isfinite(loss):
            raise ValueError('nonfinite PWE loss')
        loss.backward()
        if not torch.isfinite(logits.grad).all():
            raise ValueError('nonfinite PWE gradient')
        optimizer.step()
    with torch.no_grad():
        fraction = torch.sigmoid(logits)
        soft = operator.evaluate(fraction)[0].cpu().numpy()
        hard = (fraction >= .5).to(torch.float32)
        after = operator.evaluate(hard)[0].cpu().numpy()
    return hard.cpu().numpy().astype(np.uint8), {'initial_edges': before.tolist(),
                                                  'soft_edges': soft.tolist(),
                                                  'binary_edges': after.tolist()}

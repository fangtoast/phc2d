"""Sampled adjacent-band extrema and their supervision in full-spectrum training."""

from __future__ import annotations

import math
from typing import Any, Mapping


MATRIX_MSE = "normalized_full_matrix_mse"
TARGET_EDGE_LOSS = "target_pair_edge_huber_v1"


def sampled_pair_edges(values: Any, lower_min: int, lower_max: int) -> tuple[Any, Any]:
    """Reduce physical frequencies [sample,k,band] over k for one-based pairs."""
    if not 1 <= lower_min <= lower_max < values.shape[-1]:
        raise ValueError("adjacent pair range is invalid or exceeds the spectrum")
    return (
        values[..., lower_min - 1 : lower_max].amax(dim=1),
        values[..., lower_min : lower_max + 1].amin(dim=1),
    )


def make_full_cell_loss(raw: Any, *, mean: Any, std: Any, torch: Any) -> Any:
    """Build the single-domain objective using the train subset's normalizers."""
    if raw is None or raw == MATRIX_MSE:
        return torch.nn.MSELoss()
    if not isinstance(raw, Mapping) or raw.get("name") != TARGET_EDGE_LOSS:
        raise ValueError(f"unsupported single-domain training.loss: {raw!r}")
    if set(raw) != {"name", "lower_band", "edge_weight"}:
        raise ValueError(f"{TARGET_EDGE_LOSS} requires lower_band and edge_weight")
    band = raw["lower_band"]
    if type(band) is not int or not 1 <= band < mean.shape[-1]:
        raise ValueError("lower_band must identify a one-based adjacent band pair")
    weight = raw["edge_weight"]
    if type(weight) not in (int, float) or not math.isfinite(weight) or weight <= 0:
        raise ValueError("edge_weight must be finite and positive")
    pair = slice(band - 1, band + 1)
    pair_mean, pair_std = mean[..., pair], std[..., pair]
    scale = pair_std.mean().clamp_min(1.0e-8)
    functional = torch.nn.functional

    def edges(normalized: Any) -> Any:
        physical = normalized[..., pair] * pair_std + pair_mean
        lower, upper = sampled_pair_edges(physical, 1, 1)
        return torch.cat((lower, upper), dim=-1)

    def loss(prediction: Any, target: Any) -> Any:
        residual = (edges(prediction) - edges(target)) / scale
        edge_term = functional.smooth_l1_loss(residual, torch.zeros_like(residual))
        return functional.mse_loss(prediction, target) + weight * edge_term

    return loss

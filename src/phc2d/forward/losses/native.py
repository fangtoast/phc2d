"""Loss selection and weighting for registered forward models.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import (
    Any,
    Mapping,
)

from phc2d.forward.config import ForwardRunConfig


def band_aware_loss(prediction: Any, target: Any, *, torch: Any, floor: float, weights: Mapping[str, Any]) -> Any:
    """Shape-derived band-aware loss for Wh-style outputs."""

    mse_weight = float(weights.get("mse_weight", 1.0))
    relative_weight = float(weights.get("relative_weight", 0.5))
    ordering_weight = float(weights.get("ordering_weight", 0.05))
    smoothness_weight = float(weights.get("smoothness_weight", 0.02))
    loss = mse_weight * torch.mean(torch.square(prediction - target))
    if int(prediction.shape[-1]) > 1:
        pred_main = prediction[..., 1:]
        target_main = target[..., 1:]
        denom = torch.clamp(torch.abs(target_main), min=float(floor))
        loss = loss + relative_weight * torch.mean(torch.abs(pred_main - target_main) / denom)
        ordering = torch.relu(prediction[..., :-1] - prediction[..., 1:])
        loss = loss + ordering_weight * torch.mean(ordering)
    if prediction.ndim >= 3 and int(prediction.shape[-2]) > 1:
        smooth = prediction[..., 1:, :] - prediction[..., :-1, :]
        loss = loss + smoothness_weight * torch.mean(torch.square(smooth))
    return loss


def make_forward_loss(config: ForwardRunConfig, *, torch: Any) -> Any:
    """Return the configured train loss callable."""

    if config.loss_name in {"mse", "mse_loss"}:
        return torch.nn.MSELoss()
    if config.loss_name == "band_aware":
        return lambda prediction, target: band_aware_loss(
            prediction,
            target,
            torch=torch,
            floor=config.relative_error_floor,
            weights=config.loss_params,
        )
    raise ValueError(f"Unsupported forward loss: {config.loss_name!r}")

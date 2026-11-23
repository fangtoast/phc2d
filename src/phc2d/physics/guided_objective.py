"""Differentiable, low-cost spectral objectives for generative guidance."""

from __future__ import annotations

from typing import Any


def _torch() -> Any:
    try:
        import torch
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError("guided spectral objectives require optional torch") from exc
    return torch


def target_band_objective(
    edges: Any,
    *,
    target_center: float,
    target_gap: float = 0.0,
    center_scale: float = 0.01,
    gap_scale: float = 0.01,
) -> tuple[Any, dict[str, Any]]:
    """Return a smooth target-center and minimum-gap loss for edge pairs."""

    torch = _torch()
    if edges.ndim != 2 or edges.shape[1] != 2:
        raise ValueError("edges must have shape (batch, 2)")
    if float(center_scale) <= 0.0 or float(gap_scale) <= 0.0:
        raise ValueError("objective scales must be positive")
    low, high = edges.unbind(-1)
    center = 0.5 * (low + high)
    gap = high - low
    center_error = (center - float(target_center)) / float(center_scale)
    gap_error = torch.relu(float(target_gap) - gap) / float(gap_scale)
    loss = center_error.square() + gap_error.square()
    return loss, {
        "center": center.detach(),
        "gap": gap.detach(),
        "center_error": center_error.detach(),
        "gap_error": gap_error.detach(),
    }


def apply_pwe_guidance(
    operator: Any,
    fraction: Any,
    *,
    target_center: float,
    target_gap: float = 0.0,
    step_size: float = 0.01,
    center_scale: float = 0.01,
    gap_scale: float = 0.01,
    gradient_clip: float = 1.0,
) -> tuple[Any, dict[str, Any]]:
    """Take one normalized descent step through a differentiable Bloch operator."""

    torch = _torch()
    if fraction.ndim != 3 or not fraction.is_floating_point():
        raise ValueError("fraction must be a floating tensor with shape (batch, height, width)")
    if float(step_size) < 0.0 or float(gradient_clip) <= 0.0:
        raise ValueError("step_size must be non-negative and gradient_clip must be positive")
    variable = fraction.detach().clone().requires_grad_(True)
    edges = operator.evaluate(variable)[0]
    loss, metrics = target_band_objective(
        edges,
        target_center=target_center,
        target_gap=target_gap,
        center_scale=center_scale,
        gap_scale=gap_scale,
    )
    gradient = torch.autograd.grad(loss.sum(), variable)[0]
    norm = gradient.flatten(1).norm(dim=1, keepdim=True).clamp_min(1.0e-12)
    scale = torch.clamp(norm, max=float(gradient_clip)).reshape((-1,) + (1,) * (gradient.ndim - 1))
    normalized = gradient / norm.reshape((-1,) + (1,) * (gradient.ndim - 1)) * scale
    updated = torch.clamp(variable - float(step_size) * normalized, 0.0, 1.0).detach()
    metrics.update({
        "loss": loss.detach(),
        "gradient_norm": norm.detach().reshape(-1),
        "updated_fraction": updated,
    })
    return updated, metrics


def make_x0_pwe_guidance(
    operator: Any,
    *,
    target_center: float,
    target_gap: float = 0.0,
    step_size: float = 0.01,
    center_scale: float = 0.01,
    gap_scale: float = 0.01,
    gradient_clip: float = 1.0,
) -> Any:
    """Create a sampler callback that guides a continuous x0 estimate."""

    def callback(x0: Any, timestep: Any) -> Any:
        del timestep
        channel_axis = x0.ndim == 4 and x0.shape[1] == 1
        fraction = (x0[:, 0] + 1.0) * 0.5 if channel_axis else (x0 + 1.0) * 0.5
        updated, _ = apply_pwe_guidance(
            operator,
            fraction,
            target_center=target_center,
            target_gap=target_gap,
            step_size=step_size,
            center_scale=center_scale,
            gap_scale=gap_scale,
            gradient_clip=gradient_clip,
        )
        guided = updated * 2.0 - 1.0
        return guided[:, None] if channel_axis else guided

    return callback


__all__ = ["apply_pwe_guidance", "make_x0_pwe_guidance", "target_band_objective"]

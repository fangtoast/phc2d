"""Phase-invariant supervised losses, differentiable residuals and gradient checks.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import (
    Any,
    Mapping,
)

from phc2d.physics import derive_epsilon_on_field_grid_torch


def torch_active_complex(torch: Any, channels: Any) -> Any:
    moved = channels.permute(0, 2, 3, 1)
    return torch.complex(moved[..., :3], moved[..., 3:])


def phase_invariant_field_loss(
    torch: Any,
    prediction: Any,
    target: Any,
    *,
    epsilon: Any,
    e_weight: float = 0.5,
    h_weight: float = 0.5,
) -> tuple[Any, Any, Any, Any]:
    """Return a shared-phase field loss using the electric-energy metric."""

    pred = torch_active_complex(torch, prediction)
    truth = torch_active_complex(torch, target)
    eps = derive_epsilon_on_field_grid_torch(
        epsilon.to(dtype=pred.real.dtype, device=pred.device),
        (int(pred.shape[1]), int(pred.shape[2])),
    )
    inner = (pred[..., :2].conj() * eps[..., None] * truth[..., :2]).flatten(1).sum(1)
    phase = inner / inner.abs().clamp_min(1.0e-12)
    aligned = pred * phase[:, None, None, None]
    e_loss = (
        (eps[..., None] * (aligned[..., :2] - truth[..., :2]).abs().square()).flatten(1).sum(1)
        / (eps[..., None] * truth[..., :2].abs().square()).flatten(1).sum(1).clamp_min(1.0e-12)
    ).mean()
    h_loss = ((aligned[..., 2:] - truth[..., 2:]).abs().square().flatten(1).sum(1) / truth[..., 2:].abs().square().flatten(1).sum(1).clamp_min(1.0e-12)).mean()
    if e_weight < 0.0 or h_weight < 0.0 or e_weight + h_weight <= 0.0:
        raise ValueError("Field loss weights must be non-negative with a positive sum.")
    normalizer = float(e_weight + h_weight)
    return (float(e_weight) * e_loss + float(h_weight) * h_loss) / normalizer, e_loss, h_loss, aligned


def data_loss(
    torch: Any,
    prediction: Any,
    frequency_z: Any,
    target: Any,
    target_frequency_z: Any,
    *,
    epsilon: Any,
    loss_weights: Mapping[str, float] | None = None,
):
    weights = dict(loss_weights or {})
    field_weight = float(weights.get("field", 1.0))
    frequency_weight = float(weights.get("frequency", 0.1))
    if field_weight < 0.0 or frequency_weight < 0.0:
        raise ValueError("Field and frequency loss weights must be non-negative.")
    field_loss, e_loss, h_loss, _ = phase_invariant_field_loss(
        torch,
        prediction,
        target,
        epsilon=epsilon,
        e_weight=float(weights.get("e", 0.5)),
        h_weight=float(weights.get("h", 0.5)),
    )
    frequency_loss = (frequency_z - target_frequency_z).square().mean()
    return field_weight * field_loss + frequency_weight * frequency_loss, e_loss, h_loss, frequency_loss


def parameter_groups_for_gradient_audit(model: Any) -> dict[str, list[Any]]:
    """Return explicitly named frequency-head and field-decoder parameters."""

    named = list(model.named_parameters())
    frequency = [parameter for name, parameter in named if "frequency_head" in name]
    field = [parameter for name, parameter in named if "field_head" in name or "decoder" in name]
    if not frequency or not field:
        raise ValueError("B4 gradient audit requires identifiable frequency_head and field_head/decoder parameters.")
    return {"frequency_head": frequency, "field_decoder": field}


def gradient_norm(torch: Any, gradients: list[Any | None]) -> float:
    squared = [gradient.detach().square().sum() for gradient in gradients if gradient is not None]
    return float(torch.sqrt(torch.stack(squared).sum()).detach().cpu()) if squared else 0.0


def pde_gradient_audit(torch: Any, pde_loss: Any, groups: Mapping[str, list[Any]]) -> dict[str, float]:
    """Measure PDE-only gradients without mutating parameter ``.grad`` buffers."""

    values: dict[str, float] = {}
    for name, parameters in groups.items():
        gradients = torch.autograd.grad(pde_loss, parameters, retain_graph=True, allow_unused=True)
        values[f"pde_{name}_grad_norm"] = gradient_norm(torch, list(gradients))
    return values


def physics_frequency_from_prediction(predicted_frequency_z: Any, *, mode: str) -> Any:
    """Keep residual values predictive while optionally isolating its frequency gradient."""

    if mode == "full":
        return predicted_frequency_z
    if mode == "detach":
        return predicted_frequency_z.detach()
    raise ValueError("physics frequency gradient mode must be 'full' or 'detach'.")


def physics_frequency_for_residual(
    predicted_frequency_z: Any,
    target_frequency_z: Any,
    *,
    source: str,
    gradient_mode: str,
) -> Any:
    """Select the normalized frequency used by the PINO residual."""

    if source == "predicted":
        return physics_frequency_from_prediction(predicted_frequency_z, mode=gradient_mode)
    if source == "target":
        return target_frequency_z.detach()
    raise ValueError("physics frequency source must be 'predicted' or 'target'.")


def periodic_grid_torch(torch: Any, epsilon: Any, *, resolution: int, epsilon_range: tuple[float, float]) -> Any:
    """Build the schema-equivalent periodic input at one requested PDE grid."""

    if epsilon.ndim != 3:
        raise ValueError("Multi-resolution PINO epsilon must have shape (batch, nx, ny).")
    nx, ny = int(epsilon.shape[1]), int(epsilon.shape[2])
    if int(resolution) % nx or int(resolution) % ny:
        raise ValueError("Configured PDE resolution must be an integral multiple of the material grid.")
    low, high = epsilon_range
    lifted = ((epsilon - low) / max(high - low, 1.0e-12)).repeat_interleave(int(resolution) // nx, dim=1).repeat_interleave(int(resolution) // ny, dim=2)
    coordinate = torch.arange(int(resolution), device=epsilon.device, dtype=epsilon.dtype) / float(resolution)
    x, y = torch.meshgrid(coordinate, coordinate, indexing="ij")
    periodic = torch.stack((torch.sin(2 * torch.pi * x), torch.cos(2 * torch.pi * x), torch.sin(2 * torch.pi * y), torch.cos(2 * torch.pi * y)), dim=0)
    return torch.cat((lifted[:, None], periodic[None].expand(int(epsilon.shape[0]), -1, -1, -1)), dim=1)


def rayleigh_consistency_loss(torch: Any, *, physical_frequency: Any, residual: Mapping[str, Any]) -> Any:
    """Tie a frequency-head prediction to the eigenfrequency implied by its E field."""

    rayleigh = residual["rayleigh_frequency"]
    valid = residual["rayleigh_valid"] & torch.isfinite(rayleigh) & torch.isfinite(physical_frequency)
    if not bool(valid.any()):
        raise ValueError("Rayleigh consistency received no positive finite eigenfrequency estimates.")
    return (torch.log(physical_frequency[valid].clamp_min(1.0e-12)) - torch.log(rayleigh[valid].clamp_min(1.0e-12))).square().mean()

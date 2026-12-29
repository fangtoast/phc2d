"""No-diffusion fabrication-constrained three-scenario robust topology optimization (AB-1).

Implements periodic conic length-scale filtering, local Eikonal-calibrated boundary
offsetting (``erode / nominal / dilate``), Straight-Through Estimator (STE) binary
interface projection (eliminating grayscale harmonic metamaterial bias), optional
``p4m`` eight-fold point-group symmetry projection, and an exact physics-operator
evaluation ledger for 1:1 equal-budget comparisons with generative guidance.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any

import numpy as np

from phc2d.physics.anisotropic_bloch_pwe import (
    AnisotropicBlochOperator,
    evaluate_robust_multivalley_envelope_torch,
)


@dataclass
class OperatorCallLedger:
    """Exact counter of Bloch-PWE eigensolver evaluations across batches and steps."""

    operator_solves: int = 0
    guided_steps: int = 0

    def record(self, batch_size: int, scenarios_evaluated: int = 2) -> None:
        self.operator_solves += int(batch_size) * int(scenarios_evaluated)
        self.guided_steps += 1


@dataclass(frozen=True)
class ConstrainedRobustToConfig:
    """Configuration for multi-start fabrication-constrained robust topology optimization."""

    lower_band: int
    steps: int = 40
    learning_rate: float = 0.08
    filter_radius_over_a: float = 0.075
    etch_offset_over_a: float = 0.012
    beta_start: float = 16.0
    beta_end: float = 48.0
    envelope_temperature: float = 0.004
    target_frequency: float | None = None
    lambda_target: float = 4.0
    upper_frequency_ceiling: float | None = None
    lambda_ceiling: float = 8.0
    lambda_tv: float = 0.02
    fill_bounds: tuple[float, float] = (0.22, 0.82)
    lambda_fill: float = 8.0
    grad_clip_norm: float = 1.0
    enforce_p4m: bool = False
    eikonal_damping: float = 1.0e-4

    def __post_init__(self) -> None:
        if int(self.lower_band) < 1 or int(self.steps) < 1:
            raise ValueError("lower_band and steps must be >= 1")
        if self.filter_radius_over_a <= 0.0 or self.etch_offset_over_a < 0.0:
            raise ValueError("filter_radius_over_a must be > 0 and etch_offset_over_a >= 0")
        if self.beta_start <= 0.0 or self.beta_end < self.beta_start:
            raise ValueError("0 < beta_start <= beta_end required")
        if not (0.0 < self.fill_bounds[0] < self.fill_bounds[1] < 1.0):
            raise ValueError("fill_bounds must satisfy 0 < min_fill < max_fill < 1")
        if self.upper_frequency_ceiling is not None and float(self.upper_frequency_ceiling) <= 0.0:
            raise ValueError("upper_frequency_ceiling must be > 0 when set")


@dataclass(frozen=True)
class ConstrainedRobustToResult:
    """Batched optimization output masks, SDFs, trajectory history, and budget ledger."""

    nominal_masks: np.ndarray
    latent_fields: np.ndarray
    best_smooth_common_rel_gap: np.ndarray
    operator_solves: int
    guided_steps: int
    history: list[dict[str, float]] = field(default_factory=list)


def project_p4m_torch(field: Any) -> Any:
    """Project a ``(B, H, W)`` or ``(B, C, H, W)`` field onto exact square ``D4`` (``p4m``) symmetry."""
    import torch

    acc = torch.zeros_like(field)
    for flip in (False, True):
        base = torch.flip(field, dims=(-1,)) if flip else field
        for k in range(4):
            acc = acc + torch.rot90(base, k=k, dims=(-2, -1))
    return acc * 0.125


def make_periodic_conic_filter_fft(
    shape: tuple[int, int],
    radius_over_a: float,
    *,
    device: Any,
    dtype: Any,
) -> Any:
    """Build normalized periodic conic smoothing kernel in Fourier space."""
    import torch

    h, w = int(shape[0]), int(shape[1])
    if h != w or h < 4:
        raise ValueError("expected square grid with side >= 4")
    r_max = max(float(radius_over_a), 1.0 / float(h))
    iy = torch.arange(h, device=device, dtype=dtype)
    ix = torch.arange(w, device=device, dtype=dtype)
    dy = torch.minimum(iy, h - iy) / float(h)
    dx = torch.minimum(ix, w - ix) / float(w)
    yy, xx = torch.meshgrid(dy, dx, indexing="ij")
    dist = torch.hypot(xx, yy)
    kernel = torch.clamp(1.0 - dist / r_max, min=0.0)
    kernel = kernel / kernel.sum().clamp_min(1e-12)
    return torch.fft.rfft2(kernel)


def local_eikonal_ste_scenarios_torch(
    filtered_field: Any,
    *,
    etch_offset_over_a: float,
    beta: float,
    eikonal_damping: float = 1.0e-4,
) -> tuple[Any, Any, Any, Any]:
    """Convert smooth zero-centered level set into Eikonal-calibrated STE three-scenario masks.

    Normalizing ``filtered_field`` by its physical finite-difference gradient magnitude
    ``||grad_a(field)||_2`` enforces first-order signed-distance calibration near the zero
    contour so ``phi +- delta_r_over_a`` shifts the interface by ``+-delta_r_over_a`` while
    Straight-Through Estimation feeds crisp ``{0, 1}`` masks to the Bloch operator.
    """
    import torch

    side = int(filtered_field.shape[-1])
    h_step = 1.0 / float(side)
    gx = (torch.roll(filtered_field, -1, dims=-1) - torch.roll(filtered_field, 1, dims=-1)) / (2.0 * h_step)
    gy = (torch.roll(filtered_field, -1, dims=-2) - torch.roll(filtered_field, 1, dims=-2)) / (2.0 * h_step)
    grad_norm = torch.sqrt(gx * gx + gy * gy + float(eikonal_damping))
    # Clamp denominator away from flat plateaus so interior regions retain crisp sign without exploding.
    denom = torch.clamp(grad_norm, min=0.5)
    phi = filtered_field / denom

    delta = float(etch_offset_over_a)

    def _ste(level: Any) -> Any:
        soft = torch.sigmoid(float(beta) * level)
        hard = (level >= 0.0).to(dtype=soft.dtype)
        return soft + (hard - soft).detach()

    u_nom = _ste(phi)
    if delta <= 0.0:
        return phi, u_nom, u_nom, u_nom
    u_erode = _ste(phi - delta)
    u_dilate = _ste(phi + delta)
    return phi, u_erode, u_nom, u_dilate


def periodic_tv_per_sample_torch(u: Any) -> Any:
    """Mean periodic isotropic total variation per sample on ``(B, H, W)``."""
    import torch

    dx = torch.roll(u, -1, dims=-1) - u
    dy = torch.roll(u, -1, dims=-2) - u
    return torch.sqrt(dx * dx + dy * dy + 1.0e-8).mean(dim=(-2, -1))


def compute_robust_drift_objective_torch(
    operator: AnisotropicBlochOperator,
    u_erode: Any,
    u_nom: Any,
    u_dilate: Any,
    *,
    lower_band: int,
    temperature: float = 0.004,
    target_frequency: float | None = None,
    lambda_target: float = 4.0,
    upper_frequency_ceiling: float | None = None,
    lambda_ceiling: float = 8.0,
    lambda_tv: float = 0.02,
    fill_bounds: tuple[float, float] = (0.22, 0.82),
    lambda_fill: float = 8.0,
    ledger: OperatorCallLedger | None = None,
) -> tuple[Any, dict[str, Any]]:
    """Differentiable loss minimizing ``-R_common`` + optional target/light-cone-ceiling/TV/fill penalties."""
    import torch

    env = evaluate_robust_multivalley_envelope_torch(
        operator,
        u_erode,
        u_dilate,
        lower_band=lower_band,
        temperature=temperature,
        target_frequency=target_frequency,
    )
    if ledger is not None:
        ledger.record(batch_size=int(u_nom.shape[0]), scenarios_evaluated=int(env["scenarios_evaluated"]))

    rel_gap = env["smooth_common_rel_gap"]
    loss_vec = -rel_gap

    if target_frequency is not None and "smooth_target_margin" in env:
        shortfall = torch.relu(-env["smooth_target_margin"])
        center_err = (env["smooth_common_center"] - float(target_frequency)).square()
        loss_vec = loss_vec + float(lambda_target) * (shortfall + 0.5 * center_err)

    if upper_frequency_ceiling is not None:
        ceiling_excess = torch.relu(env["smooth_upper_erode"] - float(upper_frequency_ceiling))
        env["ceiling_excess"] = ceiling_excess
        loss_vec = loss_vec + float(lambda_ceiling) * ceiling_excess.square()

    if float(lambda_tv) > 0.0:
        loss_vec = loss_vec + float(lambda_tv) * periodic_tv_per_sample_torch(u_nom)

    fill = u_nom.mean(dim=(-2, -1))
    low_f, high_f = float(fill_bounds[0]), float(fill_bounds[1])
    fill_pen = torch.relu(low_f - fill).square() + torch.relu(fill - high_f).square()
    loss_vec = loss_vec + float(lambda_fill) * fill_pen

    env["per_sample_loss"] = loss_vec
    env["fill_fraction"] = fill
    return loss_vec.sum(), env


def run_constrained_robust_topology_optimization(
    operator: AnisotropicBlochOperator,
    initial_fields: np.ndarray,
    *,
    config: ConstrainedRobustToConfig,
    device: str = "cpu",
    ledger: OperatorCallLedger | None = None,
) -> ConstrainedRobustToResult:
    """Optimize a batch of initial level-set or centered-mask fields without diffusion."""
    import torch

    init = np.asarray(initial_fields, dtype=np.float32)
    if init.ndim == 2:
        init = init[None, :, :]
    if init.ndim != 3 or tuple(init.shape[-2:]) != operator.shape:
        raise ValueError(f"initial_fields shape {init.shape} incompatible with operator {operator.shape}")

    dev = torch.device(device)
    work_dtype = torch.float32 if dev.type == "cuda" else torch.float64
    active_ledger = ledger if ledger is not None else OperatorCallLedger()

    # Center binary {0, 1} inputs around 0 if needed.
    if float(init.min()) >= 0.0 and float(init.max()) <= 1.0:
        init = (init - 0.5) * 0.25

    z = torch.tensor(init, dtype=work_dtype, device=dev)
    if config.enforce_p4m:
        z = project_p4m_torch(z)
    z = torch.nn.Parameter(z.clone())
    optimizer = torch.optim.Adam([z], lr=float(config.learning_rate))
    kernel_fft = make_periodic_conic_filter_fft(
        operator.shape, config.filter_radius_over_a, device=dev, dtype=work_dtype
    )

    batch_n = int(init.shape[0])
    best_selection_scores = np.full((batch_n,), -np.inf, dtype=np.float64)
    best_scores = np.full((batch_n,), -np.inf, dtype=np.float64)
    best_masks = (init >= 0.0).astype(np.uint8)
    best_latents = init.copy()
    history: list[dict[str, float]] = []

    total_steps = int(config.steps)
    for step in range(total_steps):
        progress = step / max(total_steps - 1, 1)
        beta = float(config.beta_start) + progress * float(config.beta_end - config.beta_start)

        optimizer.zero_grad()
        raw_z = project_p4m_torch(z) if config.enforce_p4m else z
        filtered = torch.fft.irfft2(
            torch.fft.rfft2(raw_z) * kernel_fft[None, :, :], s=operator.shape
        )
        phi, u_erode, u_nom, u_dilate = local_eikonal_ste_scenarios_torch(
            filtered,
            etch_offset_over_a=config.etch_offset_over_a,
            beta=beta,
            eikonal_damping=config.eikonal_damping,
        )
        total_loss, diag = compute_robust_drift_objective_torch(
            operator,
            u_erode,
            u_nom,
            u_dilate,
            lower_band=config.lower_band,
            temperature=config.envelope_temperature,
            target_frequency=config.target_frequency,
            lambda_target=config.lambda_target,
            upper_frequency_ceiling=config.upper_frequency_ceiling,
            lambda_ceiling=config.lambda_ceiling,
            lambda_tv=config.lambda_tv,
            fill_bounds=config.fill_bounds,
            lambda_fill=config.lambda_fill,
            ledger=active_ledger,
        )
        total_loss.backward()

        # Normalize per-sample gradient RMS to prevent step explosion across valleys.
        if z.grad is not None:
            grad = project_p4m_torch(z.grad) if config.enforce_p4m else z.grad
            rms = grad.square().mean(dim=(-2, -1), keepdim=True).sqrt().clamp_min(1e-8)
            z.grad.copy_(grad / rms * min(1.0, float(config.grad_clip_norm)))
        optimizer.step()

        scores_np = diag["smooth_common_rel_gap"].detach().cpu().numpy().astype(np.float64)
        sel_scores = scores_np.copy()
        if "ceiling_excess" in diag:
            excess_np = diag["ceiling_excess"].detach().cpu().numpy().astype(np.float64)
            sel_scores = sel_scores - float(config.lambda_ceiling) * excess_np
        phi_np = phi.detach().cpu().numpy().astype(np.float32)
        masks_np = (phi_np >= 0.0).astype(np.uint8)
        improved = sel_scores > best_selection_scores
        best_selection_scores = np.where(improved, sel_scores, best_selection_scores)
        best_scores = np.where(improved, scores_np, best_scores)
        best_masks[improved] = masks_np[improved]
        best_latents[improved] = phi_np[improved]

        history.append(
            {
                "step": float(step),
                "beta": float(beta),
                "mean_smooth_common_rel_gap": float(scores_np.mean()),
                "max_smooth_common_rel_gap": float(scores_np.max()),
                "operator_solves": float(active_ledger.operator_solves),
            }
        )

    return ConstrainedRobustToResult(
        nominal_masks=best_masks,
        latent_fields=best_latents,
        best_smooth_common_rel_gap=best_scores,
        operator_solves=active_ledger.operator_solves,
        guided_steps=active_ledger.guided_steps,
        history=history,
    )


__all__ = [
    "ConstrainedRobustToConfig",
    "ConstrainedRobustToResult",
    "OperatorCallLedger",
    "compute_robust_drift_objective_torch",
    "local_eikonal_ste_scenarios_torch",
    "make_periodic_conic_filter_fft",
    "periodic_tv_per_sample_torch",
    "project_p4m_torch",
    "run_constrained_robust_topology_optimization",
]

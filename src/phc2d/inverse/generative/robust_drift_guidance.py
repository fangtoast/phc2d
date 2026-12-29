"""FabPhys-Diff trajectory guidance combining multi-valley competition and etch-drift suppression.

Plugs directly into :func:`~phc2d.inverse.generative.flow_matching.euler_sample` via
``clean_guidance_callback(clean_estimate, step_idx)``.

Three-stage schedule over remaining ODE integer steps ``rem_step in [steps-1 .. 0]``:
1. Early topological basin shaping (``rem_step > physics_start_step``): optional zero-eigensolver
   closed-form multi-wave Fourier phase law (:mod:`phc2d.inverse.generative.law_guidance`).
2. Mid-to-late robust physics guidance (``snap_steps <= rem_step <= physics_start_step``):
   Eikonal-calibrated dual-endpoint (``erode`` + ``dilate``) subpixel anisotropic Bloch-PWE
   maximizing smooth common relative band gap ``R_common`` (with identical operator call
   accounting to ``constrained_robust_to``).
3. Final manifold snap (``rem_step < snap_steps``): unguided Flow U-Net boundary relaxation,
   with optional ``p4m`` symmetry projection throughout for the ``AB-5`` symmetry control arm.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from phc2d.inverse.generative.law_guidance import compute_physlaw_loss_torch
from phc2d.inverse.generative.spectral_laws import AnalyticLawSpec
from phc2d.inverse.search.constrained_robust_to import (
    OperatorCallLedger,
    compute_robust_drift_objective_torch,
    local_eikonal_ste_scenarios_torch,
    make_periodic_conic_filter_fft,
    project_p4m_torch,
)
from phc2d.physics.anisotropic_bloch_pwe import AnisotropicBlochOperator


@dataclass(frozen=True)
class FabPhysGuidanceConfig:
    """Schedule and weights for FabPhys-Diff clean-estimate Flow Matching guidance."""

    lower_band: int
    total_steps: int = 50
    physics_start_step: int = 20
    snap_steps: int = 3
    physics_interval: int = 1
    step_size_early: float = 0.08
    step_size_physics: float = 0.12
    filter_radius_over_a: float = 0.055
    etch_offset_over_a: float = 0.012
    beta_start: float = 18.0
    beta_end: float = 48.0
    envelope_temperature: float = 0.004
    target_frequency: float | None = None
    target_width: float = 0.12
    lambda_target: float = 4.0
    upper_frequency_ceiling: float | None = None
    lambda_ceiling: float = 8.0
    lambda_tv: float = 0.025
    fill_bounds: tuple[float, float] = (0.22, 0.82)
    lambda_fill: float = 6.0
    enforce_p4m: bool = False

    def __post_init__(self) -> None:
        if int(self.lower_band) < 1 or int(self.total_steps) < 2:
            raise ValueError("lower_band >= 1 and total_steps >= 2 required")
        if int(self.snap_steps) < 0 or int(self.physics_start_step) < int(self.snap_steps):
            raise ValueError("0 <= snap_steps <= physics_start_step required")
        if int(self.physics_interval) < 1:
            raise ValueError("physics_interval must be >= 1")
        if self.step_size_early < 0.0 or self.step_size_physics <= 0.0:
            raise ValueError("step_size_early >= 0 and step_size_physics > 0 required")


def encode_fabrication_condition_numpy(
    *,
    batch_size: int,
    min_bridge_over_a: float,
    min_hole_over_a: float,
    target_fill_center: float = 0.50,
    condition_dim: int = 4,
) -> np.ndarray:
    """Encode continuous dimensionless process-scale condition ``(batch_size, condition_dim)``."""
    if int(batch_size) < 1 or int(condition_dim) < 3:
        raise ValueError("batch_size >= 1 and condition_dim >= 3 required")
    base = np.zeros((int(batch_size), int(condition_dim)), dtype=np.float32)
    base[:, 0] = float(min_bridge_over_a)
    base[:, 1] = float(min_hole_over_a)
    base[:, 2] = float(target_fill_center)
    return base


def make_fabphys_clean_guidance_callback(
    operator: AnisotropicBlochOperator,
    config: FabPhysGuidanceConfig,
    *,
    early_law: AnalyticLawSpec | None = None,
    early_law_mode: str = "G3",
    ledger: OperatorCallLedger | None = None,
) -> Any:
    """Build a ``clean_guidance_callback(clean_estimate, step_idx)`` for ``euler_sample``."""
    import torch

    active_ledger = ledger if ledger is not None else OperatorCallLedger()
    kernel_cache: dict[tuple[str, Any], Any] = {}

    def _get_kernel(device: Any, dtype: Any) -> Any:
        key = (str(device), dtype)
        if key not in kernel_cache:
            kernel_cache[key] = make_periodic_conic_filter_fft(
                operator.shape, config.filter_radius_over_a, device=device, dtype=dtype
            )
        return kernel_cache[key]

    def callback(clean_estimate: Any, step_idx: Any) -> Any:
        rem = int(torch.as_tensor(step_idx).reshape(-1)[0].item())
        base = project_p4m_torch(clean_estimate) if config.enforce_p4m else clean_estimate

        # Stage 3: terminal manifold relaxation (zero physics gradient).
        if rem < int(config.snap_steps):
            return base

        # Stage 1: early fast Fourier/phase law shaping (zero matrix eigensolver calls).
        if rem > int(config.physics_start_step):
            if early_law is None or config.step_size_early <= 0.0:
                return base
            with torch.enable_grad():
                x = base.detach().requires_grad_(True)
                frac = torch.clamp(0.5 * (x[:, 0] + 1.0), 0.0, 1.0)
                t_center = float(config.target_frequency) if config.target_frequency is not None else 0.55
                loss_vec, _ = compute_physlaw_loss_torch(
                    frac,
                    law=early_law,
                    mode=early_law_mode,
                    target_center=t_center,
                    target_width=float(config.target_width),
                    lambda_width=1.0,
                    lambda_center=1.0 if config.target_frequency is not None else 0.0,
                    lambda_reg=0.1,
                    lambda_tv=float(config.lambda_tv),
                )
                grad = torch.autograd.grad(loss_vec.sum(), x)[0]
            if config.enforce_p4m:
                grad = project_p4m_torch(grad)
            rms = grad.square().mean(dim=(-3, -2, -1), keepdim=True).sqrt().clamp_min(1e-8)
            updated = base - float(config.step_size_early) * (grad / rms)
            return torch.clamp(updated, -1.0, 1.0)

        # Stage 2: mid-to-late dual-endpoint competition & etch-drift physics guidance.
        elapsed_phys = int(config.physics_start_step) - rem
        if elapsed_phys % int(config.physics_interval) != 0:
            return base

        span = max(int(config.physics_start_step) - int(config.snap_steps), 1)
        prog = max(0.0, min(1.0, elapsed_phys / float(span)))
        beta = float(config.beta_start) + prog * float(config.beta_end - config.beta_start)

        with torch.enable_grad():
            x = base.detach().requires_grad_(True)
            work_dtype = torch.float32 if x.is_cuda else torch.float64
            x_2d = x[:, 0].to(dtype=work_dtype)
            if tuple(x_2d.shape[-2:]) != operator.shape:
                x_2d = torch.nn.functional.interpolate(
                    x_2d[:, None], size=operator.shape, mode="bilinear", align_corners=False
                )[:, 0]
            kernel_fft = _get_kernel(x_2d.device, work_dtype)
            filtered = torch.fft.irfft2(
                torch.fft.rfft2(x_2d) * kernel_fft[None, :, :], s=operator.shape
            )
            _, u_erode, u_nom, u_dilate = local_eikonal_ste_scenarios_torch(
                filtered,
                etch_offset_over_a=config.etch_offset_over_a,
                beta=beta,
            )
            total_loss, _ = compute_robust_drift_objective_torch(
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
            grad = torch.autograd.grad(total_loss, x)[0]

        if config.enforce_p4m:
            grad = project_p4m_torch(grad)
        rms = grad.square().mean(dim=(-3, -2, -1), keepdim=True).sqrt().clamp_min(1e-8)
        updated = base - float(config.step_size_physics) * (grad / rms)
        return torch.clamp(updated, -1.0, 1.0)

    return callback


__all__ = [
    "FabPhysGuidanceConfig",
    "encode_fabrication_condition_numpy",
    "make_fabphys_clean_guidance_callback",
]

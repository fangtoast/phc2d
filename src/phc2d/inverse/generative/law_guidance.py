"""PhysLaw-Diff analytic spectral-law guidance callback for DDPM sampling.

Implements:
- Temperature-annealed soft binarization or Straight-Through Estimator (STE)
  prior to differentiable FFT/bispectrum evaluation.
- Bounded hinge target width + center-frequency error + trust-region penalty
  (avoiding unbounded reward hacking on polynomial laws).
- Mid-trajectory guidance window with unguided final denoising steps so the
  periodic U-Net cleanly snaps binary boundaries onto the data manifold.
- Unified ablation modes G0..G6 compatible with both Gap-Only and
  Frequency-Conditioned U-Net checkpoints.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import math
from typing import Any, Sequence

from phc2d.inverse.generative.spectral_laws import (
    AnalyticLawSpec,
    periodic_tv_loss_torch,
    soft_binarize_torch,
)

SUPPORTED_MODES = ("G0", "G1", "G2", "G3", "G4", "G6")
SUPPORTED_LOSS_FORMS = ("center_width", "smooth_margin")
PHASE_PREFIXES = ("breal_", "bphase_", "qreal_", "qphase_")


def _active_features_for_mode(law: AnalyticLawSpec, mode: str) -> tuple[str, ...]:
    """Select differentiable feature subset matching each ablation arm."""
    names = law.feature_names
    if mode == "G1":
        return tuple(n for n in names if n in {"air", "air_sq"})
    if mode == "G2":
        return tuple(
            n for n in names
            if not n.startswith(PHASE_PREFIXES)
        )
    # G3, G4, G6 use full differentiable M2 / M2-ext subset.
    return names


def anneal_temperature(
    timestep: int,
    *,
    first_timestep: int,
    last_timestep: int,
    beta_start: float,
    beta_end: float,
) -> float:
    """Linearly anneal binarization sharpness from ``beta_start`` to ``beta_end``."""
    if first_timestep <= last_timestep:
        return float(beta_end)
    progress = (float(first_timestep) - float(timestep)) / float(first_timestep - last_timestep)
    progress = max(0.0, min(1.0, progress))
    return float(beta_start) + progress * (float(beta_end) - float(beta_start))


def compute_physlaw_loss_torch(
    fraction: Any,
    *,
    law: AnalyticLawSpec,
    mode: str,
    target_center: float,
    target_width: float,
    lambda_width: float,
    lambda_center: float,
    lambda_reg: float,
    lambda_tv: float = 0.0,
    unbounded_width: bool = False,
    keep_trust_reg_when_unbounded: bool = False,
    loss_form: str = "center_width",
    margin_beta: float = 40.0,
    phase_permutation: Sequence[int] | None = None,
) -> tuple[Any, dict[str, Any]]:
    """Compute bounded PhysLaw objective on dielectric fraction ``[0, 1]``.

    When ``unbounded_width=True`` (ablation only), replaces the bounded hinge
    width term with unbounded ``-lambda_width * width_hat`` and disables the
    trust-region penalty so reward-hacking behavior can be measured explicitly.
    When ``loss_form='smooth_margin'``, replaces ``(center_hat - f*)^2 + [W* - width_hat]_+^2``
    with a soft-minimum edge-coverage hinge targeting whichever band edge limits coverage.
    """
    import torch

    if loss_form not in SUPPORTED_LOSS_FORMS:
        raise ValueError(f"unsupported loss_form {loss_form!r}; expected one of {SUPPORTED_LOSS_FORMS}")
    if not math.isfinite(margin_beta) or margin_beta <= 0.0:
        raise ValueError("margin_beta must be positive and finite")
    active = _active_features_for_mode(law, mode)
    resolved_perm = phase_permutation
    if mode == "G4" and resolved_perm is None:
        phase_count = sum(
            1 for name in law.feature_names if name.startswith(PHASE_PREFIXES)
        )
        if phase_count < 2:
            raise ValueError("G4 shuffled-phase control requires at least two phase features")
        # Default deterministic derangement so G4 is always shuffled even when called directly.
        resolved_perm = tuple((i + 1) % phase_count for i in range(phase_count))
    width_hat, center_hat, trust_dist = law.predict_torch(
        fraction,
        active_features=active,
        phase_permutation=resolved_perm if mode == "G4" else None,
    )
    use_reg = (not unbounded_width) or bool(keep_trust_reg_when_unbounded)
    reg_term = (
        torch.relu(trust_dist - float(law.trust_radius)).square()
        if use_reg
        else torch.zeros_like(width_hat)
    )
    if loss_form == "smooth_margin":
        lower_hat = center_hat - 0.5 * width_hat
        upper_hat = center_hat + 0.5 * width_hat
        edge_margins = torch.stack(
            (float(target_center) - lower_hat, upper_hat - float(target_center)), dim=1
        )
        smooth_margin = -torch.logsumexp(-float(margin_beta) * edge_margins, dim=1) / float(margin_beta)
        width_term = (
            -smooth_margin
            if unbounded_width
            else torch.relu(0.5 * float(target_width) - smooth_margin).square()
        )
        center_term = (center_hat - float(target_center)).square()
        # Scale by (lambda_center + lambda_width) so TV weight stays on comparable scale.
        loss = (
            float(lambda_center + lambda_width) * width_term
            + (float(lambda_reg) if use_reg else 0.0) * reg_term
        )
    else:
        if unbounded_width:
            width_term = -width_hat
        else:
            width_term = torch.relu(float(target_width) - width_hat).square()
        center_term = (center_hat - float(target_center)).square()
        loss = (
            float(lambda_width) * width_term
            + float(lambda_center) * center_term
            + (float(lambda_reg) if use_reg else 0.0) * reg_term
        )
    tv_term = torch.zeros_like(loss)
    if lambda_tv > 0.0:
        tv_term = periodic_tv_loss_torch(fraction)
        loss = loss + float(lambda_tv) * tv_term
    diagnostics = {
        "width_hat": width_hat,
        "center_hat": center_hat,
        "trust_dist": trust_dist,
        "width_loss": width_term,
        "center_loss": center_term,
        "reg_loss": reg_term,
        "tv_loss": tv_term,
    }
    return loss, diagnostics


def make_physlaw_guidance(
    law: AnalyticLawSpec,
    *,
    mode: str = "G3",
    target_center: float,
    target_width: float,
    step_size: float,
    first_timestep: int = 210,
    last_timestep: int = 30,
    interval: int = 1,
    lambda_width: float = 1.0,
    lambda_center: float = 2.0,
    lambda_reg: float = 0.25,
    lambda_tv: float | None = None,
    beta_start: float = 2.0,
    beta_end: float = 12.0,
    binarization_mode: str = "ste",
    grad_norm: str = "linf",
    unbounded_width: bool = False,
    keep_trust_reg_when_unbounded: bool = False,
    loss_form: str = "center_width",
    margin_beta: float = 40.0,
    phase_permutation: Sequence[int] | None = None,
):
    """Build a bounded ``x0`` guidance callback for ``DiffusionSampler.sample``.

    Parameters
    ----------
    mode:
        ``G0`` unguided (no-op), ``G1`` filling only, ``G2`` filling + Fourier
        amplitude, ``G3`` full differentiable M2 law (filling + amplitude +
        damped bispectrum phase), ``G4`` shuffled-phase negative control,
        ``G6`` M2 + periodic TV geometric smoothness constraint.
    """
    if mode not in SUPPORTED_MODES:
        raise ValueError(f"unsupported PhysLaw mode {mode!r}; expected one of {SUPPORTED_MODES}")
    if grad_norm not in {"linf", "l2"}:
        raise ValueError("grad_norm must be 'linf' or 'l2'")
    if binarization_mode not in {"soft", "ste"}:
        raise ValueError("binarization_mode must be 'soft' or 'ste'")
    if loss_form not in SUPPORTED_LOSS_FORMS:
        raise ValueError(f"unsupported loss_form {loss_form!r}; expected one of {SUPPORTED_LOSS_FORMS}")
    resolved_lambda_tv = (0.05 if mode == "G6" else 0.0) if lambda_tv is None else float(lambda_tv)
    for name, value in (
        ("target_center", target_center),
        ("target_width", target_width),
        ("step_size", step_size),
        ("lambda_width", lambda_width),
        ("lambda_center", lambda_center),
        ("lambda_reg", lambda_reg),
        ("lambda_tv", resolved_lambda_tv),
        ("beta_start", beta_start),
        ("beta_end", beta_end),
        ("margin_beta", margin_beta),
    ):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite")
    if resolved_lambda_tv < 0.0:
        raise ValueError("lambda_tv must be nonnegative")
    if step_size < 0 or first_timestep < last_timestep or last_timestep < 0 or margin_beta <= 0:
        raise ValueError("invalid guidance step_size, margin_beta, or timestep window")
    if isinstance(interval, bool) or not isinstance(interval, int) or interval < 1:
        raise ValueError("interval must be a positive integer")
    if min(beta_start, beta_end) <= 0:
        raise ValueError("binarization temperatures must be positive")
    if mode == "G4" and phase_permutation is None:
        phase_count = sum(
            1 for name in law.feature_names if name.startswith(PHASE_PREFIXES)
        )
        if phase_count < 2:
            raise ValueError("G4 shuffled-phase control requires at least two phase features")
        # Deterministic derangement fallback when caller omits explicit permutation.
        phase_permutation = tuple((i + 1) % phase_count for i in range(phase_count))

    def callback(x0: Any, timestep: Any) -> Any:
        import torch

        if mode == "G0" or step_size == 0.0:
            return x0
        t = int(timestep[0].item())
        if not torch.all(timestep == t):
            raise ValueError("PhysLaw guidance requires a common batch timestep")
        if not last_timestep <= t <= first_timestep or (first_timestep - t) % interval != 0:
            return x0
        if x0.ndim != 4 or x0.shape[1] != 1:
            raise ValueError("PhysLaw guidance requires one raster channel (B, 1, H, W)")

        beta = anneal_temperature(
            t,
            first_timestep=first_timestep,
            last_timestep=last_timestep,
            beta_start=beta_start,
            beta_end=beta_end,
        )
        with torch.enable_grad():
            variable = x0.detach().requires_grad_(True)
            fraction = soft_binarize_torch(variable, temperature=beta, mode=binarization_mode)
            loss, _ = compute_physlaw_loss_torch(
                fraction,
                law=law,
                mode=mode,
                target_center=target_center,
                target_width=target_width,
                lambda_width=lambda_width,
                lambda_center=lambda_center,
                lambda_reg=lambda_reg,
                lambda_tv=resolved_lambda_tv,
                unbounded_width=unbounded_width,
                keep_trust_reg_when_unbounded=keep_trust_reg_when_unbounded,
                loss_form=loss_form,
                margin_beta=margin_beta,
                phase_permutation=phase_permutation,
            )
            gradient = torch.autograd.grad(loss.sum(), variable)[0]

        if not torch.isfinite(gradient).all():
            raise ValueError("nonfinite PhysLaw guidance gradient")
        flat = gradient.flatten(1)
        if grad_norm == "linf":
            scale = flat.abs().amax(dim=1).clamp_min(1e-12)
        else:
            scale = torch.linalg.vector_norm(flat, ord=2, dim=1).clamp_min(1e-12)
        direction = -gradient / scale[:, None, None, None]
        return (x0.detach() + float(step_size) * direction).clamp(-1.0, 1.0)

    return callback

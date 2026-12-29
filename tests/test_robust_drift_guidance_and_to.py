"""Tests for degeneracy-safe robust envelope gradients, Johnson sensitivity, constrained TO, and FabPhys-Diff."""
from __future__ import annotations

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from phc2d.data.periodic_geometry import periodic_d4_equivalent
from phc2d.inverse.generative.flow_matching import euler_sample
from phc2d.inverse.generative.robust_drift_guidance import (
    FabPhysGuidanceConfig,
    encode_fabrication_condition_numpy,
    make_fabphys_clean_guidance_callback,
)
from phc2d.inverse.search.constrained_robust_to import (
    ConstrainedRobustToConfig,
    OperatorCallLedger,
    run_constrained_robust_topology_optimization,
)
from phc2d.models.generative.diffusion_unet import build_periodic_conditional_ddpm_grid
from phc2d.physics.anisotropic_bloch_pwe import (
    AnisotropicBlochOperator,
    compute_johnson_interface_sensitivity_torch,
    evaluate_robust_multivalley_envelope_torch,
)


def _symmetric_circle_grid(side: int = 32, radius: float = 0.28) -> np.ndarray:
    yy, xx = (np.indices((side, side), dtype=np.float64) + 0.5) / side - 0.5
    return (np.hypot(xx, yy) >= radius).astype(np.float64)


def test_degeneracy_safe_envelope_gradient_and_translation_invariance() -> None:
    """At exact p4m symmetry degeneracies (Gamma/M), gradients must stay finite and translation-equivariant."""
    op = AnisotropicBlochOperator((32, 32), k_grid_side=5, max_g2=9, num_bands=8)
    circle = _symmetric_circle_grid(32, 0.28)
    erode = torch.tensor(circle[None], dtype=torch.float64, requires_grad=True)
    dilate = torch.tensor(_symmetric_circle_grid(32, 0.24)[None], dtype=torch.float64, requires_grad=True)

    env = evaluate_robust_multivalley_envelope_torch(op, erode, dilate, lower_band=4, temperature=0.004)
    loss = -env["smooth_common_rel_gap"].sum()
    loss.backward()

    assert erode.grad is not None and torch.isfinite(erode.grad).all()
    assert dilate.grad is not None and torch.isfinite(dilate.grad).all()

    # Periodic shift by (5, -7) pixels must leave smooth_common_rel_gap invariant:
    erode_shift = torch.roll(erode.detach(), shifts=(5, -7), dims=(-2, -1))
    dilate_shift = torch.roll(dilate.detach(), shifts=(5, -7), dims=(-2, -1))
    env_shift = evaluate_robust_multivalley_envelope_torch(
        op, erode_shift, dilate_shift, lower_band=4, temperature=0.004
    )
    assert float(torch.abs(env["smooth_common_rel_gap"].detach() - env_shift["smooth_common_rel_gap"].detach()).max()) < 1e-10


def test_johnson_interface_sensitivity_monotone_nonpositive() -> None:
    """Outward high-dielectric boundary shift delta_h > 0 must yield d(omega)/d(h) <= 0 everywhere."""
    op = AnisotropicBlochOperator((32, 32), k_grid_side=5, max_g2=9, num_bands=6)
    u = torch.tensor(_symmetric_circle_grid(32, 0.26)[None], dtype=torch.float64)
    sens = compute_johnson_interface_sensitivity_torch(op, u, band_one_based=4)

    d_omega = sens["d_omega_d_h"]
    assert torch.isfinite(d_omega).all()
    assert float(d_omega.max()) <= 1e-12
    assert float(d_omega.min()) < -1e-3


def test_equal_budget_ledger_and_p4m_symmetry_between_to_and_fabphys_flow() -> None:
    """AB-1 (constrained robust TO) and FabPhys-Diff must tally identical operator solves and honor p4m."""
    op = AnisotropicBlochOperator((32, 32), k_grid_side=5, max_g2=9, num_bands=6)
    rng = np.random.default_rng(42)
    init = rng.normal(0.0, 0.2, size=(2, 32, 32)).astype(np.float32)

    to_cfg = ConstrainedRobustToConfig(
        lower_band=3,
        steps=4,
        learning_rate=0.06,
        filter_radius_over_a=0.08,
        etch_offset_over_a=0.015,
        enforce_p4m=True,
    )
    to_res = run_constrained_robust_topology_optimization(op, init, config=to_cfg, device="cpu")
    assert to_res.operator_solves == 2 * 2 * 4  # batch=2 * 2 scenarios * 4 steps = 16
    for mask in to_res.nominal_masks:
        assert periodic_d4_equivalent(mask, np.rot90(mask, 1))
        assert periodic_d4_equivalent(mask, np.fliplr(mask))

    # Match exact 4 guided steps (rem_step in {4, 3, 2, 1}, snap_steps=1 -> steps 4,3,2,1 = 4 steps)
    model = build_periodic_conditional_ddpm_grid(
        input_shape=(1, 32, 32), condition_dim=4, base_channels=8, depth=2, time_embedding_dim=16
    ).eval()
    cond_np = encode_fabrication_condition_numpy(
        batch_size=2, min_bridge_over_a=0.08, min_hole_over_a=0.09, condition_dim=4
    )
    cond = torch.from_numpy(cond_np)
    flow_ledger = OperatorCallLedger()
    g_cfg = FabPhysGuidanceConfig(
        lower_band=3,
        total_steps=8,
        physics_start_step=4,
        snap_steps=1,
        physics_interval=1,
        enforce_p4m=True,
    )
    cb = make_fabphys_clean_guidance_callback(op, g_cfg, ledger=flow_ledger)
    samples = euler_sample(
        model,
        shape=(2, 1, 32, 32),
        condition=cond,
        steps=8,
        device="cpu",
        seed=123,
        clean_guidance_callback=cb,
    )
    assert flow_ledger.guided_steps == 4
    assert flow_ledger.operator_solves == to_res.operator_solves == 16
    bin_samples = (samples[:, 0].detach().numpy() >= 0.0).astype(np.uint8)
    for mask in bin_samples:
        assert periodic_d4_equivalent(mask, np.rot90(mask, 1))
        assert periodic_d4_equivalent(mask, np.fliplr(mask))


def test_single_scenario_fair_budget_and_light_cone_upper_ceiling() -> None:
    """AB-1-Nom (etch_offset=0) must execute 1 solve/step and upper_frequency_ceiling must pull down U_erode."""
    op = AnisotropicBlochOperator((32, 32), k_grid_side=5, max_g2=9, num_bands=6, epsilon=(1.0, 11.4))
    rng = np.random.default_rng(7)
    init = rng.normal(-0.08, 0.25, size=(2, 32, 32)).astype(np.float32)

    nom_cfg = ConstrainedRobustToConfig(
        lower_band=2,
        steps=8,
        learning_rate=0.08,
        filter_radius_over_a=0.08,
        etch_offset_over_a=0.0,
    )
    rob_cfg = ConstrainedRobustToConfig(
        lower_band=2,
        steps=4,
        learning_rate=0.08,
        filter_radius_over_a=0.08,
        etch_offset_over_a=0.014,
    )
    nom_res = run_constrained_robust_topology_optimization(op, init, config=nom_cfg, device="cpu")
    rob_res = run_constrained_robust_topology_optimization(op, init, config=rob_cfg, device="cpu")
    assert nom_res.operator_solves == rob_res.operator_solves == 16

    ceil_cfg = ConstrainedRobustToConfig(
        lower_band=2,
        steps=8,
        learning_rate=0.09,
        filter_radius_over_a=0.08,
        etch_offset_over_a=0.014,
        upper_frequency_ceiling=0.38,
        lambda_ceiling=14.0,
        fill_bounds=(0.20, 0.90),
    )
    free_cfg = ConstrainedRobustToConfig(
        lower_band=2,
        steps=8,
        learning_rate=0.09,
        filter_radius_over_a=0.08,
        etch_offset_over_a=0.014,
        upper_frequency_ceiling=None,
        fill_bounds=(0.20, 0.90),
    )
    res_free = run_constrained_robust_topology_optimization(op, init, config=free_cfg, device="cpu")
    res_ceil = run_constrained_robust_topology_optimization(op, init, config=ceil_cfg, device="cpu")
    u_free = evaluate_robust_multivalley_envelope_torch(
        op, torch.tensor(res_free.nominal_masks, dtype=torch.float64), lower_band=2
    )["hard_upper_erode"]
    u_ceil = evaluate_robust_multivalley_envelope_torch(
        op, torch.tensor(res_ceil.nominal_masks, dtype=torch.float64), lower_band=2
    )["hard_upper_erode"]
    assert float(u_ceil.mean()) < float(u_free.mean())

"""Unit tests for PhysLaw-Diff diffusion guidance callback."""
from __future__ import annotations

import pytest

torch = pytest.importorskip("torch")

from phc2d.inverse.generative.diffusion import DiffusionSampler, NoiseScheduler
from phc2d.inverse.generative.law_guidance import (
    SUPPORTED_MODES,
    anneal_temperature,
    make_physlaw_guidance,
)
from phc2d.inverse.generative.spectral_laws import AnalyticLawSpec


def _dummy_law() -> AnalyticLawSpec:
    return AnalyticLawSpec(
        lower_band=3,
        feature_names=("air", "air_sq", "s11", "breal_t1", "bphase_t1", "breal_t2", "bphase_t2"),
        width_intercept=0.01,
        width_coef=(0.03, -0.01, 0.5, 2.0, 0.02, -1.5, -0.01),
        center_intercept=0.20,
        center_coef=(0.45, 0.05, 0.01, 0.0, 0.002, 0.0, -0.001),
        feature_mean=(0.5, 0.25, 0.05, 0.0, 0.0, 0.0, 0.0),
        feature_std=(0.15, 0.15, 0.03, 0.002, 0.3, 0.002, 0.3),
        trust_radius=3.0,
        damping=1e-5,
    )


def test_anneal_temperature_is_monotonic():
    t_start = anneal_temperature(210, first_timestep=210, last_timestep=30, beta_start=2.0, beta_end=12.0)
    t_mid = anneal_temperature(120, first_timestep=210, last_timestep=30, beta_start=2.0, beta_end=12.0)
    t_end = anneal_temperature(30, first_timestep=210, last_timestep=30, beta_start=2.0, beta_end=12.0)
    assert t_start == pytest.approx(2.0)
    assert t_mid == pytest.approx(7.0)
    assert t_end == pytest.approx(12.0)


@pytest.mark.parametrize("mode", SUPPORTED_MODES)
def test_all_guidance_modes_run_inside_diffusion_sampler(mode):
    class ZeroModel:
        def __call__(self, sample, timestep, condition):
            return torch.zeros_like(sample)

    law = _dummy_law()
    cb = make_physlaw_guidance(
        law,
        mode=mode,
        target_center=0.44,
        target_width=0.06,
        step_size=0.05,
        first_timestep=4,
        last_timestep=1,
        binarization_mode="ste",
    )
    sampler = DiffusionSampler(NoiseScheduler(num_train_timesteps=6, schedule="cosine", torch=torch))
    out = sampler.sample(
        model=ZeroModel(),
        condition=torch.zeros((2, 13)),
        shape=(2, 1, 16, 16),
        seed=42,
        device="cpu",
        clip_x0=True,
        variance_type="posterior",
        guidance_callback=cb,
    )
    assert out.shape == (2, 1, 16, 16)
    assert torch.isfinite(out).all()


def test_guidance_window_noop_and_g4_phase_shuffle_differs():
    law = _dummy_law()
    x = torch.randn((2, 1, 16, 16)) * 0.5
    cb_g3 = make_physlaw_guidance(
        law, mode="G3", target_center=0.44, target_width=0.08, step_size=0.05,
        first_timestep=20, last_timestep=5, binarization_mode="soft",
    )
    cb_g4 = make_physlaw_guidance(
        law, mode="G4", target_center=0.44, target_width=0.08, step_size=0.05,
        first_timestep=20, last_timestep=5, binarization_mode="soft",
    )
    # Outside window: exact object identity (zero overhead).
    assert cb_g3(x, torch.tensor([21, 21])) is x
    assert cb_g3(x, torch.tensor([4, 4])) is x
    with torch.no_grad():
        y3 = cb_g3(x, torch.tensor([10, 10]))
        y4 = cb_g4(x, torch.tensor([10, 10]))
    assert torch.isfinite(y3).all() and torch.isfinite(y4).all()
    assert y3.min() >= -1.0 and y3.max() <= 1.0
    assert not torch.allclose(y3, y4)


def test_direct_loss_g4_always_shuffles_phase():
    from phc2d.inverse.generative.law_guidance import compute_physlaw_loss_torch

    law = _dummy_law()
    frac = torch.rand((2, 16, 16))
    l3, _ = compute_physlaw_loss_torch(
        frac, law=law, mode="G3", target_center=0.44, target_width=0.08,
        lambda_width=1.0, lambda_center=2.0, lambda_reg=0.25,
    )
    l4, _ = compute_physlaw_loss_torch(
        frac, law=law, mode="G4", target_center=0.44, target_width=0.08,
        lambda_width=1.0, lambda_center=2.0, lambda_reg=0.25,
    )
    assert not torch.allclose(l3, l4)


def test_unbounded_width_ablation_differs_from_bounded():
    from phc2d.inverse.generative.law_guidance import compute_physlaw_loss_torch

    law = _dummy_law()
    frac = torch.rand((2, 16, 16))
    lb, db = compute_physlaw_loss_torch(
        frac, law=law, mode="G3", target_center=0.44, target_width=0.08,
        lambda_width=1.0, lambda_center=2.0, lambda_reg=0.25, unbounded_width=False,
    )
    lu, du = compute_physlaw_loss_torch(
        frac, law=law, mode="G3", target_center=0.44, target_width=0.08,
        lambda_width=1.0, lambda_center=2.0, lambda_reg=0.25, unbounded_width=True,
    )
    assert not torch.allclose(lb, lu)
    assert torch.all(du["reg_loss"] == 0.0)


def test_smooth_margin_loss_and_flow_matching_clean_guidance():
    from phc2d.inverse.generative.flow_matching import euler_sample
    from phc2d.inverse.generative.law_guidance import compute_physlaw_loss_torch

    law = _dummy_law()
    frac = torch.rand((2, 16, 16), requires_grad=True)
    loss_sm, diag_sm = compute_physlaw_loss_torch(
        frac, law=law, mode="G6", target_center=0.44, target_width=0.06,
        lambda_width=1.0, lambda_center=25.0, lambda_reg=0.10, lambda_tv=0.05,
        loss_form="smooth_margin",
    )
    assert torch.isfinite(loss_sm).all()
    loss_sm.sum().backward()
    assert torch.isfinite(frac.grad).all()
    assert torch.all(diag_sm["tv_loss"] > 0.0)

    class ZeroVelocityModel:
        def __call__(self, state, time, condition):
            return torch.zeros_like(state)

    cond = torch.zeros((2, 13))
    plain = euler_sample(
        ZeroVelocityModel(), shape=(2, 1, 16, 16), condition=cond, steps=10, device="cpu", seed=17
    )
    zero_cb = make_physlaw_guidance(
        law, mode="G0", target_center=0.44, target_width=0.06, step_size=0.5,
        first_timestep=8, last_timestep=1, binarization_mode="soft",
    )
    guided_zero = euler_sample(
        ZeroVelocityModel(), shape=(2, 1, 16, 16), condition=cond, steps=10, device="cpu", seed=17,
        clean_guidance_callback=zero_cb,
    )
    assert torch.equal(plain, guided_zero)

    active_cb = make_physlaw_guidance(
        law, mode="G6", target_center=0.44, target_width=0.06, step_size=0.5,
        first_timestep=8, last_timestep=1, binarization_mode="soft",
    )
    guided_active = euler_sample(
        ZeroVelocityModel(), shape=(2, 1, 16, 16), condition=cond, steps=10, device="cpu", seed=17,
        clean_guidance_callback=active_cb,
    )
    assert torch.isfinite(guided_active).all()
    assert not torch.allclose(plain, guided_active)


def test_matched_tv_applies_to_g1_g2_when_explicit_while_preserving_defaults():
    from phc2d.inverse.generative.law_guidance import compute_physlaw_loss_torch

    law = _dummy_law()
    x = torch.randn((2, 1, 16, 16)) * 0.6
    t = torch.tensor([10, 10])

    # Default G2 (lambda_tv=None -> 0.0) matches explicit lambda_tv=0.0
    cb_g2_def = make_physlaw_guidance(
        law, mode="G2", target_center=0.44, target_width=0.06, step_size=0.10,
        first_timestep=20, last_timestep=5, binarization_mode="soft",
    )
    cb_g2_zero = make_physlaw_guidance(
        law, mode="G2", target_center=0.44, target_width=0.06, step_size=0.10,
        first_timestep=20, last_timestep=5, binarization_mode="soft", lambda_tv=0.0,
    )
    cb_g2_tv = make_physlaw_guidance(
        law, mode="G2", target_center=0.44, target_width=0.06, step_size=0.10,
        first_timestep=20, last_timestep=5, binarization_mode="soft", lambda_tv=0.05,
    )
    cb_g6_def = make_physlaw_guidance(
        law, mode="G6", target_center=0.44, target_width=0.06, step_size=0.10,
        first_timestep=20, last_timestep=5, binarization_mode="soft",
    )
    assert torch.equal(cb_g2_def(x, t), cb_g2_zero(x, t))
    assert not torch.allclose(cb_g2_def(x, t), cb_g2_tv(x, t))
    assert not torch.allclose(cb_g2_tv(x, t), cb_g6_def(x, t))

    frac = torch.rand((2, 16, 16), requires_grad=True)
    loss_tv_only, diag_tv = compute_physlaw_loss_torch(
        frac, law=law, mode="G1", target_center=0.44, target_width=0.06,
        lambda_width=0.0, lambda_center=0.0, lambda_reg=0.0, lambda_tv=0.05,
    )
    assert torch.allclose(loss_tv_only, 0.05 * diag_tv["tv_loss"])
    with pytest.raises(ValueError, match="nonnegative"):
        make_physlaw_guidance(
            law, mode="G2", target_center=0.44, target_width=0.06, step_size=0.1, lambda_tv=-0.01
        )

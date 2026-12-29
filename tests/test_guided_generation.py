"""Tests for PWE guidance, vector Flow Matching and DDPM x0 callbacks."""

from __future__ import annotations

import numpy as np
import pytest

from phc2d.inverse.generative.diffusion import DiffusionSampler, NoiseScheduler
from phc2d.inverse.generative.flow_matching import euler_sample, flow_matching_loss, linear_probability_path
from phc2d.physics.bloch_edges import BlochEdgeOperator
from phc2d.physics.guided_objective import apply_pwe_guidance, target_band_objective
from phc2d.models.diffusion_transformer import ParametricDiffusionDiT
from phc2d.models import build_model

torch = pytest.importorskip("torch")


def test_target_band_objective_prefers_requested_center_and_gap():
    edges = torch.tensor([[0.55, 0.57], [0.57, 0.58]], dtype=torch.float64)
    loss, metrics = target_band_objective(
        edges, target_center=0.565, target_gap=0.01, center_scale=0.01, gap_scale=0.01
    )
    assert loss.shape == (2,)
    assert metrics["center"].shape == (2,)
    assert float(loss[0]) < float(loss[1])


def test_pwe_guidance_returns_bounded_fraction_and_gradient_metrics():
    operator = BlochEdgeOperator((15, 17), [[0.17, 0.22], [0.41, -0.07]], cutoff=2)
    fraction = torch.sigmoid(torch.randn((2, 15, 17), dtype=torch.float64, generator=torch.Generator().manual_seed(4)))
    updated, metrics = apply_pwe_guidance(
        operator, fraction, target_center=0.57, target_gap=0.005, step_size=0.001
    )
    assert updated.shape == fraction.shape
    assert bool(torch.all((updated >= 0) & (updated <= 1)))
    assert metrics["gradient_norm"].shape == (2,)


def test_diffusion_sampler_accepts_x0_guidance_callback():
    class ZeroModel:
        def __call__(self, sample, timestep, condition):
            return torch.zeros_like(sample)

    scheduler = NoiseScheduler(num_train_timesteps=4, schedule="linear", torch=torch)
    sampler = DiffusionSampler(scheduler)
    condition = torch.zeros((2, 1), dtype=torch.float32)
    seen = []

    def callback(x0, timestep):
        seen.append(tuple(x0.shape))
        return x0.clamp(-1, 1)

    result = sampler.sample(
        model=ZeroModel(), condition=condition, shape=(2, 5), seed=2,
        clip_x0=True, guidance_callback=callback,
    )
    assert result.shape == (2, 5)
    assert len(seen) == 4


def test_flow_matching_path_and_euler_sampler():
    noise = torch.zeros((2, 4), dtype=torch.float32)
    clean = torch.ones((2, 4), dtype=torch.float32)
    state, velocity = linear_probability_path(noise, clean, torch.tensor([0.0, 0.5]))
    torch.testing.assert_close(state[0], noise[0])
    torch.testing.assert_close(velocity, clean - noise)
    assert float(flow_matching_loss(velocity, velocity)) == pytest.approx(0.0)

    class ConstantModel:
        def __call__(self, state, time, condition):
            return torch.ones_like(state)

    condition = torch.zeros((2, 1), dtype=torch.float32)
    result = euler_sample(
        ConstantModel(), shape=(2, 4), condition=condition, steps=4,
        device=torch.device("cpu"), seed=1,
    )
    assert result.shape == (2, 4)
    assert np.isfinite(result.numpy()).all()


def test_parametric_diffusion_dit_registry_and_forward():
    model = ParametricDiffusionDiT(parameter_dim=14, condition_dim=4, width=32, depth=1, heads=4)
    x = torch.randn((3, 14))
    timestep = torch.tensor([0.1, 0.4, 0.8])
    condition = torch.zeros((3, 4))
    output = model(x, timestep, condition)
    assert output.shape == x.shape


def test_periodic_unet_fourier_branch_preserves_image_contract():
    model = build_model(
        "periodic_conditional_ddpm_grid",
        input_shape=(1, 16, 16), condition_dim=4,
        base_channels=8, depth=2, time_embedding_dim=32, use_fourier=True,
    )
    output = model(torch.randn((2, 1, 16, 16)), torch.tensor([1, 2]), torch.zeros((2, 4)))
    assert output.shape == (2, 1, 16, 16)


def test_flow_exact_saved_noise_replay():
    args = dict(shape=(4, 3), condition=torch.zeros(4, 1), steps=5, device="cpu")
    def velocity(x, t, c):
        return x.sin()
    noise = torch.randn(args["shape"], generator=torch.Generator().manual_seed(71))
    copy = noise.clone()
    a = euler_sample(velocity, **args, seed=71)
    b = euler_sample(velocity, **args, initial_state=noise)
    assert torch.equal(a, b)
    assert torch.equal(noise, copy)
    with pytest.raises(ValueError):
        euler_sample(velocity, **args, initial_state=noise, seed=71)
    for bad in (noise[0], noise.double()):
        with pytest.raises(ValueError):
            euler_sample(velocity, **args, initial_state=bad)

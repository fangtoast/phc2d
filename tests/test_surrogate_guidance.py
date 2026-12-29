"""Contracts for bounded surrogate guidance and paired noise replay."""
import pytest

torch = pytest.importorskip('torch')

from phc2d.inverse.generative.diffusion import DiffusionSampler, NoiseScheduler
from phc2d.inverse.generative.surrogate_guidance import (
    make_boundary_center_guidance, make_boundary_target_margin_guidance,
    make_boundary_width_guidance, make_margin_guidance,
)


class Predictor:
    def predict_torch(self, fraction):
        x = fraction.mean(dim=(1, 2))
        # Increasing the fraction raises the upper band towards the target.
        return torch.stack((x * 0 + 0.6, 0.65 + 0.2 * x), dim=1)[:, None, :]


def make_callback(step):
    return make_margin_guidance(Predictor(), lower_band=1, target_frequency=.8,
                                beta=100, step_size=step, first_timestep=2, last_timestep=1)


def test_guidance_improves_margin_inside_window_under_no_grad():
    x = torch.zeros((2, 1, 4, 4))
    with torch.no_grad():
        y = make_callback(.1)(x, torch.tensor([2, 2]))
    assert torch.all(y > x)
    assert torch.max(torch.abs(y - x)) <= .100001
    assert make_callback(.1)(x, torch.tensor([3, 3])) is x


def test_zero_guidance_preserves_exact_paired_sampling():
    class ZeroModel:
        def __call__(self, sample, timestep, condition):
            return torch.zeros_like(sample)

    sampler = DiffusionSampler(NoiseScheduler(num_train_timesteps=4, schedule='linear', torch=torch))
    args = dict(model=ZeroModel(), condition=torch.zeros((2, 1)), shape=(2, 1, 4, 4),
                seed=9, device='cpu', clip_x0=True, variance_type='posterior')
    plain = sampler.sample(**args)
    guided = sampler.sample(**args, guidance_callback=make_callback(0))
    assert torch.equal(plain, guided)


class WidthOperator:
    def evaluate(self, fraction):
        weights = torch.arange(fraction.shape[-1], device=fraction.device, dtype=fraction.dtype)
        width = (fraction * weights).sum(dim=(1, 2))
        return torch.stack((width * 0, width), dim=1), None, None


def test_boundary_width_guidance_selects_positive_flips_and_preserves_batch():
    callback = make_boundary_width_guidance(WidthOperator(), max_pixels=2)
    x = torch.full((2, 1, 4, 4), -0.5)
    x[0, 0, :, :2] = 0.5
    original = x.clone()
    assert callback(x, torch.tensor([1, 1])) is x
    with torch.no_grad():
        guided = callback(x, torch.tensor([0, 0]))
    assert torch.equal(x, original)
    assert torch.count_nonzero((guided[0] > 0) != (x[0] > 0)) == 2
    assert torch.equal(guided[1], x[1])  # Uniform sample has no boundary.
    assert torch.all(guided[0, 0, :, 2] >= x[0, 0, :, 2])


def test_boundary_width_guidance_rejects_invalid_contracts():
    with pytest.raises(ValueError):
        make_boundary_width_guidance(WidthOperator(), max_pixels=0)
    callback = make_boundary_width_guidance(WidthOperator(), max_pixels=1)
    with pytest.raises(ValueError):
        callback(torch.zeros((2, 1, 4, 4)), torch.tensor([0, 1]))


def test_boundary_width_guidance_runs_at_final_sampling_step():
    class ZeroModel:
        def __call__(self, sample, timestep, condition):
            return torch.zeros_like(sample)

    sampler = DiffusionSampler(NoiseScheduler(num_train_timesteps=4, schedule='linear', torch=torch))
    args = dict(model=ZeroModel(), condition=torch.zeros((2, 1)), shape=(2, 1, 4, 4),
                seed=9, device='cpu', clip_x0=True, variance_type='posterior')
    plain = sampler.sample(**args)
    guided = sampler.sample(**args, guidance_callback=make_boundary_width_guidance(
        WidthOperator(), max_pixels=2))
    counts = ((plain > 0) != (guided > 0)).flatten(1).sum(dim=1)
    assert torch.all(counts <= 2)
    assert torch.any(counts > 0)


class CenterOperator:
    def evaluate(self, fraction):
        center = fraction.mean(dim=(1, 2))
        return torch.stack((center - .2, center + .2), dim=1), None, None


@pytest.mark.parametrize('target, expected', [(.1, -1), (.9, 1)])
def test_center_guidance_moves_toward_target_and_improves_margin(target, expected):
    x = torch.full((1, 1, 4, 4), -.5)
    x[0, 0, :, :2] = .5
    callback = make_boundary_center_guidance(CenterOperator(), target_frequency=target, max_pixels=2)
    assert callback(x, torch.tensor([1])) is x
    y = callback(x, torch.tensor([0]))
    old = (x > 0).float().mean().item()
    new = (y > 0).float().mean().item()
    assert expected * (new - old) > 0
    assert torch.count_nonzero((x > 0) != (y > 0)) == 2


def test_center_guidance_rejects_overshoot_and_invalid_frequency():
    with pytest.raises(ValueError):
        make_boundary_center_guidance(CenterOperator(), target_frequency=float('nan'), max_pixels=1)
    x = torch.full((1, 1, 4, 4), -.5)
    x[0, 0, :, :2] = .5
    callback = make_boundary_center_guidance(CenterOperator(), target_frequency=.51, max_pixels=2)
    assert callback(x, torch.tensor([0])) is x


def test_boundary_target_margin_guidance_backs_off_when_large_flip_overshoots():
    class NonlinearMarginOperator:
        def evaluate(self, fraction):
            delta = fraction.sum(dim=(1, 2)) - 8
            margin = delta - .75 * delta.square()
            return torch.stack((.8 - margin, .8 + margin), dim=1), None, None

    x = torch.full((2, 1, 4, 4), -.5)
    x[0, 0, :, :2] = .5
    original = x.clone()
    callback = make_boundary_target_margin_guidance(
        NonlinearMarginOperator(), target_frequency=.8, max_pixels=2)
    assert callback(x, torch.tensor([1, 1])) is x
    with torch.no_grad():
        y = callback(x, torch.tensor([0, 0]))
    assert torch.equal(x, original)
    assert torch.count_nonzero((x[0] > 0) != (y[0] > 0)) == 1
    assert torch.equal(x[1], y[1])
    edge = NonlinearMarginOperator().evaluate((y[0, 0] > 0).float()[None])[0][0]
    assert min(.8 - edge[0], edge[1] - .8) > 0


def test_boundary_target_margin_guidance_rejects_invalid_contracts():
    with pytest.raises(ValueError):
        make_boundary_target_margin_guidance(CenterOperator(), target_frequency=float('nan'), max_pixels=1)
    with pytest.raises(ValueError):
        make_boundary_target_margin_guidance(CenterOperator(), target_frequency=.8, max_pixels=0)
    callback = make_boundary_target_margin_guidance(CenterOperator(), target_frequency=.8, max_pixels=1)
    with pytest.raises(ValueError):
        callback(torch.zeros((2, 1, 4, 4)), torch.tensor([0, 1]))


def test_adaptive_guidance_switches_objective_per_cell_after_opening():
    class Operator:
        def evaluate(self, fraction):
            delta = fraction.sum(dim=(1, 2)) - 8
            return torch.stack((2 * delta, 3 * delta - .5), dim=1), None, None

    x = torch.full((2, 1, 4, 4), -.5)
    x[:, 0, :, :2] = .5
    x[1, 0, 0, 2:] = .5
    step = make_boundary_target_margin_guidance(
        Operator(), target_frequency=0., max_pixels=1, adaptive=True)
    # A closed cell widens despite losing margin. The open cell lowers B8.
    y = step(x, torch.zeros(2, dtype=torch.long))
    assert (y > 0).flatten(1).sum(1).tolist() == [9, 9]
    # Further margin improvement would close both gaps.
    assert step(y, torch.zeros(2, dtype=torch.long)) is y
    fixed = make_boundary_target_margin_guidance(
        Operator(), target_frequency=0., max_pixels=1)
    assert (fixed(y, torch.zeros(2, dtype=torch.long)) > 0).sum() == 16


def test_adaptive_closed_gap_rejects_equal_width():
    class Operator:
        def evaluate(self, fraction):
            delta = fraction.sum(dim=(1, 2)) - 8
            return torch.stack((delta, 2 * delta - delta.square()), dim=1), None, None

    x = torch.full((1, 1, 4, 4), -.5)
    x[:, 0, :, :2] = .5
    step = make_boundary_target_margin_guidance(
        Operator(), target_frequency=1., max_pixels=1, adaptive=True)
    assert step(x, torch.tensor([0])) is x


def test_margin_guidance_with_periodic_tv_reduces_roughness():
    from phc2d.inverse.generative.spectral_laws import periodic_tv_loss_torch

    checker = ((torch.arange(8)[:, None] + torch.arange(8)[None, :]) % 2).float() * 1.6 - 0.8
    x = checker.reshape(1, 1, 8, 8)
    cb_no_tv = make_margin_guidance(
        Predictor(), lower_band=1, target_frequency=0.8, beta=100.0,
        step_size=0.2, first_timestep=5, last_timestep=1, lambda_tv=0.0,
    )
    cb_tv = make_margin_guidance(
        Predictor(), lower_band=1, target_frequency=0.8, beta=100.0,
        step_size=0.2, first_timestep=5, last_timestep=1, lambda_tv=2.0,
    )
    with torch.no_grad():
        y_no_tv = cb_no_tv(x, torch.tensor([3]))
        y_tv = cb_tv(x, torch.tensor([3]))
    tv_no = periodic_tv_loss_torch((y_no_tv + 1.0) * 0.5).item()
    tv_yes = periodic_tv_loss_torch((y_tv + 1.0) * 0.5).item()
    assert tv_yes < tv_no
    with pytest.raises(ValueError):
        make_margin_guidance(
            Predictor(), lower_band=1, target_frequency=0.8, beta=100.0,
            step_size=0.2, first_timestep=5, last_timestep=1, lambda_tv=-0.1,
        )

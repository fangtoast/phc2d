"""Contracts for patch and reciprocal-lattice DiT denoisers."""

import pytest

torch = pytest.importorskip("torch")

from phc2d.inverse.generative.diffusion import DiffusionModel, DiffusionSampler, NoiseScheduler  # noqa: E402
from phc2d.models import get_model_factory_identity  # noqa: E402


@pytest.mark.parametrize("name", ["conditional_patch_dit", "lattice_relative_dit", "periodic_seam_dit"])
def test_patch_dit_sampler_reload_and_gradient(name):
    config = dict(model_name=name, model_params=dict(input_shape=(1, 8, 12), condition_dim=2,
                  patch_size=4, width=16, heads=2, depth=1))
    model = DiffusionModel(config)
    assert name in get_model_factory_identity(name) or "patch_dit" in get_model_factory_identity(name)
    x = torch.randn(2, 1, 8, 12)
    t = torch.tensor([0, 1])
    condition = torch.randn(2, 2)
    opt = torch.optim.Adam(model.parameters(), lr=.01)
    for _ in range(3):
        opt.zero_grad()
        (model(x, t, condition) - x).square().mean().backward()
        opt.step()
    restored = DiffusionModel(config)
    restored.module.load_state_dict(model.module.state_dict(), strict=True)
    torch.testing.assert_close(model(x, t, condition), restored(x, t, condition))
    assert (model(x, t, condition) - model(x, t, -condition)).abs().max() > 0
    if name == "lattice_relative_dit":
        shifted = model(torch.roll(x, 4, -1), t, condition)
        torch.testing.assert_close(shifted, torch.roll(model(x, t, condition), 4, -1), atol=1e-5, rtol=1e-5)
    with torch.no_grad():
        y = DiffusionSampler(NoiseScheduler(num_train_timesteps=3)).sample(
            model=model, condition=condition, seed=13)
    assert y.shape == x.shape and torch.isfinite(y).all()


def test_invalid_patch_shape():
    with pytest.raises(ValueError, match="patch size"):
        DiffusionModel(dict(model_name="conditional_patch_dit", model_params=dict(input_shape=(1, 8, 13))))


def test_periodic_seam_readout_is_initially_identity_and_wraps():
    from phc2d.models.generative.transformer import ConditionalPatchDiT, PeriodicSeamDiT
    from torch.nn import functional as F

    model = PeriodicSeamDiT((1, 8, 12), 2, patch_size=4, width=16, heads=2, depth=1)
    baseline = ConditionalPatchDiT((1, 8, 12), 2, patch_size=4, width=16, heads=2, depth=1)
    with torch.no_grad():
        baseline.readout.weight.normal_()
        baseline.readout.bias.normal_()
    missing, unexpected = model.load_state_dict(baseline.state_dict(), strict=False)
    assert missing == ["seam_readout.weight"] and not unexpected
    x, timestep, condition = torch.randn(2, 1, 8, 12), torch.tensor([1, 2]), torch.randn(2, 2)
    torch.testing.assert_close(model(x, timestep, condition), baseline(x, timestep, condition))
    pixels = torch.zeros(1, 1, 8, 12)
    pixels[..., 0, 0] = 1
    torch.testing.assert_close(model.seam_readout(F.pad(pixels, (1, 1, 1, 1), mode="circular")), torch.zeros_like(pixels))
    with torch.no_grad():
        model.seam_readout.weight[0, 0, 0, 1] = 1
    result = model.seam_readout(F.pad(pixels, (1, 1, 1, 1), mode="circular"))
    assert result[0, 0, 1, 0] == 1 and result.sum() == 1
    pixels.zero_()
    pixels[..., -1, 0] = 1
    result = model.seam_readout(F.pad(pixels, (1, 1, 1, 1), mode="circular"))
    assert result[0, 0, 0, 0] == 1 and result.sum() == 1


@pytest.mark.parametrize("halo", [1, 2, 3])
def test_periodic_overlap_roundtrip_and_backward(halo):
    from phc2d.models.generative.transformer import ConditionalPatchDiT, periodic_patch_sum
    from torch.nn import functional as F

    params = dict(input_shape=(2, 8, 12), condition_dim=2, patch_size=4, width=16,
                  heads=2, depth=1, patch_halo=halo)
    model = ConditionalPatchDiT(**params)
    x = torch.randn(2, 2, 8, 12, requires_grad=True)
    tiles = F.unfold(F.pad(x, (halo,) * 4, mode="circular"), 4 + 2 * halo, stride=4)
    y = periodic_patch_sum(tiles.transpose(1, 2), x.shape[-2:], 4, halo) / model.overlap_counts
    torch.testing.assert_close(y, x)
    y.sum().backward()
    torch.testing.assert_close(x.grad, torch.ones_like(x))
    wrapped = DiffusionModel(dict(model_name="conditional_patch_dit", model_params=params))
    wrapped.module.load_state_dict(model.state_dict(), strict=True)
    pred = wrapped(x, torch.arange(2), torch.randn(2, 2))
    assert pred.shape == x.shape
    pred.mean().backward()
    assert torch.isfinite(wrapped.module.readout.weight.grad).all()


def test_periodic_spectral_readout_control_and_learned_response():
    from phc2d.models.generative.transformer import SpectralReadout

    fixed = SpectralReadout((1, 8, 11), radius=2, hidden=4, learned=False)
    learned = SpectralReadout((1, 8, 11), radius=2, hidden=4, learned=True)
    low = torch.cos(2 * torch.pi * torch.arange(11) / 11)
    high = torch.cos(6 * torch.pi * torch.arange(11) / 11)
    x = (low + high).expand(2, 2, 8, 11).contiguous()
    torch.testing.assert_close(fixed.filtered(x), low.expand_as(x))
    torch.testing.assert_close(learned.filtered(x), fixed.filtered(x))
    with torch.no_grad():
        learned.gain[0, 1] = 2
        learned.mix[-1].weight.fill_(1)
    torch.testing.assert_close(learned.filtered(x)[:, 0], 2 * low.expand_as(x[:, 0]))
    def predict(v):
        return learned(v[:, :1], v[:, 1:])
    y = predict(x)
    torch.testing.assert_close(predict(x.roll(3, -1)), y.roll(3, -1))
    y.square().mean().backward()
    assert torch.isfinite(learned.gain.grad).all() and learned.gain.grad.abs().sum() > 0


@pytest.mark.parametrize("learned", [True, False])
def test_spectral_patch_dit_reload(learned):
    params = dict(input_shape=(1, 8, 12), condition_dim=2, patch_size=4, width=16, heads=2, depth=1,
                  spectral_readout=dict(radius=2, hidden=4, learned=learned))
    cfg = dict(model_name="conditional_patch_dit", model_params=params)
    model = DiffusionModel(cfg)
    x = torch.randn(2, 1, 8, 12)
    inputs = x, torch.arange(2), torch.randn(2, 2)
    torch.testing.assert_close(model(*inputs), torch.zeros_like(x))
    with torch.no_grad():
        model.module.spectral.mix[-1].weight.normal_()
    restored = DiffusionModel(cfg)
    restored.module.load_state_dict(model.module.state_dict(), strict=True)
    torch.testing.assert_close(restored(*inputs), model(*inputs))

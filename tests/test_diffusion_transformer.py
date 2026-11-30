"""Contracts for patch and reciprocal-lattice DiT denoisers."""

import pytest

torch = pytest.importorskip("torch")

from phc2d.inverse.generative.diffusion import DiffusionModel, DiffusionSampler, NoiseScheduler  # noqa: E402
from phc2d.models import get_model_factory_identity  # noqa: E402


@pytest.mark.parametrize("name", ["conditional_patch_dit", "lattice_relative_dit"])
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

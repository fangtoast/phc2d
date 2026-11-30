"""C05 generative-model contracts and smoke tests."""

from __future__ import annotations

import pytest

torch = pytest.importorskip("torch")

from phc2d.inverse.generative.diffusion import (  # noqa: E402
    ConditionSpec,
    ConditionVectorizer,
    DiffusionModel,
    DiffusionSampler,
    NoiseScheduler,
    classifier_free_guidance,
    diffusion_loss,
    flow_nll,
    mdn_negative_log_likelihood,
    parameter_count,
    vae_loss,
)
from phc2d.models import build_model, list_models  # noqa: E402


GENERATIVE_MODELS = (
    "standard_conditional_ddpm_grid",
    "periodic_conditional_ddpm_grid",
    "conditional_vae_grid",
    "conditional_gan_grid",
    "mdn_parametric",
    "cinn_parametric",
)


def test_c05_models_are_discoverable_without_building_torch_models() -> None:
    assert set(GENERATIVE_MODELS) <= set(list_models())


def test_condition_vectorizer_supports_named_physical_fields() -> None:
    vectorizer = ConditionVectorizer(
        spec=ConditionSpec(),
        category_values={
            "lower_band_index": ("1", "2"),
            "polarization": ("TE", "TM"),
            "objective_type": ("target_gap", "max_gap"),
        },
    )
    encoded = vectorizer.encode(
        {
            "target_frequency": 0.57,
            "target_gap": 0.08,
            "lower_band_index": "2",
            "polarization": "TE",
            "objective_type": "target_gap",
        },
        torch=torch,
    )
    assert encoded.shape == (1, 8)


@pytest.mark.parametrize("name", ["standard_conditional_ddpm_grid", "periodic_conditional_ddpm_grid"])
def test_diffusion_unets_predict_noise_with_the_same_contract(name: str) -> None:
    model = build_model(
        name,
        input_shape=(1, 16, 16),
        condition_dim=8,
        base_channels=8,
        depth=2,
        time_embedding_dim=32,
    )
    values = torch.randn(2, 1, 16, 16)
    condition = torch.randn(2, 8)
    prediction = model(values, torch.tensor([0, 3]), condition)
    assert prediction.shape == values.shape
    assert parameter_count(model) > 0


def test_periodic_diffusion_model_is_translation_equivariant() -> None:
    torch.manual_seed(7)
    model = build_model(
        "periodic_conditional_ddpm_grid",
        input_shape=(1, 16, 16),
        condition_dim=8,
        base_channels=8,
        depth=2,
        time_embedding_dim=32,
    ).eval()
    values = torch.randn(1, 1, 16, 16)
    condition = torch.randn(1, 8)
    timestep = torch.tensor([4])
    original = model(values, timestep, condition)
    shifted = model(torch.roll(values, shifts=(2, 4), dims=(-2, -1)), timestep, condition)
    assert torch.allclose(shifted, torch.roll(original, shifts=(2, 4), dims=(-2, -1)), atol=2e-5, rtol=2e-5)


def test_diffusion_scheduler_loss_guidance_and_sampling() -> None:
    scheduler = NoiseScheduler(num_train_timesteps=8)
    values = torch.randn(2, 1, 16, 16)
    timestep = torch.tensor([1, 4])
    noised, target_noise = scheduler.q_sample(values, timestep)
    assert noised.shape == values.shape
    assert diffusion_loss(target_noise, target_noise).item() == pytest.approx(0.0)
    assert torch.equal(classifier_free_guidance(target_noise, target_noise, guidance_scale=2.0), target_noise)
    model = build_model(
        "periodic_conditional_ddpm_grid",
        input_shape=(1, 16, 16),
        condition_dim=8,
        base_channels=4,
        depth=2,
        time_embedding_dim=16,
    )
    samples = DiffusionSampler(NoiseScheduler(num_train_timesteps=4)).sample(
        model=model,
        condition=torch.randn(2, 8),
        seed=11,
    )
    assert samples.shape == values.shape


def test_public_diffusion_model_wrapper_supports_requested_call_contract() -> None:
    model = DiffusionModel(
        {
            "name": "periodic_conditional_ddpm_grid",
            "params": {
                "input_shape": (1, 16, 16),
                "condition_dim": 8,
                "base_channels": 4,
                "depth": 2,
                "time_embedding_dim": 16,
            },
        }
    )
    noise = model(torch.randn(2, 1, 16, 16), torch.tensor([1, 2]), torch.randn(2, 8))
    assert noise.shape == (2, 1, 16, 16)


def test_vae_gan_mdn_and_cinn_smoke_contracts() -> None:
    values = torch.rand(2, 1, 16, 16)
    condition = torch.randn(2, 8)
    vae = build_model(
        "conditional_vae_grid",
        input_shape=(1, 16, 16),
        condition_dim=8,
        latent_dim=8,
        base_channels=8,
        depth=2,
    )
    reconstruction, mean, logvar = vae(values, condition)
    total, reconstruction_loss, kl = vae_loss(reconstruction, values, mean, logvar)
    assert reconstruction.shape == values.shape
    assert total.ndim == reconstruction_loss.ndim == kl.ndim == 0

    gan = build_model(
        "conditional_gan_grid",
        input_shape=(1, 16, 16),
        condition_dim=8,
        latent_dim=8,
        base_channels=8,
        depth=2,
    )
    fake = gan(condition)
    assert fake.shape == values.shape
    assert gan.discriminator(fake, condition).shape == (2,)

    mdn = build_model(
        "mdn_parametric",
        condition_dim=8,
        output_dim=6,
        hidden_dim=16,
        depth=2,
        mixture_components=3,
    )
    mdn_params = mdn(condition)
    assert mdn.sample(condition, num_samples=4).shape == (2, 4, 6)
    assert mdn_negative_log_likelihood(torch.randn(2, 6), mdn_params).ndim == 0

    cinn = build_model("cinn_parametric", condition_dim=8, output_dim=6, hidden_dim=16, depth=2)
    target = torch.randn(2, 6)
    latent, logdet = cinn(target, condition)
    reconstructed, inverse_logdet = cinn.inverse(latent, condition)
    assert torch.allclose(reconstructed, target, atol=1e-5, rtol=1e-5)
    assert torch.allclose(logdet + inverse_logdet, torch.zeros_like(logdet), atol=1e-5, rtol=1e-5)
    assert flow_nll(latent, logdet).ndim == 0

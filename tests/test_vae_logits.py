"""Verify the conditional VAE logits training path and compatibility."""

import pytest

torch = pytest.importorskip("torch")

from phc2d.inverse.generative.diffusion import vae_loss
from phc2d.models import build_model


def test_logits_loss_and_checkpoint_compatibility():
    kwargs = dict(input_shape=(1, 8, 8), condition_dim=3, latent_dim=4, base_channels=4, depth=1)
    model = build_model("conditional_vae_grid", **kwargs)
    old_keys = {"encoder.0.weight", "encoder.0.bias", "mu.weight", "mu.bias", "logvar.weight", "logvar.bias",
                "decoder.projection.weight", "decoder.projection.bias", "decoder.blocks.0.weight",
                "decoder.blocks.0.bias", "decoder.blocks.1.weight", "decoder.blocks.1.bias",
                "decoder.head.weight", "decoder.head.bias"}
    assert set(model.state_dict()) == old_keys
    restored = build_model("conditional_vae_grid", **kwargs)
    restored.load_state_dict(model.state_dict(), strict=True)
    values, condition = torch.rand(2, 1, 8, 8), torch.rand(2, 3)
    probability, mu, logvar = restored(values, condition, sample=False)
    logits, _, _ = restored(values, condition, sample=False, logits=True)
    torch.testing.assert_close(torch.sigmoid(logits), probability)
    torch.testing.assert_close(vae_loss(probability, values, mu, logvar)[0],
                               vae_loss(logits, values, mu, logvar, from_logits=True)[0])


def test_logits_amp_forward_and_backward():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = build_model("conditional_vae_grid", input_shape=(1, 8, 8), condition_dim=3,
                        latent_dim=4, base_channels=4, depth=1).to(device)
    values = torch.rand(2, 1, 8, 8, device=device)
    condition = torch.rand(2, 3, device=device)
    with torch.autocast(device_type=device, dtype=torch.float16 if device == "cuda" else torch.bfloat16):
        logits, mu, logvar = model(values, condition, logits=True)
        loss = vae_loss(logits, values, mu, logvar, from_logits=True)[0]
    loss.backward()
    assert torch.isfinite(loss)
    assert all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None)

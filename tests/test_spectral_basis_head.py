"""Synthetic state, gradient and initial-equivalence contracts."""

import pytest

torch = pytest.importorskip("torch")

from phc2d.models.spectral_basis_head import make_spectral_basis_head  # noqa: E402


def make_head(mode):
    torch.manual_seed(4)
    return make_spectral_basis_head(torch=torch, nn=torch.nn, latent_dim=5,
                                    output_shape=(2, 3), rank=2, mode=mode)


@pytest.mark.parametrize("mode", ["fixed", "residual", "trainable"])
def test_installed_basis_survives_state_dict_roundtrip(mode):
    head = make_head(mode)
    x = torch.randn(3, 5)
    with pytest.raises(RuntimeError, match="not been installed"):
        head(x)
    center = torch.arange(6, dtype=torch.float32)
    basis = torch.arange(12, dtype=torch.float32).reshape(6, 2) / 10
    head.install_basis(center, basis)
    expected = head(x)
    assert expected.shape == (3, 2, 3)
    clone = make_head(mode)
    clone.load_state_dict(head.state_dict(), strict=True)
    torch.testing.assert_close(clone(x), expected)
    expected.sum().backward()
    assert head.coefficients.weight.grad is not None
    assert isinstance(head.basis, torch.nn.Parameter) == (mode == "trainable")


def test_residual_is_exactly_zero_at_initialization():
    fixed, residual = make_head("fixed"), make_head("residual")
    center, basis, x = torch.randn(6), torch.randn(6, 2), torch.randn(4, 5)
    for head in (fixed, residual):
        head.install_basis(center, basis)
    torch.testing.assert_close(fixed(x), residual(x), rtol=0, atol=0)


def test_rejects_invalid_basis_and_mode():
    head = make_head("fixed")
    with pytest.raises(ValueError, match="shape"):
        head.install_basis(torch.zeros(7), torch.zeros(6, 2))
    with pytest.raises(ValueError, match="finite"):
        head.install_basis(torch.full((6,), float("nan")), torch.zeros(6, 2))
    with pytest.raises(ValueError, match="mode"):
        make_head("unknown")


def test_global_local_factory_preserves_old_head_and_pairs_coefficients():
    from phc2d.models.band.factorized_operator import build_global_local_band_operator_v1

    kwargs = dict(input_shape=(8, 8), output_shape=(2, 3), width=8, depth=1,
                  modes=(2, 2), norm_groups=2)
    torch.manual_seed(77)
    original = build_global_local_band_operator_v1(**kwargs)
    assert set(original.head.state_dict()) == {
        "norm.weight", "norm.bias", "projection.weight", "projection.bias"
    }
    states = []
    for mode in ("fixed", "residual", "trainable"):
        torch.manual_seed(77)
        model = build_global_local_band_operator_v1(
            **kwargs, spectral_basis_rank=2, spectral_basis_mode=mode
        )
        states.append(model.state_dict())
        model.head.install_basis(torch.zeros(6), torch.randn(6, 2))
        clone = build_global_local_band_operator_v1(
            **kwargs, spectral_basis_rank=2, spectral_basis_mode=mode
        )
        clone.load_state_dict(model.state_dict(), strict=True)
        assert clone.head.basis_installed
    for key in states[0]:
        if not key.startswith("head."):
            torch.testing.assert_close(states[0][key], states[1][key], rtol=0, atol=0)
            torch.testing.assert_close(states[0][key], states[2][key], rtol=0, atol=0)
    for key in ("head.coefficients.weight", "head.coefficients.bias"):
        torch.testing.assert_close(states[0][key], states[1][key], rtol=0, atol=0)
        torch.testing.assert_close(states[0][key], states[2][key], rtol=0, atol=0)


@pytest.mark.parametrize("mode", ["fixed", "residual", "trainable"])
def test_real_checkpoint_payload_loads_through_frozen_adapter(tmp_path, mode):
    import hashlib
    from types import SimpleNamespace

    import numpy as np

    from phc2d.forward.training.snapshots import checkpoint_weights
    from phc2d.models import build_model, get_model_spec
    from phc2d.surrogates.full_cell import FrozenBandAdapter

    name = "global_local_spectral_basis_v1"
    params = dict(width=8, depth=1, modes=(2, 2), norm_groups=2,
                  spectral_basis_rank=2, spectral_basis_mode=mode)
    model = build_model(name, input_shape=(8, 8), output_shape=(2, 3), **params)
    model.head.install_basis(torch.randn(6), torch.randn(6, 2))
    model.eval()
    contract = dict(target_shape=(2, 3), k_points=np.zeros((2, 2), dtype=np.float32),
                    k_points_sha256=None,
                    target_mean=np.zeros((2, 3), dtype=np.float32),
                    target_std=np.ones((2, 3), dtype=np.float32))
    session = SimpleNamespace(model=model, model_spec=get_model_spec(name), contract=contract,
                              input_shape=(8, 8), lane_index=None)
    run = SimpleNamespace(model_name=name, resolved={"model": {"params": params}})
    payload = checkpoint_weights(run, session, torch)
    path = tmp_path / "model.pt"
    torch.save(payload, path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    loaded = FrozenBandAdapter(path, sha256=digest, device="cpu")
    x = torch.randn(2, 8, 8)
    with torch.no_grad():
        expected = model(x)
    actual = loaded.predict_torch(x)
    torch.testing.assert_close(actual, expected, rtol=0, atol=0)

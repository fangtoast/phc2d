"""Region readouts preserve query ordering and existing model identity."""

import pytest

torch = pytest.importorskip("torch")

from phc2d.models import build_model  # noqa: E402


def model(mode):
    return build_model(
        "global_local_region_query_v1", input_shape=(8, 8), output_shape=(3, 4),
        width=8, depth=1, modes=(2, 2), norm_groups=2, channel_expansion=2,
        local_kernel=3, drop_path=0, dropout=0, head_hidden_dim=16,
        band_embedding_dim=4, region_grid=(2, 2), region_heads=2,
        region_readout=mode, k_points=torch.tensor([[0., 0.], [.2, .1], [.4, .3]]),
    ).eval()


@pytest.mark.parametrize("mode", ["mean", "attention"])
def test_region_query_reorders_and_handles_variable_query_points(mode):
    net = model(mode)
    x = torch.randn(2, 8, 8)
    points = torch.tensor([[.1, .2], [.4, .3], [.2, .1]])
    with torch.no_grad():
        a = net(x, k_points=points)
        b = net(x, k_points=points[[2, 0, 1]])
        c = net(x, k_points=points[:1])
    assert a.shape == (2, 3, 4) and c.shape == (2, 1, 4)
    torch.testing.assert_close(b, a[:, [2, 0, 1]], atol=1e-6, rtol=1e-5)
    torch.testing.assert_close(c, a[:, :1], atol=1e-6, rtol=1e-5)


@pytest.mark.parametrize("mode", ["mean", "attention"])
def test_region_query_backward_and_checkpoint_round_trip(mode):
    net = model(mode)
    output = net(torch.randn(2, 8, 8))
    output.square().mean().backward()
    assert net.head.token_encoder[0].weight.grad.isfinite().all()
    clone = model(mode)
    clone.load_state_dict(net.state_dict(), strict=True)
    assert clone.head.default_k_points.shape == (3, 2)


def test_invalid_region_configuration_rejected():
    with pytest.raises(ValueError, match="region-query"):
        model("invalid")


def test_region_controls_have_matched_parameter_counts():
    mean = model("mean")
    attention = model("attention")
    assert sum(p.numel() for p in mean.parameters()) == sum(
        p.numel() for p in attention.parameters()
    )


def test_spectral_attention_preserves_periodic_translation_and_head_parameters():
    from phc2d.models import architecture_fingerprint

    torch.manual_seed(19)
    spatial = model("attention")
    torch.manual_seed(19)
    spectral = model("spectral_attention")
    assert architecture_fingerprint(spatial) != architecture_fingerprint(spectral)
    assert sum(p.numel() for p in spatial.parameters()) == sum(p.numel() for p in spectral.parameters())
    for name, value in spatial.state_dict().items():
        torch.testing.assert_close(value, spectral.state_dict()[name], rtol=0, atol=0)
    x = torch.randn(2, 8, 8, requires_grad=True)
    reference = spectral(x)
    for shift in ((1, 0), (0, 1), (3, 2)):
        shifted = spectral(torch.roll(x, shift, dims=(-2, -1)))
        torch.testing.assert_close(reference, shifted, atol=2e-6, rtol=2e-5)
    reference.square().mean().backward()
    assert x.grad is not None and torch.isfinite(x.grad).all()
    assert spectral.head.token_encoder[0].weight.grad.isfinite().all()


def test_spectral_attention_zero_fourier_amplitudes_have_finite_gradients():
    net = model("spectral_attention")
    features = torch.zeros(2, 8, 8, 8, requires_grad=True)
    net.head(features).square().mean().backward()
    assert features.grad is not None and torch.isfinite(features.grad).all()


@pytest.mark.parametrize("mode", ["mean", "attention"])
def test_batch_partition_and_query_validation(mode):
    net = model(mode)
    x = torch.randn(3, 8, 8)
    with torch.no_grad():
        all_rows = net(x)
        parts = torch.cat((net(x[:1]), net(x[1:])))
    torch.testing.assert_close(all_rows, parts, atol=2e-6, rtol=1e-5)
    with pytest.raises(ValueError, match="k_points"):
        net(x, k_points=torch.empty((0, 2)))


@pytest.mark.parametrize("config_name", [
    "exp_fwd_053_region_query.yaml", "exp_fwd_055_spectral_region.yaml", "exp_fwd_056_translation.yaml",
    "exp_fwd_057_translation_edge.yaml", "exp_fwd_058_relative_extrema.yaml",
])
def test_disabled_head_dropout_keeps_model_rng_paired_across_readouts(config_name):
    from phc2d.workflows.forward.training_studies.band_pair_training import _resolve, training_predictor
    import yaml
    from pathlib import Path

    cfg = yaml.safe_load((Path("configs/research") / config_name).read_text())
    rng_states = []
    for arm in "ABCD":
        resolved = _resolve(cfg, arm, 0)
        params = resolved["model"]["params"]
        params.update(width=8, depth=2, modes=(2, 2), norm_groups=2,
                      channel_expansion=2, local_kernel=3, head_hidden_dim=16,
                      band_embedding_dim=4, drop_path=.1)
        if "region_heads" in params:
            params["region_heads"] = 2
        torch.manual_seed(0)
        net = build_model(resolved["model"]["name"], input_shape=(8, 8),
                          output_shape=(3, 4), k_points=torch.zeros(3, 2), **params).train()
        torch.manual_seed(123)
        predict = training_predictor(lambda m, x: m(x), resolved["training"], 1, "cpu", torch)
        predict(net, torch.arange(128).reshape(2, 8, 8).float() / 128).sum().backward()
        assert all(p.grad is None or p.grad.isfinite().all() for p in net.parameters())
        rng_states.append(torch.get_rng_state())
    assert all(torch.equal(rng_states[0], state) for state in rng_states[1:])


@pytest.mark.parametrize("weight", [.025, .05])
def test_region_attention_and_edge_loss_have_finite_gradients(weight):
    from phc2d.forward.losses.sampled_edges import make_full_cell_loss

    net = model("attention")
    objective = make_full_cell_loss(
        {"name": "sampled_pair_edge_huber_v1", "edge_weight": weight},
        mean=torch.zeros((3, 4)), std=torch.ones((3, 4)), torch=torch,
    )
    prediction = net(torch.ones(2, 8, 8))
    loss = objective(prediction, torch.zeros_like(prediction))
    loss.backward()
    assert torch.isfinite(loss)
    assert net.head.attention.in_proj_weight.grad.isfinite().all()

"""Exercise frozen forward and query predictions in inverse ranking and optimization.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

import numpy as np
import pytest

from phc2d.data.lift import lift_rho_to_grid
from phc2d.inverse import CandidateBatch, GenerativeInverseConfig, rank_candidates
from phc2d.inverse.generative.objective_training import (
    surrogate_predict_for_objective as _surrogate_predict_for_objective,
)
from phc2d.inverse.generative.surrogate_ranking import (
    rank_candidates_on_device as _rank_candidates_on_device,
)
from phc2d.inverse.surrogate_runtime import build_surrogate as _build_surrogate
from phc2d.models import build_model
from phc2d.training import resolve_device


def _frozen_case(kind, tmp_path, torch, *, input_repr="rho_wedge"):
    """Build the same fixed-k prediction task using native and query checkpoints."""
    candidates = torch.tensor([[0.1, 0.2, 0.3], [0.6, 0.7, 0.8]], requires_grad=True)
    k_points = torch.tensor([[0.0, 0.0], [0.5, 0.0], [0.0, 0.0]])
    band_shape = (len(k_points), 2)
    dataset = tmp_path / "data.npz"
    np.savez(
        dataset,
        rho=candidates.detach().numpy(),
        Wh=np.zeros((2, *band_shape), np.float32),
        idx_train=[0],
        idx_val=[],
        idx_test=[1],
        config_yaml=f"k_path:\n  points: {k_points.tolist()}\n",
    )
    name = "mlp_query" if kind == "query" else "mlp"
    output_shape = (band_shape[1],) if kind == "query" else band_shape
    params = {"hidden_dim": 8, "depth": 1}
    input_shape = {"rho_wedge": (3,), "rho_grid": (4, 4), "image_binary": (4, 4, 1)}[input_repr]
    query_options = {"k_dim": 2} if kind == "query" else {}
    reference = build_model(
        name, input_shape=input_shape, output_shape=output_shape, **params, **query_options
    )
    reference.eval()
    with torch.no_grad():
        for parameter in reference.parameters():
            parameter.fill_(0.125)
    checkpoint = tmp_path / "model.pt"
    torch.save(
        {
            "model_name": name,
            "input_shape": input_shape,
            "output_shape": output_shape,
            "state_dict": reference.state_dict(),
            "model_params": params,
            "resolved_config": {"dataset": {"input_repr": input_repr}, "model": {"params": params}},
        },
        checkpoint,
    )
    cfg = GenerativeInverseConfig(
        dataset_path=dataset, output_dir=tmp_path, surrogate_top_m=1, allow_mock_surrogate=False,
        output_repr="rho_wedge" if input_repr == "rho_wedge" else "rho_grid",
        surrogate={"kind": kind, "checkpoint_path": str(checkpoint)},
    )
    device_info = resolve_device({"device": "cpu"}, torch_module=torch)
    proxy = _build_surrogate(
        cfg, input_dim=3, target_shape=band_shape, torch=torch, device=device_info.torch_device
    )
    return proxy, cfg, device_info, candidates, reference, k_points


@pytest.mark.parametrize("kind", ["forward", "query"])
def test_frozen_prediction_in_ranking_and_objective(kind, tmp_path):
    torch = pytest.importorskip("torch")
    proxy, cfg, device_info, candidates, reference, k_points = _frozen_case(kind, tmp_path, torch)
    if kind == "query":
        expected = torch.stack([reference(candidates, k.expand(2, -1)) for k in k_points], dim=1)
    else:
        expected = reference(candidates)
    expected_numpy = expected.detach().numpy()
    samples = candidates.detach().numpy()
    prediction = proxy.predict(samples)
    assert isinstance(prediction, np.ndarray)
    np.testing.assert_allclose(prediction, expected_numpy, rtol=1e-5, atol=1e-6)
    torch.testing.assert_close(proxy.predict_tensor(candidates=candidates), expected)
    with pytest.raises(ValueError):
        proxy.predict_torch(candidates, standardized=True)
    fixed = proxy.predict_torch(candidates, no_grad=True)
    assert not fixed.requires_grad
    torch.testing.assert_close(fixed, expected)
    with torch.no_grad():
        assert not proxy.predict_torch(candidates).requires_grad

    batch = CandidateBatch("target", {}, samples, "rho_wedge")
    ranked = rank_candidates(batch, proxy, expected_numpy[1], top_m=1)
    # Expose only the published tensor capability to the production consumers.
    graph_states = []

    class TensorPredictor:
        def predict_torch(self, rho, *, standardized=False, no_grad=False):
            bands = proxy.predict_torch(rho, standardized=standardized, no_grad=no_grad)
            graph_states.append(bands.requires_grad)
            return bands

    predictor = TensorPredictor()
    report, _ = _rank_candidates_on_device(
        candidates=candidates, surrogate=predictor, target=expected[1].detach(), cfg=cfg,
        torch=torch, device_info=device_info,
    )
    assert ranked.selected_indices.tolist() == report["selected_indices"].tolist() == [1]
    np.testing.assert_allclose(
        report["selected_predictions"], expected_numpy[1:], rtol=1e-5, atol=1e-6
    )
    objective_prediction = _surrogate_predict_for_objective(predictor, candidates)
    assert graph_states == [False, True]
    torch.testing.assert_close(objective_prediction, expected)
    gradient = torch.autograd.grad(objective_prediction.sum(), candidates)[0]
    torch.testing.assert_close(gradient, torch.autograd.grad(expected.sum(), candidates)[0])
    assert torch.isfinite(gradient).all() and torch.count_nonzero(gradient) > 0


def test_legacy_tensor_predictor_preserves_gradients_and_supports_inference_only_calls():
    torch = pytest.importorskip("torch")
    from phc2d.surrogates import predict_bands_torch

    class LegacyPredictor:
        def predict_tensor(self, candidates):
            return candidates.square()

    proxy = LegacyPredictor()
    values = torch.tensor([[[0.2, 0.6]]], requires_grad=True)
    prediction = predict_bands_torch(proxy, values)
    torch.testing.assert_close(torch.autograd.grad(prediction.sum(), values)[0], 2 * values)
    fixed = predict_bands_torch(proxy, values, no_grad=True)
    assert not fixed.requires_grad
    torch.testing.assert_close(fixed, values.square())
    with pytest.raises(ValueError):
        predict_bands_torch(proxy, values, standardized=True)


@pytest.mark.parametrize("input_repr", ["rho_grid", "image_binary"])
@pytest.mark.parametrize("kind", ["forward", "query"])
def test_grid_predictions_preserve_layout_and_gradients_for_rasters_and_wedges(tmp_path, input_repr, kind):
    torch = pytest.importorskip("torch")
    proxy, _, _, wedges, reference, k_points = _frozen_case(kind, tmp_path, torch, input_repr=input_repr)
    # Independent p4m linear map from the NumPy reference, allowing a gradient oracle for wedges.
    basis = torch.as_tensor(np.stack([lift_rho_to_grid(row) for row in np.eye(3)]), dtype=wedges.dtype)
    expanded = torch.einsum("bw,wij->bij", wedges, basis)
    rasters = torch.linspace(0.1, 0.9, 32).reshape(2, 4, 4).requires_grad_()

    for raw, grid in ((wedges, expanded), (rasters, rasters)):
        model_inputs = grid.unsqueeze(-1) if input_repr == "image_binary" else grid
        if kind == "query":
            expected = torch.stack([reference(model_inputs, k.expand(2, -1)) for k in k_points], dim=1)
        else:
            expected = reference(model_inputs)
        seen_inputs = []
        with proxy.model.register_forward_pre_hook(lambda _, args: seen_inputs.append(args[0].detach())):
            ranking_prediction = proxy.predict(raw.detach().numpy())
            objective_prediction = _surrogate_predict_for_objective(proxy, raw)
        assert seen_inputs
        for seen in seen_inputs:
            torch.testing.assert_close(seen, model_inputs.detach())
        np.testing.assert_allclose(ranking_prediction, expected.detach().numpy(), rtol=1e-5, atol=1e-6)
        torch.testing.assert_close(objective_prediction, expected)
        torch.testing.assert_close(
            torch.autograd.grad(objective_prediction.sum(), raw)[0],
            torch.autograd.grad(expected.sum(), raw)[0],
        )

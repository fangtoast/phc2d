"""Check target-pair supervision against physical-frequency extrema."""
import pytest

from phc2d.forward.evaluation.full_cell import evaluate_full_cell
from phc2d.forward.losses.sampled_edges import TARGET_EDGE_LOSS, make_full_cell_loss


def test_supervision_uses_physical_edges_with_closed_gaps_and_preserves_full_spectrum():
    torch = pytest.importorskip("torch")
    mean = torch.tensor([[0., 3., 7.], [0., 6., 2.]])
    std = torch.tensor([[1., 2., 1.], [1., 1., 4.]])
    target = torch.zeros(1, 2, 3)
    # Physical lower/upper edges move from (6, 2) to (5, 4).
    prediction = torch.tensor([[[1., 1., 1.], [0., -2., 0.5]]], requires_grad=True)
    config = {"name": TARGET_EDGE_LOSS, "lower_band": 2, "edge_weight": 0.2}
    loss = make_full_cell_loss(config, mean=mean, std=std, torch=torch)
    actual = loss(prediction, target)
    base = prediction.square().mean()
    # Mean train scale for the selected pair is 2. Both Huber residuals are <= 1.
    expected = base + 0.2 * (0.5 * (0.5 ** 2 + 1.0 ** 2) / 2)
    torch.testing.assert_close(actual, expected)
    actual.backward()
    assert prediction.grad.isfinite().all() and prediction.grad[0, 0, 0] != 0
    torch.testing.assert_close(loss(target, target), torch.tensor(0.0))
    for invalid in ({"lower_band": 3}, {"edge_weight": float("nan")}, {"edge_weight": -1}):
        with pytest.raises(ValueError):
            make_full_cell_loss({**config, **invalid}, mean=mean, std=std, torch=torch)


def test_selected_pair_metrics_include_misses_boundary_and_false_positives():
    torch = pytest.importorskip("torch")
    true = torch.tensor([[[1., 4.]], [[2., 3.]], [[3., 4.]], [[0., 1.]]])
    pred = torch.tensor([[[1., 4.]], [[1., 4.]], [[3., 4.]], [[1., 4.]]])
    # At f=2 a band edge on the target frequency has zero margin (not a hit).
    metrics = evaluate_full_cell(
        torch.nn.Identity(), [(pred, true), (pred[2:3], true[:1])],
        device="cpu", mean=torch.zeros(1, 2), std=torch.ones(1, 2),
        model_spec=None, k_points=None, lane_index=None, torch_module=torch,
        forward_model=lambda model, values, **_: model(values),
        target_pair={"lower_band": 1, "frequency": 2.},
    )["sampled_target_pair"]
    assert metrics["sample_count"] == 5
    assert (metrics["true_positive"], metrics["false_positive"],
            metrics["false_negative"], metrics["true_negative"]) == (1, 2, 1, 1)
    assert metrics["lower_edge_mae"] == pytest.approx(0.8)
    assert metrics["upper_edge_mae"] == pytest.approx(0.8)
    assert metrics["margin_mae"] == pytest.approx(1.0)

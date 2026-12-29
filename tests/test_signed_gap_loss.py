"""Tests for single-domain sampled signed-width supervision."""

import pytest

from phc2d.forward.losses.sampled_edges import MATRIX_MSE, SIGNED_GAP_LOSS, make_full_cell_loss

torch = pytest.importorskip("torch")


def _objective(mean, std, weight=0.1):
    config = {"name": "signed_gap_huber_v1", "gap_weight": weight}
    return make_full_cell_loss(config, mean=mean, std=std, torch=torch)


def test_all_physical_pairs_use_separate_scales_and_independent_extremum_locations():
    mean = torch.tensor([[3., 5., 12.], [1., 4., 7.]])
    std = torch.tensor([[1., 1., 5.], [3., 3., 7.]])
    truth = torch.zeros(1, 2, 3)
    pred = torch.tensor([[[0., 0., 0.], [1., 0., 1.]]])
    # True gaps (1,2) become (0,7) after both extrema change k.
    # Pair scales (2,4) give residuals (-0.5,1.25), straddling the Huber transition.
    expected = pred.square().mean() + 0.1 * (0.125 + 0.75) / 2
    torch.testing.assert_close(_objective(mean, std)(pred, truth), expected)
    torch.testing.assert_close(_objective(8 * mean, 8 * std)(pred, truth), expected)


@pytest.mark.parametrize("peak", [4., 6.])
def test_negative_widths_preserve_gradient_direction_for_cross_k_overlap(peak):
    truth = torch.tensor([[[5., 6.], [1., 3.]]])
    pred = torch.tensor([[[peak, 6.], [1., 3.]]], requires_grad=True)
    joint = _objective(torch.zeros(2), torch.ones(2), weight=1.)
    extra = joint(pred, truth) - (pred - truth).square().mean()
    torch.testing.assert_close(extra, torch.tensor(0.5))
    extra.backward()
    # Both widths are negative. Only the low-band peak and high-band trough move.
    expected = torch.tensor([[[peak - 5, 0.], [0., 5 - peak]]])
    torch.testing.assert_close(pred.grad, expected)


def test_flat_extrema_share_the_gradient_and_equal_shifts_cancel():
    truth = torch.tensor([[[1., 3.], [1., 3.]]])
    pred = torch.tensor([[[2., 3.], [2., 3.]]], requires_grad=True)
    joint = _objective(torch.zeros(2), torch.ones(2), weight=1.)
    extra = joint(pred, truth) - (pred - truth).square().mean()
    extra.backward()
    torch.testing.assert_close(pred.grad, torch.tensor([[[.5, -.5], [.5, -.5]]]))
    torch.testing.assert_close(joint(truth + 2., truth), torch.tensor(4.))


def test_partial_labels_keep_observed_point_mse_but_require_complete_pairs_for_width():
    pred = torch.tensor([
        [[0., 1., 4.], [0., 1., 4.]],
        [[1., 5., torch.nan], [1., 5., 9.]],
        [[1., torch.nan, 8.], [1., 2., 8.]],
        [[torch.nan] * 3, [torch.nan] * 3],
    ], requires_grad=True)
    mask = pred.isfinite()
    truth = torch.zeros_like(pred).masked_fill(~mask, torch.nan)
    objective = _objective(torch.zeros(3), torch.ones(3))
    actual = objective(pred, truth, valid_mask=mask)
    mse = (34 / 6 + 133 / 5 + 134 / 5) / 3
    # The first cell contributes mean(.5,2.5), the second 3.5, the rest have no pair.
    torch.testing.assert_close(actual, torch.tensor(mse + .1 * (1.5 + 3.5) / 2))
    actual.backward()
    assert pred.grad.isfinite().all() and not pred.grad[~mask].any()
    empty = objective(pred, truth, valid_mask=torch.zeros_like(mask))
    assert empty.item() == 0 and not torch.autograd.grad(empty, pred)[0].any()


def test_zero_weight_exactly_matches_mse_and_gradient():
    truth = torch.tensor([[[1., 4.], [2., 5.]]])
    pred = torch.tensor([[[4., 5.], [0., 2.]]], requires_grad=True)
    mean, std = torch.zeros(2), torch.ones(2)
    mse = make_full_cell_loss(MATRIX_MSE, mean=mean, std=std, torch=torch)(pred, truth)
    actual = _objective(mean, std, weight=0)(pred, truth)
    assert torch.equal(actual, mse)
    assert torch.equal(torch.autograd.grad(actual, pred)[0], torch.autograd.grad(mse, pred)[0])


@pytest.mark.parametrize("params", [
    {}, {"gap_weight": -1}, {"gap_weight": float("nan")}, {"gap_weight": True},
    {"gap_weight": 0.1, "lower_band": 1},
])
def test_signed_gap_rejects_invalid_weights_and_single_pair_options(params):
    with pytest.raises(ValueError, match="gap_weight"):
        make_full_cell_loss({"name": SIGNED_GAP_LOSS, **params}, mean=torch.zeros(2),
                            std=torch.ones(2), torch=torch)

"""Independent physical band edges on every adjacent pair of a sampled spectrum."""

import pytest

from phc2d.forward.losses.sampled_edges import make_full_cell_loss

torch = pytest.importorskip("torch")
NAME = "sampled_pair_edge_huber_v1"


def _objective(mean, std, weight=0.1):
    config = {"name": NAME, "edge_weight": weight}
    return make_full_cell_loss(config, mean=mean, std=std, torch=torch)


def test_physical_extrema_switch_k_and_use_their_own_pair_scales():
    mean = torch.tensor([[3., 5., 12.], [1., 4., 7.]])
    std = torch.tensor([[1., 1., 5.], [3., 3., 7.]])
    target = torch.zeros(1, 2, 3)
    pred = torch.tensor([[[0., 0., 0.], [1., 0., 1.]]], requires_grad=True)
    # (L,U) change from (3,4), (5,7) to (4,4), (5,12) at pair scales 2,4.
    expected = pred.square().mean() + .1 * (.125 + 0 + 0 + .75) / 4
    actual = _objective(mean, std)(pred, target)
    torch.testing.assert_close(actual, expected)
    torch.testing.assert_close(_objective(8 * mean, 8 * std)(pred, target), expected)

    # With complete labels this is the mean of the old single-pair objectives.
    legacy = []
    for pair in (1, 2):
        config = dict(name="target_pair_edge_huber_v1", lower_band=pair, edge_weight=.1)
        legacy.append(make_full_cell_loss(config, mean=mean, std=std, torch=torch)(pred, target))
    reference = torch.stack(legacy).mean()
    torch.testing.assert_close(actual, reference)
    torch.testing.assert_close(torch.autograd.grad(actual, pred)[0],
                               torch.autograd.grad(reference, pred)[0])


def test_equal_shift_penalized_despite_matching_width_and_plateaus_split_gradients():
    mean, std = torch.zeros(2), torch.ones(2)
    truth = torch.tensor([[[1., 3.], [1., 3.]]])
    pred = (truth + 1).requires_grad_()
    width = make_full_cell_loss(dict(name="signed_gap_huber_v1", gap_weight=.1),
                                mean=mean, std=std, torch=torch)
    extra = _objective(mean, std)(pred, truth) - width(pred, truth)
    torch.testing.assert_close(extra, torch.tensor(.05))
    extra.backward()
    torch.testing.assert_close(pred.grad, torch.full_like(pred, .025))


def test_overlap_has_gradients_at_separate_predicted_peak_and_trough():
    truth = torch.tensor([[[5., 7.], [2., 4.]]])
    pred = torch.tensor([[[6., 7.], [2., 3.]]], requires_grad=True)
    loss = _objective(torch.zeros(2), torch.ones(2), weight=1.)
    (loss(pred, truth) - (pred - truth).square().mean()).backward()
    torch.testing.assert_close(pred.grad, torch.tensor([[[.5, 0.], [0., -.5]]]))


def test_incomplete_pairs_lose_only_their_edge_terms_and_cells_remain_equally_weighted():
    pred = torch.tensor([
        [[0., 1., 4.], [0., 1., 4.]],
        [[1., 5., torch.nan], [1., 5., 9.]],
        [[1., torch.nan, 8.], [1., 2., 8.]],
        [[torch.nan] * 3, [torch.nan] * 3],
    ], requires_grad=True)
    mask = pred.isfinite()
    truth = torch.zeros_like(pred).masked_fill(~mask, torch.nan)
    loss = _objective(torch.zeros(3), torch.ones(3))
    actual = loss(pred, truth, valid_mask=mask)
    mse = (34 / 6 + 133 / 5 + 134 / 5) / 3
    # Complete pair counts are 2, 1, 0, 0.
    torch.testing.assert_close(actual, torch.tensor(mse + .1 * (1.125 + 2.5) / 2))
    actual.backward()
    assert pred.grad.isfinite().all() and not pred.grad[~mask].any()
    empty = loss(pred, truth, valid_mask=torch.zeros_like(mask))
    assert empty.item() == 0 and not torch.autograd.grad(empty, pred)[0].any()
    with pytest.raises(ValueError, match="valid_mask"):
        loss(pred, truth, valid_mask=mask.float())


def test_zero_weight_matches_full_mse_and_empty_batch_is_differentiable():
    mean, std = torch.zeros(2), torch.ones(2)
    pred = torch.tensor([[[1., 4.], [2., 5.]]], requires_grad=True)
    target = torch.zeros_like(pred)
    mse = torch.nn.functional.mse_loss(pred, target)
    actual = _objective(mean, std, weight=0)(pred, target)
    assert torch.equal(actual, mse)
    assert torch.equal(torch.autograd.grad(actual, pred)[0], torch.autograd.grad(mse, pred)[0])
    empty = _objective(mean, std)(pred[:0], target[:0])
    assert empty.item() == 0 and not torch.autograd.grad(empty, pred)[0].any()


@pytest.mark.parametrize("options", [
    {}, {"edge_weight": -1}, {"edge_weight": True}, {"edge_weight": float("nan")},
    {"edge_weight": float("inf")}, {"edge_weight": .1, "lower_band": 1}, {"gap_weight": .1},
])
def test_invalid_edge_options(options):
    with pytest.raises(ValueError, match="edge_weight"):
        make_full_cell_loss({"name": NAME, **options}, mean=torch.zeros(2),
                            std=torch.ones(2), torch=torch)


def test_requires_adjacent_bands_nonempty_grid_and_finite_positive_scales():
    for std in (torch.ones(1), torch.empty(0, 2), torch.tensor([1., 0.]),
                torch.tensor([1., torch.inf])):
        with pytest.raises(ValueError):
            _objective(torch.zeros_like(std), std)
    objective = _objective(torch.zeros(2), torch.ones(2))
    for shape in ((1, 3, 1), (1, 0, 2)):
        with pytest.raises(ValueError):
            objective(torch.empty(shape), torch.empty(shape))

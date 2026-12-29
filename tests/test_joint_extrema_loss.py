"""Geometry-independent checks for the paired extremum supervision experiment."""

import pytest

from phc2d.forward.losses.sampled_edges import (
    JOINT_EXTREMA_LOSS,
    MATRIX_MSE,
    make_full_cell_loss,
    sampled_pair_sites,
)
from phc2d.forward.losses.true_extrema import true_extremum_loss

torch = pytest.importorskip("torch")


def _objective(mean, std, **options):
    config = dict(name=JOINT_EXTREMA_LOSS, alpha=0.05, beta=0.05, tolerance=1e-6,
                  selection="predicted")
    return make_full_cell_loss({**config, **options}, mean=mean, std=std, torch=torch)


def test_disabled_terms_recover_full_matrix_mse_and_its_gradient():
    prediction = torch.tensor([[[0.1, 1.5], [-0.5, 0.2]]], requires_grad=True)
    target = torch.zeros_like(prediction)
    std = torch.ones(2, 2)
    baseline = make_full_cell_loss(MATRIX_MSE, mean=std, std=std, torch=torch)
    joint = _objective(std, std, alpha=0, beta=0)
    plain, disabled = baseline(prediction, target), joint(prediction, target)
    assert torch.equal(plain, disabled)
    assert torch.equal(torch.autograd.grad(plain, prediction)[0],
                       torch.autograd.grad(disabled, prediction)[0])


def test_true_positions_match_one_pair_reference_for_every_band_and_physical_scale():
    # The normalized and physical extrema lie at different points on this grid.
    mean = torch.tensor([[2., 6., 7.], [4., 2., 9.], [4., 3., 8.]])
    std = torch.tensor([[1., 4., 4.], [2., 3., 6.], [2., 6., 1.]])
    target = torch.zeros(2, 3, 3)
    target[1, 2, 1] = 1.
    prediction = torch.arange(18).reshape(target.shape).float().div(13).requires_grad_()
    joint = _objective(mean, std, alpha=0.1, beta=0.)
    references = [
        true_extremum_loss(prediction * std + mean, target * std + mean,
                           lower_band=n, tolerance=1e-6, frequency_scale=std[:, n-1:n+1].mean())
        for n in (1, 2)
    ]
    expected = (prediction - target).square().mean() + 0.1 * torch.stack(references).mean()
    actual = joint(prediction, target)
    torch.testing.assert_close(actual, expected)
    torch.testing.assert_close(torch.autograd.grad(actual, prediction)[0],
                               torch.autograd.grad(expected, prediction)[0])
    scaled = _objective(mean * 8, std * 8, alpha=0.1, beta=0., tolerance=8e-6)
    torch.testing.assert_close(scaled(prediction, target), actual)


def test_predicted_extrema_supervise_truth_at_the_same_k_instead_of_its_own_extremum():
    target = torch.tensor([[[3., 6.], [1., 7.], [0., 4.]]])
    prediction = torch.tensor([[[3., 6.], [4., 3.], [0., 4.]]], requires_grad=True)
    # True extrema at k0 and k2 already match. Both spurious extrema are at k1.
    base = (prediction - target).square().mean()
    joint = _objective(torch.zeros(2), torch.ones(2), alpha=1., beta=1.)
    extra = joint(prediction, target) - base
    torch.testing.assert_close(extra, torch.tensor((2.5 + 3.5) / 2))
    extra.backward()
    torch.testing.assert_close(prediction.grad, torch.tensor([[[0., 0.], [.5, -.5], [0., 0.]]]))


def test_plateau_mass_is_per_side_and_shared_sites_contribute_to_both_terms():
    truth = torch.tensor([[[1., 4.], [1. - 5e-7, 3.], [0., 2.]]])
    prediction = (truth + 1).requires_grad_()
    joint = _objective(torch.zeros(2), torch.ones(2), alpha=0.3, beta=0.7)
    extra = joint(prediction, truth) - (prediction - truth).square().mean()
    extra.backward()
    torch.testing.assert_close(extra, torch.tensor(0.5))
    torch.testing.assert_close(prediction.grad, torch.tensor([[[.25, 0.], [.25, 0.], [0., .5]]]))


def test_predicted_rank_uses_physical_cutoff_ties_and_same_k_errors_only_for_beta():
    physical = torch.tensor([[10., 17.], [8., 14.], [7.9999995, 19.],
                             [7.999998, 18.], [6., 15.]], dtype=torch.float64)
    pred = physical.new_tensor([[[1., 5.], [2., 4.], [3., 3.], [4., 2.], [5., 1.]]])
    mean = physical - pred[0]
    truth = pred - pred.new_tensor([[[2., -1.], [4., -2.], [1., -3.], [5., -4.], [6., -6.]]])
    pred.requires_grad_()
    loss = _objective(mean, torch.ones_like(mean), predicted_top_k=2, alpha=.3, beta=.6)
    extra = loss(pred, truth) - (pred - truth).square().mean()
    # True sites are k0 and k1. Predicted selections are k0/k1/k2 and k1/k4.
    expected = .3 * 1.5 + .6 * ((1.5 + 3.5 + .5) / 3 + (1.5 + 5.5) / 2) / 2
    torch.testing.assert_close(extra, pred.new_tensor(expected))
    extra.backward()
    gradient = pred.new_tensor([[[.25, 0.], [.1, -.3], [.1, 0.], [0., 0.], [0., -.15]]])
    torch.testing.assert_close(pred.grad, gradient)


def test_rank_limits_are_per_band_side_and_clip_to_the_number_of_valid_sites():
    values = torch.tensor([[[4., 12., 40.], [3., 13., 30.], [2., 11., 20.], [1., 14., 10.]]])
    mask = torch.ones_like(values, dtype=torch.bool)
    mask[:, :3, 0] = False
    mask[:, :, 2] = False
    sites = sampled_pair_sites(values, 0., torch=torch, top_k=2, valid_mask=mask)
    assert sites[0, :, 0, 0].tolist() == [False, False, False, True]
    assert sites[0, :, 0, 1].tolist() == [True, False, True, False]
    assert sites[0, :, 1, 0].tolist() == [False, True, False, True]
    assert not sites[0, :, 1, 1].any()
    for rank in (4, 7):
        sites = sampled_pair_sites(values, 0., torch=torch, top_k=rank, valid_mask=mask)
        assert torch.equal(sites, mask.unfold(-1, 2, 1))


@pytest.mark.parametrize("options", [{}, {"selection": "random", "random_seed": 2}])
def test_explicit_single_site_preserves_legacy_values_gradients_and_rng(options):
    pred = torch.tensor([[[5., 6.], [5., 7.], [2., 4.], [1., 3.]]], requires_grad=True)
    truth = torch.zeros_like(pred)
    old = _objective(torch.zeros(2), torch.ones(2), **options)
    new = _objective(torch.zeros(2), torch.ones(2), predicted_top_k=1, **options)
    reference, actual = old(pred, truth), new(pred, truth)
    assert torch.equal(reference, actual)
    assert torch.equal(torch.autograd.grad(reference, pred)[0], torch.autograd.grad(actual, pred)[0])
    if old.generator is not None:
        assert torch.equal(old.generator.get_state(), new.generator.get_state())


def test_top_four_random_sites_match_ties_and_short_sides_without_replacement():
    pred = torch.tensor([[[8., 1.], [7., 2.], [6., 3.], [5., 4.], [5., 5.],
                          [3., 6.], [2., 7.], [1., 8.]]], requires_grad=True)
    mask = torch.ones_like(pred, dtype=torch.bool)
    mask[:, -1, 0] = False
    mask[:, 3:, 1] = False
    loss = _objective(torch.zeros(2), torch.ones(2), alpha=0., beta=1., selection="random",
                      predicted_top_k=4, random_seed=47)
    extra = loss(pred, torch.zeros_like(pred), valid_mask=mask) - pred[mask].square().mean()
    extra.backward()
    assert not pred.grad[~mask].any()
    assert pred.grad.count_nonzero(dim=1).tolist() == [[5, 3]]
    torch.testing.assert_close(pred.grad.sum(dim=1), torch.tensor([[.5, .5]]))


def test_random_control_matches_each_plateau_size_and_has_a_replayable_private_rng():
    truth = torch.zeros(1, 8, 2)
    pred = torch.tensor([[[8., 2.], [7., 3.], [8., 2.], [5., 2.], [2., 4.],
                          [2., 3.], [3., 8.], [1., 5.]]], requires_grad=True)
    start = torch.get_rng_state()
    kwargs = dict(alpha=0., beta=1., selection="random", random_seed=41000)

    def gradient(loss):
        extra = loss(pred, truth) - (pred - truth).square().mean()
        return torch.autograd.grad(extra, pred)[0]

    loss = _objective(torch.zeros(2), torch.ones(2), **kwargs)
    first = gradient(loss)
    state = loss.generator.get_state()
    next_gradient = gradient(loss)
    assert not torch.equal(first, next_gradient)
    assert first.count_nonzero(dim=1).tolist() == [[2, 3]]
    torch.testing.assert_close(first.sum(dim=1), torch.tensor([[0.5, 0.5]]))
    replay = _objective(torch.zeros(2), torch.ones(2), **kwargs)
    assert torch.equal(first, gradient(replay))
    replay.generator.set_state(state)
    assert torch.equal(next_gradient, gradient(replay))
    assert torch.equal(start, torch.get_rng_state())


@pytest.mark.parametrize("options", [
    {}, {"selection": "random", "random_seed": 2}, {"predicted_top_k": 4},
    {"predicted_top_k": 4, "selection": "random", "random_seed": 2},
])
def test_missing_labels_have_no_gradient_and_empty_cells_are_excluded(options):
    joint = _objective(torch.zeros(3), torch.ones(3), alpha=0.5, beta=0.5, **options)
    valid = torch.tensor([[[True, True, False], [False, False, False]],
                          [[True, True, True], [True, True, True]],
                          [[False, False, False], [False, False, False]]])
    truth = torch.zeros(3, 2, 3).masked_fill(~valid, torch.nan)
    prediction = torch.ones_like(truth)
    prediction[1] = 2.
    prediction.masked_fill_(~valid, torch.nan).requires_grad_()
    loss = joint(prediction, truth, valid_mask=valid)
    # Per-cell MSE mean = (1+4)/2, and mean of the two side penalties = (.5+1.5)/2.
    torch.testing.assert_close(loss, torch.tensor(3.5))
    loss.backward()
    assert prediction.grad.isfinite().all() and not prediction.grad[~valid].any()
    empty = joint(prediction, truth, valid_mask=torch.zeros_like(valid))
    assert empty.item() == 0 and not torch.autograd.grad(empty, prediction)[0].any()


@pytest.mark.parametrize("options", [
    {"alpha": -1}, {"beta": float("nan")}, {"tolerance": float("inf")},
    {"selection": "random"}, {"selection": "rank"}, {"random_seed": 1},
    {"selection": "random", "random_seed": -1}, {"extra": 1},
])
def test_invalid_config_fails_before_training(options):
    with pytest.raises(ValueError):
        _objective(torch.zeros(2), torch.ones(2), **options)


@pytest.mark.parametrize("rank", [True, False, 0, -1, 1.0, "4", None])
def test_predicted_top_k_requires_a_positive_integer(rank):
    with pytest.raises(ValueError, match="predicted_top_k"):
        _objective(torch.zeros(2), torch.ones(2), predicted_top_k=rank)


def test_relative_extrema_tied_anchors_and_competing_site_gradient():
    # Lower true peaks tie at 0,1. Predicted peak moves to 2. Upper minimum stays at 0.
    mean = torch.tensor([[1., 2.], [1., 3.], [.9, 4.]])
    std = torch.tensor([[1., 3.], [1., 3.], [1., 3.]])
    pred = torch.tensor([[[.1, 0.], [-.1, 0.], [.4, 0.]]], requires_grad=True)
    loss = _objective(mean, std, name="relative_extrema_v1", alpha=0, beta=1)
    extra = loss(pred, torch.zeros_like(pred)) - pred.square().mean()
    # Pair scale 2, centered residual 0.4 / 2, quadratic smooth L1 averaged over two sides.
    assert extra.item() == pytest.approx(.01, abs=1e-7)
    grad = torch.autograd.grad(extra, pred)[0]
    torch.testing.assert_close(grad[0, :, 0], torch.tensor([-.025, -.025, .05]))
    torch.testing.assert_close(grad[0, :, 1], torch.zeros(3))


def test_relative_extrema_constant_physical_offset_and_missing_labels():
    std = torch.tensor([[1., 2.], [2., 1.], [4., 4.]])
    target = torch.zeros(1, 3, 2)
    pred = (std.reciprocal()[None]).requires_grad_()
    loss = _objective(std, std, name="relative_extrema_v1", alpha=0, beta=1, predicted_top_k=2)
    torch.testing.assert_close(loss(pred, target), pred.square().mean())
    mask = torch.ones_like(pred, dtype=torch.bool)
    mask[:, -1] = False
    target[~mask] = float("nan")
    value = loss(pred, target, valid_mask=mask)
    torch.testing.assert_close(value, pred[mask].square().mean())
    value.backward()
    assert pred.grad.isfinite().all() and not pred.grad[~mask].any()
    with pytest.raises(ValueError, match="predicted sites"):
        _objective(std, std, name="relative_extrema_v1", selection="random", random_seed=0)


@pytest.mark.parametrize("component", ["spacing", "shape"])
def test_gap_component_physical_offsets_and_mask(component):
    std = torch.tensor([[1., 3.], [3., 1.]])
    truth = torch.zeros(1, 2, 2)
    options = dict(name="relative_extrema_v1", alpha=0, beta=0, component=component)
    loss = _objective(std * 0, std, **options, component_weight=1.)
    # Lower mean shift .2 and peak excursion .4, upper band unchanged. Pair scale 2.
    x = (torch.tensor([[[.6, 0.], [-.2, 0.]]]) / std).requires_grad_()
    extra = loss(x, truth) - x.square().mean()
    assert extra.item() == pytest.approx(.005 if component == "spacing" else .02, abs=1e-7)
    grad, = torch.autograd.grad(extra, x)
    assert grad.isfinite().all() and grad.abs().sum() > 0
    mask = torch.ones_like(x, dtype=torch.bool)
    mask[:, 0, 0] = False
    torch.testing.assert_close(loss(x, truth.masked_fill(~mask, torch.nan), valid_mask=mask),
                               x[mask].square().mean())
    with pytest.raises(ValueError, match="component_weight"):
        _objective(std * 0, std, **options, component_weight=-1.)


@pytest.mark.parametrize("factor", [1, 2, 4])
def test_shape_weight_normalizes_true_openings_within_pairs(factor):
    # Pair 1 opens only in cell 0. Pair 2 is closed in both. Zero is closed.
    y = torch.tensor([[[0., 1., 1.], [0., 1., 1.]], [[0., 0., 0.], [0., 0., 0.]]])
    x = y.clone()
    x[:, 0, 0] += torch.tensor([.8, .4])
    x[:, 0, 2] -= torch.tensor([.2, .6])
    x.requires_grad_()
    obj = _objective(torch.zeros(3), torch.ones(3), name="relative_extrema_v1",
                     component="shape", component_weight=1., shape_open_weight=factor,
                     alpha=0, beta=0)
    extra = obj(x, y) - (x-y).square().mean()
    expected = ((factor * .4**2 + .2**2) / (factor+1) + (.1**2 + .3**2)/2) / 4
    assert extra.item() == pytest.approx(expected, abs=1e-7)
    grad, = torch.autograd.grad(extra, x)
    assert grad[0, 0, 0].item() == pytest.approx(.4 * factor / (factor+1) / 4)
    mask = torch.ones_like(y, dtype=torch.bool)
    mask[:, 1, 2] = False
    mask[1, 1, 0] = False
    result = obj(x, y.masked_fill(~mask, torch.nan), valid_mask=mask)
    base = torch.stack([(xi-yi)[mi].square().mean() for xi, yi, mi in zip(x, y, mask)]).mean()
    assert (result - base).item() == pytest.approx(.08, abs=1e-7)
    result.backward()
    assert x.grad.isfinite().all() and not x.grad[~mask].any()


@pytest.mark.parametrize("factor", [0, .5, True, float("inf"), float("nan")])
def test_invalid_shape_weight(factor):
    with pytest.raises(ValueError, match="shape_open_weight"):
        _objective(torch.zeros(2), torch.ones(2), name="relative_extrema_v1",
                   component="shape", component_weight=.05, shape_open_weight=factor)

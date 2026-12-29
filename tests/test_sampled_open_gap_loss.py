"""Checks for the independent sampled-gap sign objective and its width-loss control."""

import math

import pytest

from phc2d.forward.losses.sampled_edges import make_full_cell_loss

torch = pytest.importorskip("torch")

CONFIG = dict(name="sampled_open_bce_v1", open_weight=0.2, temperature=0.0025,
              positive_weight=1.61169)


def _make(mean, std, **options):
    return make_full_cell_loss({**CONFIG, **options}, mean=mean, std=std, torch=torch)


def test_each_ordered_pair_uses_cross_k_physical_sign_and_its_own_scale():
    mean = torch.tensor([[3., 6., 9., 15.], [1., 4., 5., 10.]], dtype=torch.float64)
    std = torch.tensor([[1., 3., 5., 7.], [3., 5., 7., 9.]], dtype=torch.float64)
    physical = torch.tensor([[[4., 5., 9., 13.], [2., 4., 6., 8.]]])
    pred = (physical - mean) / std
    loss = _make(mean, std, temperature=1., positive_weight=2.)
    # True widths are (+1,-1,+1), predicted widths (0,+1,-1), scales (3,5,7).
    wrong = math.log1p(math.e)
    expected = pred.square().mean() + .2 * (2 * math.log(2) / 9 + wrong / 25 + 2 * wrong / 49) / 3
    torch.testing.assert_close(loss(pred, torch.zeros_like(pred)), expected)
    rescaled = _make(8 * mean, 8 * std, temperature=8., positive_weight=2.)
    torch.testing.assert_close(rescaled(pred, torch.zeros_like(pred)), expected)


def test_zero_is_closed_and_open_weight_only_scales_positive_labels():
    pred = torch.tensor([[[2., 4.], [1., 2.]]] * 3, dtype=torch.float64, requires_grad=True)
    target = pred.detach().clone()
    target[:, 1, 1] += torch.tensor([-.001, 0., .001])
    loss = _make(torch.zeros(2).double(), torch.ones(2).double())
    auxiliary = loss(pred, target) - (pred - target).square().mean()
    grad = torch.autograd.grad(auxiliary, pred)[0]
    magnitude = CONFIG["open_weight"] * CONFIG["temperature"] / (2 * len(pred))
    expected = torch.tensor([1., 1., -CONFIG["positive_weight"]], dtype=pred.dtype) * magnitude
    torch.testing.assert_close(grad[:, 1, 1], expected, atol=1e-13, rtol=1e-10)
    torch.testing.assert_close(grad[:, 0, 0], -expected, atol=1e-13, rtol=1e-10)
    assert not grad[:, 0, 1].any() and not grad[:, 1, 0].any()


def test_plateaus_split_gradient_and_a_batch_without_positive_labels_is_finite():
    pred = torch.ones(1, 2, 2, requires_grad=True)
    target = pred.detach().clone()
    score = _make(torch.zeros(2), torch.ones(2))(pred, target)
    score.backward()
    g = CONFIG["open_weight"] * CONFIG["temperature"] / 4
    torch.testing.assert_close(pred.grad, torch.tensor([[[-g, g], [-g, g]]]))


def test_large_opposite_logits_use_stable_bce_and_keep_the_violating_gradient():
    pred = torch.tensor([[[0., 25.]], [[25., 0.]]], requires_grad=True)
    target = pred.detach().flip(0)
    loss = _make(torch.zeros(2), torch.ones(2))(pred, target)
    assert torch.isfinite(loss)
    extra = loss - (pred - target).square().mean()
    extra.backward()
    assert torch.isfinite(pred.grad).all()
    assert pred.grad[0, 0, 1] > 0 and pred.grad[1, 0, 1] < 0


def test_missing_k_excludes_only_incomplete_pairs_and_reduces_equally_by_cell():
    pred = torch.tensor([
        [[0., 1., 4.], [0., 1., 4.]],
        [[1., 5., torch.nan], [1., 5., 9.]],
        [[1., torch.nan, 8.], [1., 2., 8.]],
        [[torch.nan] * 3, [torch.nan] * 3],
    ], requires_grad=True)
    valid = pred.isfinite()
    target = torch.zeros_like(pred).masked_fill(~valid, torch.nan)
    objective = _make(torch.zeros(3), torch.ones(3), temperature=1.)
    actual = objective(pred, target, valid_mask=valid)
    mse = (34 / 6 + 133 / 5 + 134 / 5) / 3
    # Two pairs, one pair, then no complete pairs. True widths are all zero.
    p1, p3, p4 = [math.log1p(math.exp(d)) for d in (1, 3, 4)]
    expected = mse + .2 * ((p1 + p3) / 2 + p4) / 2
    torch.testing.assert_close(actual, torch.tensor(expected))
    actual.backward()
    assert pred.grad.isfinite().all() and not pred.grad[~valid].any()
    empty = objective(pred, target, valid_mask=torch.zeros_like(valid))
    assert empty.item() == 0 and not torch.autograd.grad(empty, pred)[0].any()
    with pytest.raises(ValueError, match="valid_mask"):
        objective(pred, target, valid_mask=valid.float())


def test_empty_batch_is_differentiable_zero():
    pred = torch.empty(0, 3, 2, requires_grad=True)
    score = _make(torch.zeros(2), torch.ones(2))(pred, torch.empty_like(pred))
    score.backward()
    assert score.item() == 0 and pred.grad.shape == pred.shape


def test_zero_weight_and_signed_gap_control_retain_exact_loss_and_gradient():
    mean = torch.tensor([[1., 2., 6.], [2., 2., 5.]])
    std = torch.tensor([[1., 2., 3.], [2., 4., 5.]])
    pred = torch.tensor([[[3., 1., .2], [.1, 1., .5]]], requires_grad=True)
    truth = torch.zeros_like(pred)
    mse = torch.nn.functional.mse_loss(pred, truth)
    disabled = _make(mean, std, open_weight=0)(pred, truth)
    config = dict(name="signed_gap_huber_v1", gap_weight=.1)
    legacy = make_full_cell_loss(config, mean=mean, std=std, torch=torch)(pred, truth)

    def width(tensor):
        physical = tensor * std + mean
        return physical[..., 1:].amin(dim=1) - physical[..., :-1].amax(dim=1)

    scales = std.unfold(-1, 2, 1).mean(dim=(0, 2))
    residual = (width(pred) - width(truth)) / scales
    terms = torch.nn.functional.smooth_l1_loss(residual, torch.zeros_like(residual), reduction="none")
    for actual, expected in ((disabled, mse), (legacy, mse + .1 * terms.mean())):
        assert torch.equal(actual, expected)
        reference = torch.autograd.grad(expected, pred, retain_graph=True)[0]
        assert torch.equal(torch.autograd.grad(actual, pred)[0], reference)


@pytest.mark.parametrize("options", [
    {"open_weight": -1}, {"open_weight": float("nan")}, {"open_weight": False},
    {"temperature": 0.}, {"temperature": float("inf")}, {"temperature": "0.1"},
    {"positive_weight": 0.}, {"positive_weight": -1}, {"positive_weight": float("nan")},
    {"positive_weight": True}, {"gap_weight": 0.1}, {"threshold": 0.001},
])
def test_invalid_options_fail_before_use(options):
    with pytest.raises(ValueError):
        _make(torch.zeros(2), torch.ones(2), **options)


def test_missing_temperature_and_bad_normalizer_are_rejected():
    raw = {key: value for key, value in CONFIG.items() if key != "temperature"}
    with pytest.raises(ValueError, match="temperature"):
        make_full_cell_loss(raw, mean=torch.zeros(2), std=torch.ones(2), torch=torch)
    with pytest.raises(ValueError, match="positive scales"):
        _make(torch.zeros(2), torch.tensor([1., 0.]))

"""Band-local weights must reflect complete true gaps, never predicted gaps."""

import pytest

torch = pytest.importorskip("torch")

from phc2d.forward.losses.sampled_edges import make_full_cell_loss  # noqa: E402


def objective(selection="open", weight=2, bands=4):
    return make_full_cell_loss(
        dict(name="gap_band_weighted_mse_v1", selection=selection,
             positive_weight=weight, narrow_max=.5),
        mean=torch.zeros(bands), std=torch.ones(bands), torch=torch,
    )


def test_open_indirect_pair_weights_only_its_two_bands():
    truth = torch.tensor([[[0., 3., 3., 3.], [2., 4., 3., 3.]]])
    pred = (truth + torch.tensor([1., 2., 3., 4.])).requires_grad_()
    actual = objective()(pred, truth)
    torch.testing.assert_close(actual, torch.tensor((2 + 8 + 9 + 16) / 6))
    actual.backward()
    torch.testing.assert_close(pred.grad[0, 0], torch.tensor([1/3, 2/3, 1/2, 2/3]))


def test_shared_band_is_weighted_once_and_narrow_selection_is_strict():
    truth = torch.tensor([[[0., .4, .8, .8], [0., .4, .8, .8]]])
    pred = truth + torch.tensor([1., 2., 3., 4.])
    torch.testing.assert_close(objective("narrow")(pred, truth), torch.tensor(44/7))
    # Zero gap between the last bands is not selected.
    torch.testing.assert_close(objective("open")(pred, truth), torch.tensor(44/7))


def test_incomplete_pair_mask_empty_and_unit_weight():
    truth = torch.tensor([[[0., 3., 3., 3.], [2., float("nan"), 3., 3.]]])
    mask = truth.isfinite()
    pred = (truth + torch.tensor([1., 2., 3., 4.])).requires_grad_()
    expected = torch.tensor((2 + 4 + 18 + 32) / 7)
    torch.testing.assert_close(objective()(pred, truth, valid_mask=mask), expected)
    actual = objective()(pred, truth, valid_mask=torch.zeros_like(mask))
    assert actual.item() == 0
    assert not torch.autograd.grad(actual, pred)[0].any()
    x = torch.nan_to_num(truth)
    torch.testing.assert_close(objective(weight=1)(x + 1, x), torch.tensor(1.))


def test_narrow_boundary_and_closed_pair_use_truth_not_prediction():
    truth = torch.tensor([[[0., .5, 1.5, 1.5], [0., .5, 1.5, 1.5]]])
    pred = truth + torch.tensor([1., 2., 3., 4.])
    # 0.5 is narrow; the gap of 1.0 is open but not narrow; zero is closed.
    torch.testing.assert_close(objective("narrow")(pred, truth), torch.tensor(35/6))
    torch.testing.assert_close(objective("open")(pred, truth), torch.tensor(44/7))


@pytest.mark.parametrize("selection,weight", [("other", 2), ("open", .5), ("open", float("nan"))])
def test_invalid_options(selection, weight):
    with pytest.raises(ValueError):
        objective(selection, weight)

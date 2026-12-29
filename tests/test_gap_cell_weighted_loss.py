"""Synthetic tests for label-derived training-cell weighting."""

import pytest

torch = pytest.importorskip("torch")

from phc2d.forward.losses.sampled_edges import make_full_cell_loss  # noqa: E402


def objective(selection="open", weight=2):
    return make_full_cell_loss(
        dict(name="gap_cell_weighted_mse_v1", selection=selection,
             positive_weight=weight, narrow_max=.5),
        mean=torch.zeros(2), std=torch.ones(2), torch=torch,
    )


def test_indirect_open_gap_and_zero_boundary_weight_cells():
    # The first cell has an indirect positive gap, the second closes exactly.
    truth = torch.tensor([[[0., 4.], [2., 3.]], [[0., 2.], [2., 3.]]])
    pred = (truth + torch.tensor([1., 2.])[:, None, None]).requires_grad_()
    loss = objective()(pred, truth)
    torch.testing.assert_close(loss, torch.tensor(2.))
    loss.backward()
    torch.testing.assert_close(pred.grad[0], torch.full((2, 2), 1 / 3))
    torch.testing.assert_close(pred.grad[1], torch.full((2, 2), 1 / 3))


def test_narrow_selection_and_incomplete_pair_are_distinct():
    truth = torch.tensor([[[0., 2.4], [2., 4.]], [[0., 4.], [2., 5.]],
                          [[0., 2.4], [2., float("nan")]]])
    mask = truth.isfinite()
    pred = (truth + torch.tensor([1., 2., 3.])[:, None, None]).requires_grad_()
    loss = objective("narrow")(pred, truth, valid_mask=mask)
    torch.testing.assert_close(loss, torch.tensor((2 * 1 + 4 + 9) / 4))
    loss.backward()
    assert pred.grad.isfinite().all()
    assert pred.grad[2, 1, 1] == 0


def test_empty_mask_is_zero_and_unit_weight_matches_standard_mse():
    truth = torch.tensor([[[0., 4.], [2., 3.]], [[0., 2.], [2., 3.]]])
    pred = (truth + torch.tensor([1., 2.])[:, None, None]).requires_grad_()
    actual = objective(weight=1)(pred, truth)
    torch.testing.assert_close(actual, torch.nn.functional.mse_loss(pred, truth))
    empty = objective()(pred, truth, valid_mask=torch.zeros_like(truth, dtype=torch.bool))
    assert empty.item() == 0
    assert not torch.autograd.grad(empty, pred)[0].any()


@pytest.mark.parametrize("selection,weight", [("other", 2), ("open", .5), ("open", float("nan"))])
def test_rejects_invalid_options(selection, weight):
    with pytest.raises(ValueError):
        objective(selection, weight)

import pytest
import torch

from phc2d.forward.losses.true_extrema import true_extremum_loss


def test_true_sites_have_equal_side_mass_and_include_plateaus():
    truth = torch.tensor([[[1., 4.], [1., 3.], [0., 2.]]])
    pred = (truth + 1).requires_grad_()
    loss = true_extremum_loss(pred, truth, lower_band=1, tolerance=1e-6, frequency_scale=1.)
    loss.backward()
    torch.testing.assert_close(pred.grad, torch.tensor([[[.25, 0.], [.25, 0.], [0., .5]]]))
    assert loss.item() == pytest.approx(.5)

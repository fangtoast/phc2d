import numpy as np
import pytest
import torch

from phc2d.models.band.reciprocal_readout import fold_reciprocal_readout_, opposite_wavevector_indices


def test_fold_respects_physical_units_and_reciprocal_lattice_boundaries():
    k = [[0.25, 0], [-0.25, 0], [0.5, 0]]
    p = opposite_wavevector_indices(k)
    np.testing.assert_array_equal(p, [1, 0, 2])
    linear = torch.nn.Linear(4, 6, dtype=torch.float64)
    mu = torch.tensor([[1., 2.], [2., 3.], [5., 7.]])
    sigma = torch.tensor([[0.5, 0.3], [1.5, 0.2], [2., 0.7]])
    x = torch.randn(3, 4, dtype=torch.float64)
    base = linear(x).reshape(-1, 3, 2) * sigma + mu
    fold_reciprocal_readout_(linear, mu, sigma, p)
    physical = linear(x).reshape(-1, 3, 2) * sigma + mu
    torch.testing.assert_close(physical, (base + base[:, p]) / 2)
    torch.testing.assert_close(physical[:, 2], base[:, 2])


@pytest.mark.parametrize("points", [[[0, 0], [1, 0]], [[0.2, 0]]])
def test_pairing_rejects_duplicate_or_missing_opposites(points):
    with pytest.raises(ValueError, match="unique"):
        opposite_wavevector_indices(points)

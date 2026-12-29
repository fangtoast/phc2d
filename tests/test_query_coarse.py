import numpy as np
import pytest

from phc2d.workflows.physics.query_coarse import coarse_grid


def test_grid_matches_full_cell_reference_order():
    points = coarse_grid()
    assert points.shape == (81, 2)
    np.testing.assert_allclose(points[0], [-4/9, -4/9])
    np.testing.assert_allclose(points[40], [0, 0])
    np.testing.assert_allclose(points[-1], [4/9, 4/9])
    with pytest.raises(ValueError):
        coarse_grid(8)

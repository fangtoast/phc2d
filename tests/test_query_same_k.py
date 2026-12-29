import numpy as np
import pytest

from phc2d.workflows.physics.query_same_k import merge_named_points


def test_same_k_deduplicates_periodic_points_and_preserves_assignments():
    points, mapping = merge_named_points({'one': [[.5, .2], [0, 0]], 'two': [[-.5, .2], [.1, 0]]})
    assert points.shape == (3, 2)
    assert mapping == {'one': [0, 1], 'two': [0, 2]}
    np.testing.assert_allclose(points[0], [-.5, .2])
    with pytest.raises(ValueError):
        merge_named_points({'one': []})

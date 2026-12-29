import numpy as np
import pytest

from phc2d.workflows.physics.query_coarse import coarse_grid
from phc2d.workflows.physics.query_multi_reference import solve_shared_edges


def test_shared_reference_reuses_coarse_and_refines_every_pair():
    calls = []

    def factory(resolution):
        def solve(points):
            calls.append((resolution, len(points)))
            x = np.sum(np.asarray(points) ** 2, axis=1)
            return np.stack([x, .1 + x, .2 + x], axis=1)
        return solve

    k = coarse_grid()
    coarse = factory(64)(k)
    calls.clear()
    result = solve_shared_edges(factory, k, coarse, resolutions=(64, 96), levels=2)
    assert result['edge_traces'].shape == (2, 3, 2, 2)
    assert len(result['convergence']['category']) == 2
    assert all(count > 0 for _, count in calls)
    assert result['point_counts'][0] >= len(k)
    assert [s['resolution'] for s in result['samples']] == [64, 96]
    assert all(len(s['k_points']) == len(s['bands']) for s in result['samples'])
    with pytest.raises(ValueError):
        solve_shared_edges(factory, k, coarse, resolutions=(96, 128), levels=2)
    with pytest.raises(ValueError):
        solve_shared_edges(factory, k + 1e-4, coarse, resolutions=(64, 96), levels=2)

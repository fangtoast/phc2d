import numpy as np

from phc2d.workflows.physics.query_probe_reference import probe_points


def test_probe_roster_is_deterministic_and_keeps_boundary_pairs():
    p, category = probe_points(7, [0, 0], [.1, .2])
    other, other_category = probe_points(7, [0, 0], [.1, .2])
    np.testing.assert_array_equal(p, other)
    np.testing.assert_array_equal(category, other_category)
    assert len(p) == 95
    boundary = p[category == 'boundary']
    np.testing.assert_allclose(boundary[:2], [[.5, .17], [-.5, .17]])

import numpy as np

from phc2d.workflows.physics.query_mpb_supervision import labels_from_stencil, stencil_points


def test_stencil_derivatives_and_degeneracy_mask():
    centers = np.array([[0.499, 0.1], [0.0, 0.0]])
    points = stencil_points(centers, 0.01)
    assert points.shape == (2, 5, 2) and points[0, 1, 0] < -0.49
    f = np.tile(np.arange(1, 12, dtype=float), (2, 5, 1))
    f[:, 1] += 0.02; f[:, 2] -= 0.02
    f[:, 3] += 0.04; f[:, 4] -= 0.04
    f[1, 0, 3] = f[1, 0, 2]
    center, slopes, valid = labels_from_stencil(f, 0.01, 1e-4)
    np.testing.assert_allclose(slopes[0], np.tile([2, 4], (10, 1)))
    assert valid[0].all() and not valid[1, 2].any() and not valid[1, 3].any()
    assert center.shape == (2, 10)

import numpy as np
import pytest

from phc2d.workflows.physics.f_eigen_calibration import calibration_points


def test_central_difference_points_preserve_edges_and_boundary():
    step = 1 / 288
    points = calibration_points([0.1, 0.2], [-0.2, 0.3], step)
    np.testing.assert_allclose(points[:4], [[0.1, 0.2], [-0.2, 0.3], [0.5, 0.25], [-0.5, 0.25]])
    np.testing.assert_allclose(points[6] - points[5], [2 * step, 0])
    np.testing.assert_allclose(points[8] - points[7], [0, 2 * step])
    np.testing.assert_allclose(points[9], -points[4])
    np.testing.assert_allclose(points[11] - points[10], [step, 0])
    np.testing.assert_allclose(points[13] - points[12], [0, step])


def test_invalid_step_rejected():
    with pytest.raises(ValueError):
        calibration_points([0, 0], [0, 0], 0)

"""Frozen correction heads keep split identity and the sign of closed gaps."""

import numpy as np
import pytest

from phc2d.forward.evaluation.edge_calibration import fit_edge_correction


def test_paired_offsets_and_closed_gaps():
    pred = np.array([[0.7, 0.4], [0.8, 0.8], [0.6, 0.9]])
    truth = pred + [0.02, -0.04]
    new_pool = np.array([[0.71, 0.41], [0.55, 0.8]])
    for method in ("identity", "median_offset", "affine_residual"):
        head = fit_edge_correction(pred, truth, method=method, ridge_strength=0.1)
        expected = new_pool if method == "identity" else new_pool + [0.02, -0.04]
        np.testing.assert_allclose(head.predict(new_pool), expected)
        assert head.predict(new_pool)[0, 0] > head.predict(new_pool)[0, 1]


def test_ridge_corrects_cross_edge_dependence_with_constant_column():
    x = np.array([[0.6, 0.5], [0.7, 0.5], [0.8, 0.5]])
    truth = x.copy()
    truth[:, 1] += 0.2 * (x[:, 0] - 0.7)
    calibrated = fit_edge_correction(x, truth, method="affine_residual", ridge_strength=0.1)
    assert 0.51 < calibrated.predict([[0.8, 0.5]])[0, 1] < 0.52
    with pytest.raises(ValueError, match="finite"):
        calibrated.predict([[float("nan"), 0]])
    with pytest.raises(ValueError, match="matching"):
        fit_edge_correction(x, truth[:2], method="median_offset", ridge_strength=0.1)

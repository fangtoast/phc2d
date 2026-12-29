import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.device_replay import comparison


def sample():
    x = np.zeros((3, 3, 3, 2))
    x[:, :, 1] = 1
    return x, x.copy(), np.array([0, 1, 1]), np.array([True, True, False])


def test_distinguish_model_and_ensemble_changes():
    left, right, y, valid = sample()
    right[1, 0, 0, 0] = 1.5
    v = comparison(left, right, y, valid, 1e-7)
    assert v["single"] == [[1, 0]]
    assert v["above"] == 1 and not v["passed"] and not v["executed"]


def test_unmatched_and_unassigned_changes():
    left, right, y, valid = sample()
    right[:, 0, 2, 1] = 2
    right[:, 2, 2, 1] = 2
    right[:, 1, 2, 1] = 2
    v = comparison(left, right, y, valid, 1e-7)
    assert v["assigned_changes"] == [1, 2]
    assert v["executed"] == [1]
    assert v["single"] == [[0, 1], [1, 1], [2, 1]]


def test_exact_score_tie_and_threshold():
    left, right, y, valid = sample()
    right[:, 0, 0, 0] = 1e-7
    assert comparison(left, right, y, valid, 1e-7)["passed"]
    left[:, 0, 0, 0] = 1
    right[:, 0, 0, 0] = 1-1e-9
    v = comparison(left, right, y, valid, 1e-7)
    assert not v["passed"] and v["above"] == 0 and v["executed"] == [0]


def test_nonfinite_and_wrong_matching_mask():
    left, right, y, valid = sample()
    with pytest.raises(ValueError):
        comparison(left, right, y, valid.astype(int), 1e-7)
    left[2, 1, 0, 1] = np.nan
    with pytest.raises(ValueError):
        comparison(left, right, y, valid, 1e-7)
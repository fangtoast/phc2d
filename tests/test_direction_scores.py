import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.direction_scores import alternatives, paired


def panel():
    parent = np.tile([.75, .8125], (2, 52, 1))
    children = np.tile([.75, .8125], (2, 4, 8, 1))
    children[:, 0] = [.70, .79]
    children[:, 3] = [.78, .90]
    return parent, children, np.tile([.76, .80], (2, 1)), np.array([True, False])


def test_direction_and_two_frequency_accounting():
    score, picks, cost, add = alternatives(*panel())
    np.testing.assert_array_equal(add, [[True, False]]*2)
    np.testing.assert_array_equal(picks["original"], [[1, 0]]*2)
    np.testing.assert_array_equal(picks["broad"], [[0, 4]]*2)
    np.testing.assert_array_equal(picks["directed"], [[1, 4], [0, 0]])
    np.testing.assert_array_equal(picks["reverse"], [[0, 0], [1, 4]])
    assert cost["directed"]["two_target_points"] == 2*84
    assert cost["original"]["two_target_points"] == 2*68
    assert cost["all_four"]["per_request"] == 84
    assert score.shape == (2, 2, 5)
    np.testing.assert_array_equal(picks["shared"], picks["broad"])
    assert cost["shared"]["two_target_points"] == 2*68
    _, same, charge, _ = alternatives(*panel()[:2], np.full((2, 2), .76), panel()[3])
    np.testing.assert_array_equal(same["shared"], same["directed"])
    assert charge["shared"]["two_target_points"] == 136


def test_parent_tie_and_no_peeking():
    p, c, t, sign = panel()
    c[:] = p[:, None, :8]
    t[:] = .78125
    _, picks, cost, add = alternatives(p, c, t, sign)
    assert add.all() and all((a == 0).all() for a in picks.values())
    assert cost["directed"]["families_over_68"] == 0
    c[0, 2] = np.nan
    with pytest.raises(ValueError):
        alternatives(p, c, t, sign)


def test_paired_draws_never_split_frequencies():
    x = paired(np.array([[1., -1.], [-2., 2.]]), np.array([[0, 0], [1, 1]]))
    assert x["mean"] == 0 and x["interval"] == [0., 0.]
    assert x["better"] == x["worse"] == 2

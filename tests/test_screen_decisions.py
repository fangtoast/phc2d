import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.screen_decisions import changes, decide, observations


def test_eligibility_depends_only_on_visible_parent_and_geometry():
    scores = np.array([[.01, .02, .015], [0., .02, .015], [-.01, -.005, -.009],
                       [.01, .02, .015], [.01, .02, .015]])
    matched = np.array([True, True, True, True, False])
    clean = np.tile([True, False, True], (5, 1))
    clean[3, 0] = False
    def act(rule):
        return decide(scores, clean, matched, rule, .0005)
    np.testing.assert_array_equal(act("screen_positive"), [2, 1, 1, 1, 0])
    np.testing.assert_array_equal(act("screen_all"), [2, 2, 2, 1, 0])
    np.testing.assert_array_equal(act("direct"), [1, 1, 1, 1, 0])
    with pytest.raises(ValueError):
        act("unknown")


def test_gain_threshold_after_eligibility_and_keep_on_ties():
    clean = np.array([[True, False, True], [True]*3])
    scores = np.array([[1., 2., 1.125], [1., 1., 1.]])
    matched = np.ones(2, bool)
    np.testing.assert_array_equal(decide(scores, clean, matched, "combined", .125), [0, 0])
    np.testing.assert_array_equal(decide(scores, clean, matched, "small_gain", .125), [1, 0])
    scores[1, 0] = np.nan
    with pytest.raises(ValueError):
        decide(scores, clean, matched, "direct", .125)


def test_count_both_directions_and_both_sources_of_uncertainty():
    z = dict(status=np.array([["miss", "unresolved"], ["unresolved", "hit"], ["hit", "unresolved"]]),
             converged=np.array([[True, True], [False, True], [True, False]]))
    row = changes(np.zeros(3, int), np.ones(3, int), z)
    assert row["entered"] == [0, 2] and row["left"] == [1]
    assert row["within_error"] == row["nonconverged"] == 1
    assert row["entered_from_hit"] == row["left_to_hit"] == 1


def test_each_row_has_its_own_target():
    x = np.tile([[[.2, .5], [.3, .7]]], (2, 1, 1))
    y = np.tile(x[:, None], (1, 2, 1, 1))
    np.testing.assert_allclose(observations(x, y, np.array([[.4], [.7]])), [[.1]*3, [-.2]*3])

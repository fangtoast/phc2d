import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.measurement_feedback import act, fixed_children, trace


def test_anchors_are_observation_independent_and_unique():
    x = np.array([[-.5, -.5], [-.25, -.25], [0., 0.], [-.5, 0.], [0., -.5], [0., .125]])
    loc = fixed_children(x, 5)
    np.testing.assert_array_equal(loc, [0, 2, 3, 4, 1])
    with pytest.raises(ValueError):
        fixed_children(x[1:], 5)


def test_no_feedback_trace_does_not_read_frequencies():
    class Fixed:
        fixed = {"historical":np.array([1, 2, 0])}
        reps = np.array([3, 5, 7])
    result = trace({"adaptive":Fixed()}, "historical", np.full((2, 8, 2), np.nan))
    np.testing.assert_array_equal(result, [[5, 7, 3], [5, 7, 3]])


def test_decision_cannot_see_unmeasured_child_frequencies():
    cfg = dict(parents=["kernel"], child_rules=["fixed"], decision="screen_positive")
    q = {"parent/kernel": np.array([[[.4, .6]]]), "points/kernel/fixed":np.array([[1]]),
         "targets":np.array([[.5]]), "matched":np.ones(1, bool), "clean":np.ones((1, 3), bool)}
    children = np.array([[[[.1, .9], [.2, .8]], [[.3, .5], [.3, .7]]]])
    first = act(q, children, cfg, dict(tolerance=.0005))
    children[:, :, 0] = np.nan
    second = act(q, children, cfg, dict(tolerance=.0005))
    np.testing.assert_array_equal(first["kernel/fixed"], [1])
    np.testing.assert_array_equal(first["kernel/fixed"], second["kernel/fixed"])

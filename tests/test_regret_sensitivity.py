from itertools import product

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.regret_sensitivity import envelope, summarize


def test_shared_action_cancels_before_error_is_added():
    m = np.array([[3., 2., 1.], [1., 2., 3.]])
    e = np.array([[.2, .4, .1], [.2, .3, .4]])
    a = {"a": np.array([0, 0]), "b": np.array([0, 2])}
    delta, radius, active = envelope(m, e, a, {"a": 1, "b": -1})
    np.testing.assert_allclose(delta, [0., 2.])
    np.testing.assert_allclose(radius, [0., .6])
    np.testing.assert_array_equal(active, [False, True])


def test_interaction_matches_all_corners_with_reused_actions():
    rng = np.random.default_rng(7)
    m, e = rng.normal(size=(81, 3)), rng.random((81, 3))
    actions = dict(zip("abcd", np.array(list(product(range(3), repeat=4))).T))
    w = dict(a=1, b=-1, c=-1, d=1)
    d, r, _ = envelope(m, e, actions, w)
    corners = []
    for signs in product((-1, 1), repeat=3):
        t = m + signs * e
        corners.append(sum(w[k]*(t.max(1)-t[np.arange(len(m)), v]) for k, v in actions.items()))
    np.testing.assert_allclose(d-r, np.min(corners, axis=0), atol=1e-14)
    np.testing.assert_allclose(d+r, np.max(corners, axis=0), atol=1e-14)


def test_denominator_includes_unchanged_cases_and_excludes_incomplete():
    stats = summarize(np.array([-1., 0., 10., 1.]), np.array([.25, 0., .2, 1.]),
                      np.array([True, False, True, True]), np.array([0, 0, 1, 1]),
                      np.array([True, True, False, True]), dict(seed=9, draws=200))
    assert stats["nominal"]["delta"] == 0
    assert stats["lower"]["delta"] == pytest.approx(-1.25/3)
    assert (stats["negative"], stats["positive"], stats["ambiguous"], stats["excluded_active"]) == (1, 0, 1, 1)


@pytest.mark.parametrize("error,action,w", [(-.1, 1, -1), (np.nan, 1, -1), (.1, -1, -1), (.1, 1, 1)])
def test_invalid_reference_or_contrast(error, action, w):
    with pytest.raises(ValueError):
        envelope(np.ones((1, 3)), np.full((1, 3), error),
                 {"a": np.array([0]), "b": np.array([action])}, {"a": 1, "b": w})

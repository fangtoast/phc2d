import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.competitive_bounds import margin, race, replay


def inputs():
    parent = np.tile([-1.0, 1.0], (52, 1))
    parent[0, 0] = -0.5
    parent[1, 1] = 0.5
    child = np.tile([-2.0, 2.0], (2, 8, 1))
    return parent, parent[:8], np.ones(2, bool), child


def test_disabled_arms_are_never_read():
    p, a, e, y = inputs()
    y[0] = np.nan
    e[0] = False
    r = replay(p, a, 0.0, e, y, "best")
    assert r["action"] == 2 and r["points"] == 60

    def never(*args):
        raise AssertionError()

    r = race(p, a, 0.0, ~np.ones(2, bool), "single", never)
    assert r["action"] == 0 and r["points"] == 52 and r["trace"] == []


def test_partial_runner_up_dropped_only_if_loses_tie():
    p, a, e, y = inputs()
    r = replay(p, a, 0.0, e, y, "best")
    assert r["points"] == 62 and r["action"] == 1 and len(r["trace"]) == 2
    y[1, :2] = [-3.0, 3.0]
    r = replay(p, a, 0.0, e, y, "best")
    assert r["points"] == 68 and r["action"] == 1 and r["capped"] == 2


def test_more_points_than_parent_only_if_using_different_prefix():
    p, a, e, y = inputs()
    y[:, 1] = [-2.0, 0.0]
    one = replay(p, a, 0.0, e, y, "single")
    two = replay(p, a, 0.0, e, y, "best")
    assert one["action"] == two["action"] == 0
    assert one["points"] == 68 and two["points"] == 56
    assert one["trace"][0][1] == [0]


def test_reject_invalid_probes():
    p, a, e, y = inputs()
    p[34, 0] = 0.0
    with pytest.raises(ValueError, match="extrema"):
        replay(p, a, 0.0, e, y, "best")
    p[34, 0] = -1.0
    y[:, 1] = np.nan
    with pytest.raises(ValueError, match="batch"):
        replay(p, a, 0.0, e, y, "best")


def test_three_rules_against_full_under_ties_and_missing_arms():
    rng = np.random.default_rng(236)
    p, a, e, y = inputs()
    for _ in range(120):
        y[:] = np.sort(rng.integers(-4, 5, y.shape), axis=-1)
        e[:] = rng.random(2) > 0.2
        t = float(rng.choice([-1.0, 0.0, 1.0]))
        full = max([(margin(p, t), 0)] + [(margin(y[i], t), -i - 1) for i in np.flatnonzero(e)])
        costs = {}
        for k in ("best", "parent_stop", "single"):
            r = replay(p, a, t, e, y, k)
            assert (r["value"], -r["action"]) == full
            assert (
                52 + int(e.sum()) + 7 * int(r["action"] > 0) <= r["points"] <= 52 + 8 * int(e.sum())
            )
            costs[k] = r["points"]
        assert costs["best"] <= costs["parent_stop"]

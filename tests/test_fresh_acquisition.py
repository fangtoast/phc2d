"""Controlled visibility of parent and child measurement plans."""
import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.fresh_acquisition import acquire, child_locations


class Adaptive:
    def __init__(self, start):
        self.start = start

    def query(self, arm, observe):
        assert arm == "adaptive"
        base = np.arange(44)
        y = observe(base)
        offset = self.start + int(y[0, 0] > 1)
        ids = np.arange(offset, offset + 24)
        for batch in np.split(ids, 3):
            observe(batch)
        return np.r_[base, ids], None, None


def controls():
    return (Adaptive(44), Adaptive(68), np.r_[:44, 92:116], np.r_[:44, 116:140])


def test_history_and_no_history_share_only_requested_points():
    data = np.arange(282).reshape(141, 2)
    seen = []

    def measure(ids):
        assert not set(ids).intersection(seen)
        seen.extend(ids)
        return data[ids]

    plans, values, rounds = acquire(controls(), measure)
    assert len(seen) == 140
    assert list(map(len, rounds)) == [44, 8, 8, 8, 8, 8, 8, 24, 24]
    for name, ids in plans.items():
        np.testing.assert_array_equal(values[name], data[ids])
    # Changing observations only the history-based rule sees cannot change other arms.
    data[44:68] = -3
    next_plans, changed, _ = acquire(controls(), lambda i: data[i])
    for name in ("kernel", "fixed", "blind"):
        np.testing.assert_array_equal(next_plans[name], plans[name])
        np.testing.assert_array_equal(changed[name], values[name])
    data[0] = 3
    next_plans, _, _ = acquire(controls(), lambda i: data[i])
    assert next_plans["adaptive"][44] == 45 and next_plans["kernel"][44] == 69
    for name in ("fixed", "blind"):
        np.testing.assert_array_equal(next_plans[name], plans[name])


def test_duplicate_and_nonfinite_queries_rejected():
    with pytest.raises(ValueError, match="invalid parent"):
        acquire(controls(), lambda i: np.full((len(i), 2), np.nan))
    active, kernel, blind, fixed = controls()
    blind[-1] = blind[-2]
    with pytest.raises(ValueError, match="invalid query"):
        acquire((active, kernel, blind, fixed), lambda i: np.zeros((len(i), 2)))


def test_unobserved_parent_suffix_cannot_change_child_locations():
    rng = np.random.default_rng(154)
    k = rng.uniform(-.5, .5, (100, 2))
    ids = np.stack([rng.choice(100, 68, replace=False) for _ in range(2)])
    y = rng.uniform(.5, 1, (2, 68, 2))
    budget = dict(parent=52, children=8, anchors=4)
    first = child_locations(k, ids, y, budget)
    y[:, 52:] = np.nan
    ids[:, 52:] = -1
    np.testing.assert_array_equal(first, child_locations(k, ids, y, budget))
    for row, loc in zip(ids, first):
        assert len(set(loc)) == 8 and set(loc) <= set(row[:52])

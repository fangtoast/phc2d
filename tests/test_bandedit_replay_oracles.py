"""NumPy-only replay against synthetic decisions, with no private data."""
from itertools import product

import numpy as np
import pytest

from phc2d.workflows.inverse.bandedit import replay_oracles


def test_closed_bounds_cover_both_edit_orders_and_retention():
    rng = np.random.default_rng(11)
    m, e = rng.normal(size=(100, 3)), rng.random((100, 3))
    top = rng.integers(1, 3, size=len(m))
    act = np.where(rng.random(len(m)) > .5, top, 0)
    m[-1] = 1.
    match = np.arange(len(m)) != len(m) - 1
    r, g, diff, low, high = replay_oracles.oracle(m, e, act, top, match)
    np.testing.assert_allclose(diff, r - g, atol=1e-15)
    for j in range(len(m)):
        values = []
        for d in product((-1, 0, 1), repeat=3):
            x = m[j] + e[j] * d if match[j] else m[j]
            rank = max(x[1:]) if act[j] else x[0]
            values.append(rank - max(x[0], x[top[j]]))
        assert (low[j], high[j]) == (min(values), max(values))


def test_switches_count_worsening_and_exclude_incomplete():
    m = np.array([[0., 4., 2.], [1., 0., 2.], [5., 1., 0.], [2., 7., 1.], [2., 2., 2.]])
    ok = np.array([True, True, True, False, True])
    match = np.array([True, True, True, True, False])
    summary = replay_oracles.switches(m, np.ones_like(m), np.array([1, 0, 1, 0, 0]),
                                 np.array([2, 2, 0, 1, 2]), ok, match,
                                 replay_oracles.intervals(np.array([0, 0, 1, 1, 1]), ok))
    assert summary["excluded_changes"] == summary["swap_worse"] == 1
    assert summary["start_count"] == summary["stop_count"] == summary["swap_count"] == 1
    assert summary["net"] == .75 and summary["delta"] == -1.75
    assert summary["stress_lo"] == -3.5 and summary["stress_hi"] == .5


def test_other_core_refused_before_reading_arrays(tmp_path):
    path = tmp_path / "example.zip"
    path.write_bytes(b"unexpected")
    out = tmp_path / "results"
    with pytest.raises(ValueError, match="core ZIP"):
        replay_oracles.run(path, out)
    assert not out.exists()

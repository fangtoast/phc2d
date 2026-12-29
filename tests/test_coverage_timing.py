import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.coverage_timing import branch, roster


def test_unique_offsets_and_balanced_permutations():
    groups = {(i, "gen", .76):dict(enumerate(range(40))) for i in range(12)}
    rows = roster(groups, range(16), ["both8", "broad16", "broad8"], 3, 2)
    assert len(set(r["noise"] for r in rows)) == 24
    assert min(r["noise"] for r in rows) >= 16
    orders = [tuple(r["order"]) for r in rows]
    assert len(set(orders)) == 6 and all(orders.count(o) == 4 for o in orders)
    with pytest.raises(ValueError):
        roster(groups, range(17), ["both8", "broad16", "broad8"], 3, 2)


@pytest.mark.parametrize("counts,expected", [([8, 8], 1), ([0, 8], 2), ([0, 16], 0)])
def test_worker_balance_and_last_point(counts, expected):
    from concurrent.futures import Future
    jobs = []
    class Pool:
        def submit(self, fn, cell, k, resolution):
            jobs.append(len(k))
            y = np.zeros((len(k), 10))
            y[:, 7:9] = [.25, .75]
            y[k[:, 0] == 15, 7] = .5
            future = Future()
            future.set_result((y, 1., None))
            return future
    x = dict(k=np.column_stack([np.arange(16), np.zeros(16)]), cells=[0, 1], target=.5,
             reference=np.zeros((2, 16, 2)), parent=np.array([[.375, .625]]))
    s, y = branch(x, counts, Pool(), 128)
    assert jobs == [sum(counts)//4]*4
    assert s["action"] == expected and s["cpu"] == 4
    np.testing.assert_array_equal(np.isfinite(y[:, :, 0]).sum(1), counts)

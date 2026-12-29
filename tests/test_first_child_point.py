import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.first_child_point import measure, orders


def panel(n):
    plan = np.tile(np.arange(52), (n, 1))
    parent = np.zeros((n, 52, 2))
    parent[..., 1] = 1.
    parent[:, 0, 0] = .25
    parent[:, 1, 1] = .625
    return dict(plan=plan, parent=parent, targets=np.full((n, 1), .5), points=plan[:, :8],
                add=np.arange(n) % 2 == 0)


def test_priority_uses_actual_extrema_including_shared_location():
    x = panel(3)
    x["parent"][2, 0, 1] = .6
    order = orders(x["plan"], x["parent"], x["targets"], x["points"], x["add"])
    np.testing.assert_array_equal(order["direction"][:, 0], [1, 0, 0])
    np.testing.assert_array_equal(order["limiting"][:, 0], [1, 1, 0])
    np.testing.assert_array_equal(order["reverse"][:, 0], [0, 1, 0])
    with pytest.raises(ValueError, match="extrema"):
        orders(x["plan"], x["parent"], x["targets"], x["plan"][:, 2:10], x["add"])


def test_tie_stops_and_both_screen_and_unmatched_skip_fetches():
    x = panel(3)
    x.update(clean=np.array([[True, True, True], [True, False, False], [False, True, True]]),
             matched=np.array([True, True, False]))
    def read(r, j, k):
        assert (r == 0).all()
        if k.shape[1] == 1:
            return np.array([[[.25, .625]], [[.25, .75]]])
        assert j.tolist() == [1]
        return np.broadcast_to([.25, .75], (*k.shape, 2))
    a, n, t = measure(x, x["points"], [1, 8], read)
    np.testing.assert_array_equal(a, [2, 0, 0])
    np.testing.assert_array_equal(n, [[1, 8], [0, 0], [0, 0]])
    np.testing.assert_array_equal(t, [2, 0, 0])


def test_permutation_exactness_even_without_monotone_frequency_response():
    rng = np.random.default_rng(11)
    x = panel(200)
    x.update(clean=np.ones((200, 3), bool), matched=np.ones(200, bool))
    values = np.stack([rng.uniform(.05, .41, (200, 2, 8)), rng.uniform(.61, .95, (200, 2, 8))], -1)
    def read(i, j, s):
        return values[i[:, None], j[:, None], s]
    full = measure(x, x["points"], [8], read)[0]
    assert set(full.tolist()) == {0, 1, 2}
    for schedule in [[1, 8], [2, 8], list(range(1, 9))]:
        order = np.array([rng.permutation(8) for _ in range(200)])
        np.testing.assert_array_equal(measure(x, order, schedule, read)[0], full)
    with pytest.raises(ValueError, match="eight"):
        measure(x, x["points"], [1, 7], read)

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.query_allocation import policy, positions


def panel():
    rng = np.random.default_rng(853)
    grid = rng.random((60, 2))
    points = np.tile(np.arange(60), (3, 1))
    values = rng.random((3, 60, 2))
    return grid, points, values


def test_fewer_parent_locations_exclude_later_values():
    grid, ids, v = panel()
    expected = positions(grid, ids, v, (44, 44, 12), 68)
    v[:, 44:] = np.nan
    np.testing.assert_array_equal(expected[:, :8], positions(grid, ids, v, (52, 44, 8), 68))
    assert (expected < 44).all()


def test_four_anchors_alone():
    grid, ids, v = panel()
    short = positions(grid, ids, v, (52, 52, 4), 68)
    np.testing.assert_array_equal(short, positions(grid, ids, v, (52, 52, 8), 68)[:, :4])
    np.testing.assert_array_equal(short[:, 0], v[:, :52, 0].argmax(1))


@pytest.mark.parametrize("arm", [(44, 52, 12), (52, 44, 12), (60, 60, 5), (44, 44, 3)])
def test_budget_includes_both_uses_of_parent(arm):
    with pytest.raises(ValueError):
        positions(*panel(), arm, 68)


def test_screen_and_no_match():
    parent = np.array([[[.4, .6]], [[.6, .7]], [[.4, .6]]])
    child = np.tile([[[[.2, .8]], [[.3, .7]]]], (3, 1, 1, 1))
    clean = np.tile([True, False, True], (3, 1))
    choice, active = policy(parent, child, clean, np.array([True, True, False]),
                            np.full((3, 1), .5), "screen_positive")
    np.testing.assert_array_equal(choice, [2, 1, 0])
    np.testing.assert_array_equal(active, [[False, True], [True, True], [False, False]])


def test_ties_keep_original():
    x = np.array([[[.4, .6]]])
    a, _ = policy(x, np.tile(x[:, None], (1, 2, 1, 1)), np.ones((1, 3), bool),
                  np.ones(1, bool), np.array([[.5]]), "screen_positive")
    assert a[0] == 0
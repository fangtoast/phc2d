"""Nested Bloch sampling and ranking diagnostics on synthetic observations."""
import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.edit_peak_trace import counts, nearest, trace


def test_reciprocal_period_and_time_reversal():
    assert nearest([.4, -.5], np.array([[-.4, -.5]])) == pytest.approx(0.)
    assert nearest([.49, .2], np.array([[-.49, .2]])) == pytest.approx(.02)


def test_repeats_are_distinct_from_refinement():
    k = np.array([[.1, 0], [.2, 0], [.1, 0], [.3, 0], [.35, 0]])
    y = np.array([[.75, .9], [.68, .98], [.67, .9], [.72, .98], [.76, .95]])
    out, aligned = trace(k, y, k[[0, 1, 3]], [0, 1], [0], .74)
    np.testing.assert_array_equal(aligned, y[[2, 1, 3]])
    assert out["eight"] == pytest.approx(.07)
    assert out["parent52"] == pytest.approx(.06)
    assert out["common"] == pytest.approx(.02)
    assert out["all_common"] == pytest.approx(-.01)
    assert out["refined"] == pytest.approx(-.02)
    assert out["band"] == 8 and out["dist_common"] == pytest.approx(.05)
    with pytest.raises(ValueError, match="non-nested"):
        trace(k, y, k[[0, 1, 3]], [0, 1], [2], .74)


def test_nearest_of_tied_upper_edges():
    k = np.array([[.2, .1], [.25, 0], [.3, 0]])
    y = np.array([[.50, .77], [.51, .82], [.52, .77]])
    out, _ = trace(k, y, k, [1, 2], [2], .8)
    assert out["band"] == 9 and out["ties"] == 2 and out["dist_eight"] == 0


def test_new_errors_are_not_hidden_by_net_change():
    report = counts([dict(eight=1, parent52=1, common=2, all_common=2, refined=2),
                     dict(eight=1, parent52=1, common=2, all_common=2, refined=1)])
    assert report["steps"]["common"] == dict(wrong=1, introduced=1, corrected=1)

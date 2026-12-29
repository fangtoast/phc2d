import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.child_measurements import (
    acquire, margins, positions, reorder,
)


def test_stable_alternation_skips_peaks_shared_by_both_bands():
    v = np.array([[[3., 4.], [2., 5.], [2., 6.], [1., 6.]]])
    np.testing.assert_array_equal(positions(v, 4), [[0, 1, 2, 3]])
    with pytest.raises(ValueError):
        positions(v, 5)


def test_only_selected_children_are_visible():
    rng = np.random.default_rng(7)
    omega = rng.normal(size=(3, 3, 40, 2))
    plan = np.stack([rng.permutation(40)[:15] for _ in range(3)])
    values = omega[np.arange(3)[:, None], 0, plan]
    idx, obs = acquire(plan, values, omega, 8)
    short, _ = acquire(plan, values, omega, 2)
    np.testing.assert_array_equal(idx[:, :2], short)
    for i in range(3):
        omega[i, 1:, np.setdiff1d(np.arange(40), idx[i])] = np.nan
    np.testing.assert_array_equal(acquire(plan, values, omega, 8)[1], obs)
    assert np.isfinite(margins(obs, np.array([.76, .8]))).all()


def test_reorder_protects_keep_and_exact_ties():
    a = np.array([[[0, 1], [2, 1]], [[2, 1], [1, 2]]])
    v = np.array([[[0, 0], [1, 2], [0, 3]], [[0, 0], [1, 1], [1, 2]]])
    np.testing.assert_array_equal(reorder(a, v), [[[0, 2], [2, 2]], [[1, 2], [1, 2]]])


def test_margins_are_signed_and_take_both_edges():
    v = np.array([[[[.72, .80], [.75, .78]]]])
    np.testing.assert_allclose(margins(v, np.array([.76, .8])), [[[.01, -.02]]])
    with pytest.raises(ValueError):
        margins(v*np.nan, np.array([.76, .8]))

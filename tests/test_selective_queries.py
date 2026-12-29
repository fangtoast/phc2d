import itertools

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.selective_queries import (
    evaluate, gates, matched_expectation,
)


def test_distinct_triggers_use_shared_targets_and_only_current_ensemble():
    now = np.zeros((2, 3, 3, 2))
    now[:, :, 0] = 1
    now[0, 0, 1, 1] = .875
    early = now.copy()
    early[1, 1, 2, 0] = 2
    values = np.zeros((3, 52, 2))
    values[2, 51, 1] = -.2
    values[1, 51, 0] = .125
    result = gates(early, now, values, .125)
    np.testing.assert_array_equal(result["close"], [[1, 0, 0], [0, 0, 0]])
    np.testing.assert_array_equal(result["flip"], [[0, 0, 0], [0, 1, 0]])
    np.testing.assert_array_equal(result["edge"], [[0, 0, 1], [0, 0, 1]])
    with pytest.raises(ValueError):
        gates(early, now, np.zeros((3, 68, 2)), .125)
    now[0, 0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        gates(early, now, values, .125)


def test_matched_random_average_includes_unknown_parent_in_cost():
    low = np.arange(6).reshape(1, 3, 2)
    high = 6-low
    gate = np.array([[True, True, False, False]])
    expected = []
    for pair in itertools.combinations(range(4), 2):
        flag = np.isin(np.arange(3), pair)
        expected.append(np.where(flag[None, :, None], high, low))
    np.testing.assert_allclose(matched_expectation(low, high, gate), np.mean(expected, axis=0))


def test_unresolved_rows_do_not_enter_outcome_denominator():
    act = np.array([[[0, 0], [1, 1]], [[0, 1], [1, 1]]])
    ref = np.zeros_like(act)
    truth = np.array([[[1., -1.], [-1., 1.], [-1., -1.]]])
    for eps in (None, np.zeros((2, 3))):
        row, loss = evaluate(act, ref, truth, np.array([True, False]), eps)
        assert row["decisions"] == 4 and row["mismatches"] == 1
        assert row["regret"] == .5 and loss.shape == (2, 1, 2)
        if eps is not None:
            assert row["retained"] == [1, 1] and row["repaired"] == [0, 1]

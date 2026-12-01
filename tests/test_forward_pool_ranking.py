import numpy as np
import pytest

from phc2d.forward.evaluation.pool_ranking import evaluate_margin_ranking


def test_frozen_pool_ties_use_ids_and_undetermined_are_reported():
    result = evaluate_margin_ranking([12, 2, 21, 5], [2., 2., 1., 2.],
                                     np.array([True, True, False, False]),
                                     np.array([True, False, False, False]),
                                     np.array([True, True, False, False]), budget=2)
    assert result["selected_ids"] == [2, 5]
    assert result["coarse_recall"] == .5
    assert result["coarse_precision"] == .5
    assert result["dense_examined"] == 1
    assert result["dense_hit_bounds"] == [0, 1]


def test_unverified_positive_is_rejected():
    with pytest.raises(ValueError, match="reviewed"):
        evaluate_margin_ranking([9], [1.], [False], [True], [False], budget=1)


@pytest.mark.parametrize("budget", [True, 1.5])
def test_budget_counts_whole_candidates(budget):
    with pytest.raises(ValueError, match="budget"):
        evaluate_margin_ranking([2, 4], [.1, .2], [False, False], [False, False],
                                [False, False], budget=budget)

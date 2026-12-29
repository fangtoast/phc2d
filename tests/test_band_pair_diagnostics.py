"""Sampled band decisions, attribution, and undefined denominators."""

import json

import numpy as np
import pytest

from phc2d.forward.evaluation.band_pair_diagnostics import evaluate_band_pairs
from phc2d.physics.bandgaps import enumerate_adjacent_gaps


def test_indirect_gap_and_two_mutually_exclusive_sources_of_misses():
    # The true lower peak is at k1 and the upper valley at k0.  The second
    # prediction closes the gap at an entirely new lower peak, k2.
    truth = np.repeat([[[1, 4], [3, 6], [2, 5]]], 3, axis=0)
    pred = truth.copy()
    pred[0, 1, 0] = 4
    pred[1, 2, 0] = 4
    pred[2, :, :] += 1
    s, a = evaluate_band_pairs(truth, pred, target_pair=1, target_frequency=3.5)
    assert s["micro"]["fn"] == 2
    assert s["micro"]["fn_at_true"] == s["micro"]["fn_after_search"] == 1
    assert s["micro"]["tp"] == 1
    assert s["micro"]["recall"] == pytest.approx(1 / 3)
    assert s["micro"]["fpr"] is None
    assert s["micro"]["center_mae"] == pytest.approx(2 / 3)
    assert s["micro"]["gap_mae"] == pytest.approx(2 / 3)
    assert s["coverage"]["fn"] == 3
    assert s["coverage"]["margin_mae"] == 1
    np.testing.assert_array_equal(a["fn_at_true"].ravel(), [True, False, False])
    np.testing.assert_array_equal(a["fn_after_search"].ravel(), [False, True, False])
    np.testing.assert_array_equal(a["gap_at_true"].ravel(), [0, 1, 1])
    np.testing.assert_array_equal(a["pred_lower_k"].ravel(), [1, 2, 1])
    for index, row in enumerate(pred):
        (gap,) = enumerate_adjacent_gaps(row)
        assert a["pred_gap"][index, 0] == gap.signed_width
        assert a["pred_upper_k"][index, 0] == gap.upper_edge_k_index


def test_exact_and_near_ties_preserve_first_index_and_report_sensitivity():
    truth = np.array([[[2, 3], [2, 6]], [[2, 3], [2 - 5e-7, 6]]])
    pred = np.array([[[2, 3], [4, 6]], [[2, 3], [4, 6]]])
    s, a = evaluate_band_pairs(truth, pred, target_pair=1, plateau_tolerance=0)
    np.testing.assert_array_equal(a["true_lower_k"], [[0], [0]])
    assert s["micro"]["fn_after_search"] == 2
    assert s["micro"]["fn_plateau_sensitive"] == 1
    s, _ = evaluate_band_pairs(truth, pred, target_pair=1)
    assert s["micro"]["fn_plateau_sensitive"] == 2


def test_zero_touch_and_negative_width_are_closed_and_edge_contact_is_not_coverage():
    truth = np.array([[[0, 1], [1, 2]], [[0, 1], [2, 3]], [[0, 2], [1, 3]]])
    pred = truth.copy()
    pred[0, 0, 1] = 2
    s, a = evaluate_band_pairs(truth, pred, target_pair=1, target_frequency=1.0)
    np.testing.assert_array_equal(a["true_gap"].ravel(), [0, -1, 1])
    assert s["micro"]["fp"] == 1
    assert s["micro"]["fpr"] == 0.5
    assert s["micro"]["precision"] == 0.5
    assert s["micro"]["accuracy"] == pytest.approx(2 / 3)
    assert s["micro"]["f1"] == pytest.approx(2 / 3)
    assert s["closed_distance_bins"]["[0,0.005]"]["fp"] == 1
    assert s["coverage"]["positives"] == 0
    assert s["coverage"]["recall"] is s["coverage"]["precision"] is None
    # Two tied scores of 1 have to be accepted or rejected together.
    np.testing.assert_allclose(a["pr_B1-B2"], [[1, 0.5, 1], [-1, 1 / 3, 1]])
    assert s["per_pair"]["B1-B2"]["average_precision"] == 0.5


def test_missing_frequency_removes_both_neighboring_pairs_but_keeps_point_errors():
    y = np.array([[[0, np.nan, 4, 7], [0, 3, 5, 8]]])
    x = np.array([[[0.1, np.nan, 4, 7], [0, 3, 5, 8]]])
    s, a = evaluate_band_pairs(y, x, target_pair=2, valid_mask=np.isfinite(y))
    assert s["coverage"]["valid"] == 0 and s["coverage"]["margin_mae"] is None
    assert s["macro"] == {"pairs_with_positives": 1, "recall": 1.0}
    assert s["spectrum"]["valid"] == 7
    assert s["spectrum"]["zero_frequency_mae"] == pytest.approx(0.05)
    assert s["spectrum"]["mre_b2_last_pct"] == 0
    assert s["spectrum"]["mse"] == pytest.approx(0.01 / 7)
    np.testing.assert_array_equal(a["valid"], [[False, False, True]])
    np.testing.assert_array_equal(a["true_lower_k"], [[-1, -1, 1]])
    assert np.isnan(a["true_gap"][0, :2]).all()
    assert s["per_pair"]["B2-B3"]["recall"] is None
    assert s["per_pair"]["B2-B3"]["average_precision"] is None
    json.dumps(s, allow_nan=False)
    with pytest.raises(ValueError, match="finite"):
        evaluate_band_pairs(y, x, target_pair=1)


def test_pair_validity_and_empty_support_are_explicit():
    y = np.array([[[0, 0.005, 0.015, 0.025]]])
    pairs = np.array([[True, True, False]])
    s, _ = evaluate_band_pairs(y, y, target_pair=1, valid_mask=pairs)
    assert s["spectrum"]["valid"] == 3
    assert s["width_bins"]["(0,0.005]"]["positives"] == 1
    assert s["width_bins"]["(0.005,0.01]"]["positives"] == 1
    s, _ = evaluate_band_pairs(y, y, target_pair=1, valid_mask=np.zeros_like(pairs))
    assert s["micro"]["valid"] == 0
    assert s["macro"]["recall"] is s["spectrum"]["abs_p95"] is None
    json.dumps(s, allow_nan=False)


@pytest.mark.parametrize("bad", [
    {"target_pair": 0}, {"target_pair": 3}, {"target_pair": False},
    {"plateau_tolerance": -1}, {"target_frequency": np.nan},
    {"valid_mask": np.zeros((1, 2), dtype=int)},
    {"valid_mask": np.zeros((2, 1), dtype=bool)},
])
def test_invalid_contracts_raise(bad):
    y = np.ones((1, 2, 3))
    with pytest.raises(ValueError):
        evaluate_band_pairs(y, y, **{"target_pair": 1, **bad})

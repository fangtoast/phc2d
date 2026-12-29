"""Frozen screening budgets on synthetic signed widths only."""

import json

import numpy as np
import pytest

from phc2d.forward.evaluation.gap_screening import (
    evaluate_screening,
    fit_screening_thresholds,
    screening_contrasts,
)


def test_fit_uses_only_negatives_and_the_reference_keeps_zero_on_every_pair():
    # Negative rows differ between the three pairs, including zero-width contact.
    truth = [[-1, -1, 1], [0, 1, -1], [-2, 0, 0], [-1, -1, -1], [1, 1, 2]]
    scores = {
        "base": [[1, 0, 9], [2, 6, 1], [0, -1, 1], [-1, -1, 2], [9, 9, 9]],
        "D": [[5, -4, 99], [4, 99, 1], [3, -5, 0], [1, -3, 4], [99, 99, 99]],
    }
    fit = fit_screening_thresholds(truth, scores, reference="base")
    thresholds = fit["thresholds"]
    assert thresholds["base"] == [0., 0., 0.]
    # Interior budget 2, zero budget, and full budget with the lowest score at zero.
    below_zero = np.nextafter(0., -np.inf)
    if below_zero == 0.0:  # Solver runtimes can flush subnormals to zero.
        below_zero = -np.finfo(np.float64).tiny
    assert thresholds["D"] == [3., -3., below_zero]
    assert thresholds["D"][-1] < 0
    assert [row["fp_budget"] for row in fit["per_pair"].values()] == [2, 0, 3]
    assert [row["negatives"] for row in fit["per_pair"].values()] == [4, 3, 3]
    assert all(row["arms"]["D"]["matched"] for row in fit["per_pair"].values())
    cuts = json.loads(json.dumps(fit, allow_nan=False))["thresholds"]
    rechecked = evaluate_screening(truth, scores, cuts)
    for arm in scores:
        assert [s["fp"] for s in rechecked[arm]["per_pair"].values()] == [2, 0, 3]
    for arm in scores:
        scores[arm] = np.where(np.array(truth) > 0, -999, scores[arm])
    assert fit_screening_thresholds(truth, scores, reference="base") == fit


def test_full_budget_survives_flushed_subnormals_and_json_reload(monkeypatch):
    # Emulate a runtime where the float immediately below zero compares as zero.
    monkeypatch.setattr(np, "nextafter", lambda value, direction: -0.0)
    tiny = float(np.finfo(np.float64).tiny)
    scores = {"A": [[1.0]], "B": [[0.0]]}
    fit = fit_screening_thresholds([[0.0]], scores)
    cuts = json.loads(json.dumps(fit, allow_nan=False))["thresholds"]
    assert cuts == {"A": [0.0], "B": [-tiny]}
    assert fit["per_pair"]["B1-B2"]["arms"]["B"]["matched"]
    replay = evaluate_screening([[0.0], [0.0]], {"B": [[0.0], [-tiny]]}, {"B": cuts["B"]})
    assert replay["B"]["micro"]["fp"] == 1


def test_boundary_tie_does_not_overfill_and_is_invariant_to_input_order():
    truth = np.zeros((5, 1))
    scores = {"A": [[1], [1], [0], [0], [-1]], "B": [[3], [2], [2], [2], [0]]}
    fit = fit_screening_thresholds(truth, scores)
    assert fit["thresholds"] == {"A": [0.], "B": [2.]}
    row = fit["per_pair"]["B1-B2"]
    assert row["fp_budget"] == 2
    assert row["arms"]["A"]["matched"] and row["arms"]["A"]["at_threshold"] == 2
    assert row["arms"]["B"] == dict(
        fp=1, matched=False, shortfall=1, at_threshold=3, boundary_tie=True,
        unmatched_reason="boundary_tie",
    )
    assert fit_screening_thresholds(truth[::-1], {k: v[::-1] for k, v in scores.items()}) == fit


def test_full_budget_handles_lowest_finite_float_without_an_infinite_json_threshold():
    scores = {"A": [[1]], "B": [[np.finfo(np.float64).min]]}
    fit = fit_screening_thresholds([[0]], scores)
    json.dumps(fit, allow_nan=False)
    row = fit["per_pair"]["B1-B2"]["arms"]["B"]
    assert not row["matched"] and row["shortfall"] == 1
    assert row["unmatched_reason"] == "no_finite_lower_threshold"


def test_independent_pool_reports_actual_fpr_without_refitting_or_changing_truth():
    fit = fit_screening_thresholds(
        [[0], [-1], [.002]], {"A": [[1], [0], [1]], "B": [[4], [2], [5]]}
    )
    frozen = fit["thresholds"]
    assert frozen["B"] == [2.]
    # The held-out negative distribution moves above the fixed threshold.
    truth = [[0], [-1], [.005], [.006], [.001]]
    scores = {"A": [[0], [-2], [1], [.1], [-.1]], "B": [[3], [5], [2], [4], [3]]}
    reports = evaluate_screening(truth, scores, frozen)
    assert frozen == {"A": [0.], "B": [2.]}
    assert reports["A"]["micro"]["fpr"] == 0.
    b = reports["B"]["micro"]
    assert b == reports["B"]["per_pair"]["B1-B2"]
    assert b == dict(
        valid=5, positives=3, negatives=2, tp=2, fn=1, fp=2, tn=0, precision=.5,
        recall=2 / 3, fpr=1., narrow_positives=2, narrow_tp=1, narrow_fn=1, narrow_recall=.5,
    )
    assert evaluate_screening(truth, scores, frozen, narrow_max=.003)["B"]["micro"][
        "narrow_recall"
    ] == 1.


def test_micro_counts_pool_pairs_and_undefined_rates_serialize_as_null():
    truth = [[0, .01, .001], [-1, .004, -1]]
    scores = {"A": [[0, 0, 1], [-1, 0, 1]]}
    report = evaluate_screening(truth, scores, {"A": [0., 0., 0.]})["A"]
    json.dumps(report, allow_nan=False)
    first = report["per_pair"]["B1-B2"]
    assert first["recall"] is first["narrow_recall"] is first["precision"] is None
    assert report["per_pair"]["B2-B3"]["fpr"] is None
    assert report["micro"]["recall"] == report["micro"]["fpr"] == 1 / 3
    assert report["micro"]["narrow_recall"] == .5


def test_no_calibration_negatives_stops_instead_of_borrowing_another_pairs_budget():
    with pytest.raises(ValueError, match="no calibration negatives for B2-B3"):
        fit_screening_thresholds([[0., .1]], {"A": [[0., .1]]})


@pytest.mark.parametrize("truth, scores", [
    ([], {"A": []}), ([0.], {"A": [1.]}), ([[0]], {}), ([[0]], {"B": [[0.]]}),
    ([[0]], {"A": [[1., 2.]]}), ([[np.nan]], {"A": [[1.]]}),
    ([[0]], {"A": [[np.inf]]}), ([[0]], {"A": [[1j]]}),
])
def test_invalid_fit_inputs(truth, scores):
    with pytest.raises(ValueError):
        fit_screening_thresholds(truth, scores)


@pytest.mark.parametrize("cuts", [
    {}, {"A": [0.], "B": [0.]}, {"A": 0.}, {"A": [[0.]]}, {"A": [np.nan]}, {"A": [1., 2.]},
])
def test_thresholds_require_an_exact_arm_and_pair_match(cuts):
    with pytest.raises(ValueError):
        evaluate_screening([[0.]], {"A": [[0.]]}, cuts)


@pytest.mark.parametrize("limit", [0., -1., np.nan, np.inf, True])
def test_narrow_gap_limit_must_be_positive_and_finite(limit):
    with pytest.raises(ValueError):
        evaluate_screening([[0.]], {"A": [[0.]]}, {"A": [0.]}, narrow_max=limit)


def test_contrasts_use_frozen_boundaries_and_match_screening_counts():
    gaps = np.array([[.003, .01, -.1], [0., .002, 0.]])
    scores = {
        "A": [[1, 0, 1], [0, 0, 0]], "B": gaps + 2,
        "C": np.full_like(gaps, 3), "D": np.full_like(gaps, 4),
    }
    cuts = {"A": [0] * 3, "B": [2] * 3, "C": [3] * 3, "D": [3] * 3}
    contrasts = screening_contrasts(gaps, scores, cuts, replicates=256)
    json.dumps(contrasts, allow_nan=False)
    reports = evaluate_screening(gaps, scores, cuts)
    assert set(contrasts) == {"B-A", "D-C", "D-A", "C-A"}
    for name, rows in contrasts.items():
        candidate, baseline = name.split("-")
        assert set(rows) == {"fn", "fp", "narrow_fn"}
        for metric, ci in rows.items():
            assert ci["replicates"] == 256
            assert ci["delta"] == (
                reports[candidate]["micro"][metric] - reports[baseline]["micro"][metric]
            )
    assert contrasts["D-C"]["narrow_fn"]["delta"] == -2
    assert contrasts["D-C"]["fp"]["delta"] == 3
    smaller = screening_contrasts(gaps, scores, cuts, narrow_max=.002, replicates=256)
    assert smaller["D-C"]["narrow_fn"]["delta"] == -1


def test_bootstrap_keeps_correlated_pairs_together_and_resamples_paired_cells():
    # B makes all nine false positives on a single cell. Sampling individual
    # pairs would incorrectly shrink the interval for the total of nine.
    gaps = np.zeros((2, 9))
    first = np.zeros_like(gaps)
    first[0, :] = 1
    scores = {"A": gaps, "B": first, "C": first, "D": first}
    cuts = {arm: np.zeros(9) for arm in scores}
    result = screening_contrasts(gaps, scores, cuts)
    assert result["B-A"]["fp"] == dict(delta=9, ci95_low=0, ci95_high=18, replicates=10_000)
    assert result["D-C"]["fp"] == dict(delta=0, ci95_low=0, ci95_high=0, replicates=10_000)
    assert result == screening_contrasts(gaps, scores, cuts)


def test_contrasts_reject_missing_arms_mismatched_thresholds_and_bad_replicates():
    scores = {arm: [[1]] for arm in "ABCD"}
    cuts = {arm: [0.] for arm in scores}
    with pytest.raises(ValueError, match="arms"):
        screening_contrasts([[0]], {"A": [[1]]}, {"A": [0.]})
    with pytest.raises(ValueError, match="one threshold"):
        screening_contrasts([[0]], scores, {**cuts, "C": [.1, .2]})
    for invalid in (0, -3, 4.5, True):
        with pytest.raises(ValueError, match="replicates"):
            screening_contrasts([[0]], scores, cuts, replicates=invalid)

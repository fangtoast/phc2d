"""Calibrate fixed screening budgets separately from physical gap decisions."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np

from phc2d.forward.evaluation.domain_comparison import paired_bootstrap


def _finite(values: Any, name: str) -> np.ndarray:
    array = np.asarray(values)
    if array.dtype.kind not in "fiu":
        raise ValueError(f"{name} must contain real scores")
    array = np.asarray(array, dtype=np.float64)
    if not np.isfinite(array).all():
        raise ValueError(f"{name} must be finite")
    return array


def _inputs(truth, predictions):
    gaps = _finite(truth, "truth")
    if gaps.ndim != 2 or min(gaps.shape) == 0:
        raise ValueError("truth must have nonempty [cell,pair] axes")
    if not isinstance(predictions, Mapping) or not predictions:
        raise ValueError("predictions must map arm names to scores")
    scores = {}
    for arm, values in predictions.items():
        if not isinstance(arm, str) or not arm:
            raise ValueError("expected nonempty string arm names")
        scores[arm] = _finite(values, arm)
        if scores[arm].shape != gaps.shape:
            raise ValueError(f"{arm} must match truth [cell,pair] axes")
    return gaps, scores


def _cutoff(negative_scores: np.ndarray, budget: int) -> float:
    if budget == negative_scores.size:
        floor = negative_scores.min()
        with np.errstate(over="ignore", under="ignore"):
            below = np.nextafter(floor, -np.inf)
        # Some solver runtimes flush subnormals to zero, including on JSON
        # export. Use the closest negative normal only when that loses the cut.
        if floor == 0.0 and not below < floor:
            return -float(np.finfo(np.float64).tiny)
        # No finite JSON threshold is strictly below the lowest float64.
        return float(below if np.isfinite(below) else floor)
    # The (budget + 1)-th highest score is excluded, as are all its ties.
    index = negative_scores.size - 1 - budget
    return float(np.partition(negative_scores, index)[index])


def fit_screening_thresholds(truth, predictions, *, reference="A") -> dict[str, Any]:
    """Match reference false-positive counts on calibration negatives only.

    Inputs are aligned [cell,pair] physical signed widths, in adjacent-pair order.
    The reference always keeps its physical zero boundary. Other arms use a strict
    score > threshold comparison. Equal scores never split to exhaust a budget.
    """
    gaps, scores = _inputs(truth, predictions)
    if reference not in scores:
        raise ValueError("reference arm is missing")
    thresholds = {arm: [] for arm in scores}
    pairs = {}
    for j in range(gaps.shape[1]):
        name = f"B{j + 1}-B{j + 2}"
        negative = gaps[:, j] <= 0
        n = int(negative.sum())
        if not n:
            raise ValueError(f"no calibration negatives for {name}")
        k = int(np.count_nonzero(scores[reference][negative, j] > 0))
        arms = {}
        for arm, values in scores.items():
            observed = values[negative, j]
            cut = 0.0 if arm == reference else _cutoff(observed, k)
            thresholds[arm].append(cut)
            fp = int(np.count_nonzero(observed > cut))
            at_threshold = int(np.count_nonzero(observed == cut))
            reason = None
            if fp != k:
                reason = "boundary_tie" if k < n else "no_finite_lower_threshold"
            arms[arm] = dict(
                fp=fp, matched=fp == k, shortfall=k - fp, at_threshold=at_threshold,
                boundary_tie=at_threshold > 1, unmatched_reason=reason,
            )
        pairs[name] = dict(negatives=n, fp_budget=k, arms=arms)
    return dict(reference=reference, samples=len(gaps), thresholds=thresholds, per_pair=pairs)


def _screening_stats(gaps: np.ndarray, selected: np.ndarray, narrow_max: float) -> dict[str, Any]:
    opened = gaps > 0
    positives = int(opened.sum())
    negatives = gaps.size - positives
    tp = int(np.count_nonzero(selected & opened))
    fp = int(selected.sum()) - tp
    narrow = opened & (gaps <= narrow_max)
    narrow_positives = int(narrow.sum())
    narrow_tp = int(np.count_nonzero(selected & narrow))
    return dict(
        valid=gaps.size, positives=positives, negatives=negatives,
        tp=tp, fn=positives - tp, fp=fp, tn=negatives - fp,
        precision=tp / (tp + fp) if tp + fp else None,
        recall=tp / positives if positives else None,
        fpr=fp / negatives if negatives else None,
        narrow_positives=narrow_positives, narrow_tp=narrow_tp,
        narrow_fn=narrow_positives - narrow_tp,
        narrow_recall=narrow_tp / narrow_positives if narrow_positives else None,
    )


def _screened(truth, predictions, thresholds, narrow_max):
    """Validate fixed cutoffs and keep the same arm and pair axes for both summaries."""
    gaps, scores = _inputs(truth, predictions)
    if not isinstance(thresholds, Mapping) or set(thresholds) != set(scores):
        raise ValueError("thresholds and predictions must have the same arms")
    width = _finite(narrow_max, "narrow_max")
    if width.ndim != 0 or width <= 0:
        raise ValueError("narrow_max must be a positive scalar")
    decisions = {}
    for arm, values in scores.items():
        cuts = _finite(thresholds[arm], f"{arm} thresholds")
        if cuts.shape != (gaps.shape[1],):
            raise ValueError(f"expected one threshold per pair for {arm}")
        decisions[arm] = values > cuts
    return gaps, decisions, float(width)


def evaluate_screening(truth, predictions, thresholds, *, narrow_max=0.005) -> dict[str, Any]:
    """Apply frozen cutoffs to a separate pool and report realized rates per arm.

    Supply the calibration result's thresholds mapping. Truth defines only the
    metric denominators and labels. A zero width is closed, and a narrow gap
    satisfies 0 < width <= narrow_max. Rates with no denominator are None.
    """
    gaps, decisions, width = _screened(truth, predictions, thresholds, narrow_max)
    reports = {}
    for arm, selected in decisions.items():
        reports[arm] = dict(
            micro=_screening_stats(gaps, selected, width),
            per_pair={
                f"B{j + 1}-B{j + 2}": _screening_stats(gaps[:, j], selected[:, j], width)
                for j in range(gaps.shape[1])
            },
        )
    return reports


def screening_contrasts(
    truth_gaps, prediction_gaps, thresholds, *, narrow_max=0.005, replicates=10_000
) -> dict[str, Any]:
    """Paired differences in error counts, resampling cells with all pairs together.

    Thresholds stay frozen. Using the same bootstrap key across arms and metrics
    also pairs the zero-boundary and screening runs on an identically ordered pool.
    Intervals are conditional on these trained models and the calibration pool.
    """
    gaps, decisions, width = _screened(truth_gaps, prediction_gaps, thresholds, narrow_max)
    if set(decisions) != set("ABCD"):
        raise ValueError("screening contrasts require arms A, B, C, D")
    if type(replicates) is not int or replicates < 1:
        raise ValueError("replicates must be a positive integer")
    opened = gaps > 0
    narrow = opened & (gaps <= width)
    counts = {
        arm: dict(
            fn=(opened & ~selected).sum(axis=1),
            fp=(~opened & selected).sum(axis=1),
            narrow_fn=(narrow & ~selected).sum(axis=1),
        )
        for arm, selected in decisions.items()
    }
    reports = {}
    for candidate, baseline in ("BA", "DC", "DA", "CA"):
        stats = {}
        for metric, current in counts[candidate].items():
            base = counts[baseline][metric]
            # paired_bootstrap returns means. Scaling by the pool size converts
            # each bootstrap replicate into a total count before taking quantiles.
            ci = paired_bootstrap(
                current * len(gaps), base * len(gaps),
                key="gap_screening:paired_cell_counts_v1", replicates=replicates,
            )
            stats[metric] = dict(
                delta=int(current.sum() - base.sum()), ci95_low=ci["ci95_low_pp"],
                ci95_high=ci["ci95_high_pp"], replicates=replicates,
            )
        reports[f"{candidate}-{baseline}"] = stats
    return reports

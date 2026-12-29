"""Assess signed gaps on a shared, sampled k grid and localize missed openings."""

from __future__ import annotations

from typing import Any

import numpy as np

from phc2d.forward.evaluation.band_errors import mre_pct


def _ratio(num: int, den: int) -> float | None:
    return float(num / den) if den else None


def _mean(x: np.ndarray) -> float | None:
    return float(x.mean()) if x.size else None


def _confusion(truth: np.ndarray, prediction: np.ndarray) -> dict[str, Any]:
    positive, selected = truth > 0, prediction > 0
    tp = int(np.count_nonzero(positive & selected))
    fn = int(positive.sum()) - tp
    fp = int(selected.sum()) - tp
    tn = positive.size - tp - fn - fp
    return dict(
        valid=positive.size, positives=tp + fn, tp=tp, fn=fn, fp=fp, tn=tn,
        recall=_ratio(tp, tp + fn), precision=_ratio(tp, tp + fp),
        fpr=_ratio(fp, tn + fp), accuracy=_ratio(tp + tn, positive.size),
        f1=_ratio(2 * tp, 2 * tp + fn + fp),
    )


def _pr(truth: np.ndarray, prediction: np.ndarray) -> tuple[np.ndarray, float | None]:
    """Rows are score threshold (inclusive), precision, recall. Keep ties together."""
    positive = truth > 0
    if not positive.any():
        return np.empty((0, 3)), None
    order = np.argsort(-prediction)
    scores = prediction[order]
    last = np.flatnonzero(np.r_[scores[1:] != scores[:-1], True])
    tp = np.cumsum(positive[order])[last]
    precision = tp / (last + 1)
    recall = tp / positive.sum()
    ap = float(precision @ np.diff(recall, prepend=0))
    return np.column_stack((scores[last], precision, recall)), ap


def _masks(shape: tuple[int, ...], valid_mask: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    n, _, bands = shape
    if valid_mask is None:
        valid = np.ones(shape, dtype=bool)
    else:
        valid = np.asarray(valid_mask)
        if valid.dtype != np.bool_:
            raise ValueError("valid_mask must be boolean")
        if valid.shape == (n, bands - 1):
            # A frequency shared by two valid pairs contributes only once.
            used = np.zeros((n, bands), dtype=bool)
            used[:, :-1] |= valid
            used[:, 1:] |= valid
            return np.broadcast_to(used[:, None, :], shape), valid
        if valid.shape != shape:
            raise ValueError("valid_mask must match [N,K,B] or [N,B-1]")
    complete = valid.all(axis=1)
    return valid, complete[:, :-1] & complete[:, 1:]


def _spectrum(y: np.ndarray, x: np.ndarray, mask: np.ndarray) -> dict[str, Any]:
    err = np.abs(x - y)
    active = err[mask]
    higher = mask[:, :, 1:]
    p95, p99 = np.quantile(active, [0.95, 0.99]).tolist() if active.size else (None, None)
    zero = mask & (y == 0)
    return dict(
        valid=active.size, mse=_mean(active**2), mae=_mean(active), abs_p95=p95, abs_p99=p99,
        mre_b2_last_pct=mre_pct(y[:, :, 1:][higher], x[:, :, 1:][higher], floor=1e-8)
        if higher.any() else None,
        per_band_mae=[_mean(err[..., j][mask[..., j]]) for j in range(y.shape[2])],
        zero_frequency_count=int(zero.sum()), zero_frequency_mae=_mean(err[zero]),
    )


def _edges(y: np.ndarray, x: np.ndarray, valid: np.ndarray, tolerance: float) -> dict[str, np.ndarray]:
    """Vectorize enumerate_adjacent_gaps' first-index convention, without sorting bands."""
    out = {"valid": valid.copy()}
    for prefix, values in (("true", y), ("pred", x)):
        lower, upper = values[..., :-1], values[..., 1:]
        out[prefix + "_lower_k"] = lower.argmax(axis=1)
        out[prefix + "_upper_k"] = upper.argmin(axis=1)
        out[prefix + "_lower"] = lower.max(axis=1)
        out[prefix + "_upper"] = upper.min(axis=1)
        out[prefix + "_gap"] = out[prefix + "_upper"] - out[prefix + "_lower"]

    for side, profile in (("lower", x[..., :-1]), ("upper", x[..., 1:])):
        index = out["true_" + side + "_k"][:, None, :]
        out["pred_" + side + "_at_true"] = np.take_along_axis(profile, index, axis=1)[:, 0]
    at_true = out["pred_upper_at_true"] - out["pred_lower_at_true"]
    out["gap_at_true"] = at_true
    missed = valid & (out["true_gap"] > 0) & (out["pred_gap"] <= 0)
    out["fn_at_true"] = missed & (at_true <= 0)
    out["fn_after_search"] = missed & (at_true > 0)

    # Deterministic attribution above may depend on which nearly tied site is chosen.
    lower_sites = out["true_lower"][:, None, :] - y[..., :-1] <= tolerance
    upper_sites = y[..., 1:] - out["true_upper"][:, None, :] <= tolerance
    min_gap = (np.min(x[..., 1:], axis=1, where=upper_sites, initial=np.inf)
               - np.max(x[..., :-1], axis=1, where=lower_sites, initial=-np.inf))
    max_gap = (np.max(x[..., 1:], axis=1, where=upper_sites, initial=-np.inf)
               - np.min(x[..., :-1], axis=1, where=lower_sites, initial=np.inf))
    out["fn_plateau_sensitive"] = missed & (min_gap <= 0) & (max_gap > 0)
    for values in out.values():
        if values.dtype != np.bool_:
            values[~valid] = -1 if values.dtype.kind == "i" else np.nan
    return out


def _summarize(a: dict[str, np.ndarray], selected: np.ndarray) -> dict[str, Any]:
    truth, pred = a["true_gap"][selected], a["pred_gap"][selected]
    lower = a["pred_lower"][selected] - a["true_lower"][selected]
    upper = a["pred_upper"][selected] - a["true_upper"][selected]
    return dict(
        **_confusion(truth, pred),
        lower_mae=_mean(abs(lower)), upper_mae=_mean(abs(upper)),
        gap_mae=_mean(abs(pred - truth)), gap_bias=_mean(pred - truth),
        center_mae=_mean(abs(lower + upper) / 2),
        fn_at_true=int(a["fn_at_true"][selected].sum()),
        fn_after_search=int(a["fn_after_search"][selected].sum()),
        fn_plateau_sensitive=int(a["fn_plateau_sensitive"][selected].sum()),
    )


def _strata(a: dict[str, np.ndarray], *, closed: bool) -> dict[str, Any]:
    gap = a["true_gap"]
    side = gap <= 0 if closed else gap > 0
    distance = abs(gap)
    bins = {
        "[0,0.005]" if closed else "(0,0.005]": distance <= 0.005,
        "(0.005,0.01]": (distance > 0.005) & (distance <= 0.01),
        "(0.01,0.02]": (distance > 0.01) & (distance <= 0.02),
        "(0.02,inf)": distance > 0.02,
    }
    return {name: _summarize(a, a["valid"] & side & mask) for name, mask in bins.items()}


def evaluate_band_pairs(
    truth: np.ndarray,
    prediction: np.ndarray,
    *,
    target_pair: int = 4,
    target_frequency: float = 0.57,
    plateau_tolerance: float = 1e-6,
    valid_mask: np.ndarray | None = None,
) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    """Compare aligned physical [N,K,B] spectra, using strictly positive signed gaps.

    target_pair names the one-based lower band. A boolean [N,K,B] mask allows
    partial spectra for frequency metrics but excludes incomplete pairs from
    gap decisions. A boolean [N,B-1] mask instead selects whole pairs and the
    union of their bands. Invalid edges are NaN and invalid k indices are -1.
    Rates are fractions except for explicitly marked percentages. Arrays named
    pr_* hold (inclusive threshold, precision, recall) in descending score order.
    """
    y, x = (np.asarray(v, dtype=np.float64) for v in (truth, prediction))
    if y.shape != x.shape or y.ndim != 3 or min(y.shape) < 1 or y.shape[2] < 2:
        raise ValueError("expected matching nonempty [N,K,B] arrays with B >= 2")
    if type(target_pair) is not int or not 1 <= target_pair < y.shape[2]:
        raise ValueError("target_pair must identify a one-based lower band")
    if not np.isfinite(target_frequency) or not np.isfinite(plateau_tolerance) or plateau_tolerance < 0:
        raise ValueError("expected finite frequency and finite nonnegative plateau tolerance")
    points, pairs = _masks(y.shape, valid_mask)
    if not (np.isfinite(y[points]).all() and np.isfinite(x[points]).all()):
        raise ValueError("unmasked physical frequencies must be finite")
    if not points.all():
        y, x = np.where(points, y, 0.0), np.where(points, x, 0.0)
    arrays = _edges(y, x, pairs, plateau_tolerance)
    summary = dict(
        samples=len(y), k_count=y.shape[1], band_count=y.shape[2],
        plateau_tolerance=float(plateau_tolerance), spectrum=_spectrum(y, x, points),
        micro=_summarize(arrays, pairs), width_bins=_strata(arrays, closed=False),
        closed_distance_bins=_strata(arrays, closed=True),
    )
    per_pair = {}
    for j in range(pairs.shape[1]):
        name = f"B{j+1}-B{j+2}"
        selected = np.zeros_like(pairs)
        selected[:, j] = pairs[:, j]
        stats = _summarize(arrays, selected)
        arrays["pr_" + name], stats["average_precision"] = _pr(
            arrays["true_gap"][selected], arrays["pred_gap"][selected]
        )
        per_pair[name] = stats
    summary["per_pair"] = per_pair
    recalls = [row["recall"] for row in per_pair.values() if row["positives"]]
    summary["macro"] = dict(recall=_mean(np.array(recalls)), pairs_with_positives=len(recalls))

    j = target_pair - 1
    for key in ("true", "pred"):
        arrays[key + "_margin"] = np.minimum(
            target_frequency - arrays[key + "_lower"][:, j],
            arrays[key + "_upper"][:, j] - target_frequency,
        )
    margins = [arrays[key + "_margin"][pairs[:, j]] for key in ("true", "pred")]
    summary["coverage"] = dict(
        target_pair=target_pair, target_frequency=float(target_frequency),
        margin_mae=_mean(np.abs(margins[0] - margins[1])), **_confusion(*margins),
    )
    return summary, arrays

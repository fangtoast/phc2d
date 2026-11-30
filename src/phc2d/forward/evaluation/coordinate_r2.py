"""Coordinate-wise and variance-weighted R² for predicted bands."""

from __future__ import annotations

from typing import Any, Mapping

import numpy as np


def coordinate_r2_statistics(target: Any, prediction: Any) -> dict[str, Any]:
    """Compute POST-style R2 independently for every non-sample output coordinate."""

    target_array = np.asarray(target, dtype=np.float64)
    prediction_array = np.asarray(prediction, dtype=np.float64)
    if target_array.shape != prediction_array.shape:
        raise ValueError(
            f"target/prediction shape mismatch: {target_array.shape} != {prediction_array.shape}"
        )
    if target_array.ndim < 2 or target_array.shape[0] < 2:
        raise ValueError("R2 requires at least two samples and one output dimension")
    if not np.all(np.isfinite(target_array)) or not np.all(np.isfinite(prediction_array)):
        raise ValueError("R2 inputs must be finite")
    error = target_array - prediction_array
    target_mean = np.mean(target_array, axis=0, dtype=np.float64)
    centered = target_array - target_mean
    sse = np.sum(error * error, axis=0, dtype=np.float64)
    sst = np.sum(centered * centered, axis=0, dtype=np.float64)
    valid = sst > 0.0
    r2 = np.full(sst.shape, np.nan, dtype=np.float64)
    r2[valid] = 1.0 - sse[valid] / sst[valid]
    return {
        "n_samples": int(target_array.shape[0]),
        "sse": sse,
        "sst": sst,
        "r2": r2,
        "valid": valid,
    }


def summarize_coordinate_r2(
    statistics_payload: Mapping[str, Any],
    *,
    band_start_zero_based: int = 0,
) -> dict[str, Any]:
    """Summarize coordinate-wise R2 without pooling different output means."""

    sse = np.asarray(statistics_payload["sse"], dtype=np.float64)
    sst = np.asarray(statistics_payload["sst"], dtype=np.float64)
    r2 = np.asarray(statistics_payload["r2"], dtype=np.float64)
    valid = np.asarray(statistics_payload["valid"], dtype=bool)
    if sse.shape != sst.shape or sse.shape != r2.shape or sse.shape != valid.shape:
        raise ValueError("R2 statistic arrays must have identical shapes")
    if sse.ndim != 2:
        raise ValueError(f"Full-Wh R2 expects [k, band] statistics, got {sse.shape}")
    start = int(band_start_zero_based)
    if not 0 <= start < sse.shape[1]:
        raise ValueError(f"band_start_zero_based out of range: {start}")
    sse_selected = sse[:, start:]
    sst_selected = sst[:, start:]
    r2_selected = r2[:, start:]
    valid_selected = valid[:, start:]
    total_sst = float(np.sum(sst_selected, dtype=np.float64))
    if total_sst <= 0.0:
        raise ValueError("variance-weighted R2 is undefined because total SST is zero")
    values = r2_selected[valid_selected]
    if not values.size:
        raise ValueError("coordinate R2 has no defined output coordinates")
    return {
        "variance_weighted_r2": float(
            1.0 - np.sum(sse_selected, dtype=np.float64) / total_sst
        ),
        "coordinate_r2_mean": float(np.mean(values)),
        "coordinate_r2_median": float(np.median(values)),
        "coordinate_r2_p05": float(np.quantile(values, 0.05)),
        "coordinate_r2_min": float(np.min(values)),
        "negative_coordinate_fraction": float(np.mean(values < 0.0)),
        "defined_coordinate_count": int(values.size),
        "undefined_coordinate_count": int(valid_selected.size - values.size),
    }

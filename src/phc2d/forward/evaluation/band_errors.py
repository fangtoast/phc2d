"""Compute spectral prediction errors and per-band summaries.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np


def mre_pct(y_true: np.ndarray, y_pred: np.ndarray, *, floor: float) -> float:
    denom = np.maximum(np.abs(y_true), float(floor))
    return float(100.0 * np.mean(np.abs(y_pred - y_true) / denom))


def compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    *,
    floor: float,
    elapsed_s: float,
) -> dict[str, Any]:
    err = np.asarray(y_pred, dtype=np.float64) - np.asarray(y_true, dtype=np.float64)
    mse = float(np.mean(np.square(err)))
    mae = float(np.mean(np.abs(err)))
    metrics: dict[str, Any] = {
        "mse": mse,
        "mae": mae,
        "rmse": float(math.sqrt(mse)),
        "eval_time_s": float(elapsed_s),
        "inference_time_s": float(elapsed_s),
        "inference_time_per_sample_ms": float(1000.0 * elapsed_s / max(int(y_true.shape[0]), 1)),
        "throughput_samples_per_s": float(int(y_true.shape[0]) / elapsed_s) if elapsed_s > 0 else 0.0,
    }
    if y_true.ndim >= 3:
        metrics["avg_MRE_pct"] = mre_pct(y_true, y_pred, floor=floor)
        if y_true.shape[-1] >= 2:
            band_slice = slice(1, y_true.shape[-1])
            metrics["avg_MRE_bands_2_10_pct"] = mre_pct(
                y_true[..., band_slice],
                y_pred[..., band_slice],
                floor=floor,
            )
            metrics["metric_band_range_one_based"] = [2, int(y_true.shape[-1])]
        else:
            metrics["avg_MRE_bands_2_10_pct"] = None
            metrics["metric_band_range_one_based"] = None
    return metrics


def compute_per_band_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    *,
    floor: float,
) -> list[dict[str, Any]]:
    if y_true.ndim < 3:
        return []
    band_metrics: list[dict[str, Any]] = []
    band_total = min(y_true.shape[-1], y_pred.shape[-1])
    for band in range(band_total):
        true_band = np.asarray(y_true, dtype=np.float64)[..., band]
        pred_band = np.asarray(y_pred, dtype=np.float64)[..., band]
        err = pred_band - true_band
        mse = float(np.mean(np.square(err)))
        mae = float(np.mean(np.abs(err)))
        band_metrics.append(
            {
                "band": band + 1,
                "mse": mse,
                "mae": mae,
                "rmse": float(math.sqrt(mse)),
                "avg_MRE_pct": mre_pct(true_band, pred_band, floor=floor),
            }
        )
    return band_metrics

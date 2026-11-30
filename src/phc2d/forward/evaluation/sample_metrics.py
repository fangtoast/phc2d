"""Predict de-normalized samples and summarize a held-out cell."""

from __future__ import annotations

import time
from typing import Any

import numpy as np


def predict_arrays(model: Any, loader: Any, *, device: Any, mean: Any, std: Any, torch: Any) -> tuple[np.ndarray, np.ndarray, float]:
    predictions: list[np.ndarray] = []
    targets: list[np.ndarray] = []
    started = time.perf_counter()
    model.eval()
    with torch.no_grad():
        for xb, yb in loader:
            xb = xb.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            prediction = model(xb) * std + mean
            target = yb * std + mean
            predictions.append(prediction.detach().cpu().numpy())
            targets.append(target.detach().cpu().numpy())
    return np.concatenate(predictions), np.concatenate(targets), time.perf_counter() - started


def error_metrics(target: np.ndarray, prediction: np.ndarray) -> dict[str, float]:
    diff = prediction - target
    return {
        "mre_pct": float(100.0 * np.mean(np.abs(diff[..., 1:]) / np.maximum(np.abs(target[..., 1:]), 1.0e-8))),
        "mae": float(np.mean(np.abs(diff))),
        "rmse": float(np.sqrt(np.mean(diff * diff))),
    }


def bootstrap_mean_ci(values: np.ndarray, *, indices: np.ndarray) -> tuple[float, float, float]:
    """Return mean and percentile CI using caller-frozen resample indices."""

    sample_values = np.asarray(values, dtype=np.float64)
    if sample_values.ndim != 1 or indices.ndim != 2 or indices.shape[1] != sample_values.shape[0]:
        raise ValueError("bootstrap inputs must be one-dimensional samples and a matching 2D index matrix")
    bootstrap_means = np.mean(sample_values[indices], axis=1)
    return (
        float(np.mean(sample_values)),
        float(np.quantile(bootstrap_means, 0.025)),
        float(np.quantile(bootstrap_means, 0.975)),
    )

"""Phase-align predicted TE fields and evaluate per-component errors.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from phc2d.forward.field_prediction.field_samples import (
    FieldEigenData,
    active_channels_to_complex,
    reconstruct_full_te_fields,
)
from phc2d.physics import (
    canonicalize_complex_efield,
    derive_epsilon_on_field_grid,
    evaluate_te_bloch_eigen_residual,
)


def epsilon_on_field_grid_numpy(epsilon: np.ndarray, field_shape: tuple[int, int]) -> np.ndarray:
    return np.stack([derive_epsilon_on_field_grid(item, field_shape) for item in np.asarray(epsilon)], axis=0)


def phase_align_numpy(prediction: np.ndarray, target: np.ndarray, epsilon: np.ndarray) -> np.ndarray:
    """Align a batch with the epsilon-weighted electric-field inner product."""

    eps = epsilon_on_field_grid_numpy(epsilon, (int(prediction.shape[1]), int(prediction.shape[2])))
    inner = np.sum(np.conj(prediction[..., :2]) * eps[..., None] * target[..., :2], axis=(1, 2, 3))
    phase = inner / np.maximum(np.abs(inner), 1.0e-12)
    return prediction * phase[:, None, None, None]


def relative_l2_numpy(truth: np.ndarray, prediction: np.ndarray, metric: np.ndarray | None = None) -> np.ndarray:
    weight = 1.0 if metric is None else np.asarray(metric)[..., None]
    numerator = np.sqrt(np.sum(weight * np.abs(prediction - truth) ** 2, axis=(1, 2, 3)))
    denominator = np.sqrt(np.sum(weight * np.abs(truth) ** 2, axis=(1, 2, 3)))
    # Correctly epsilon-normalized E labels have denominator*sqrt(dx*dy)=1.
    # Retain the measured denominator for legacy datasets and float32 drift.
    return numerator / np.maximum(denominator, 1.0e-12)


def evaluate_metrics(data: FieldEigenData, prediction_channels: np.ndarray, frequency: np.ndarray, indices: np.ndarray) -> tuple[dict[str, float], list[dict[str, Any]]]:
    target = active_channels_to_complex(data.target[indices])
    epsilon = data.epsilon[indices]
    epsilon_field = epsilon_on_field_grid_numpy(epsilon, (int(target.shape[1]), int(target.shape[2])))
    prediction = phase_align_numpy(active_channels_to_complex(prediction_channels), target, epsilon)
    e_relative = relative_l2_numpy(target[..., :2], prediction[..., :2], epsilon_field)
    h_relative = relative_l2_numpy(target[..., 2:], prediction[..., 2:])
    amplitude = np.mean(np.abs(np.abs(prediction) - np.abs(target)), axis=(1, 2, 3))
    mask = np.abs(target) >= 0.05 * np.max(np.abs(target), axis=(1, 2, 3), keepdims=True)
    phase_error = np.angle(np.exp(1j * (np.angle(prediction) - np.angle(target))))
    phase_mae = np.asarray([np.mean(np.abs(value[item_mask])) if np.any(item_mask) else np.nan for value, item_mask in zip(phase_error, mask)])
    frequency_mre = 100.0 * np.abs(frequency - data.frequency[indices]) / np.maximum(np.abs(data.frequency[indices]), 1.0e-12)
    residual_values, boundary_values, rows = [], [], []
    predicted_e, _ = reconstruct_full_te_fields(prediction)
    for position, original in enumerate(indices):
        try:
            canonical = canonicalize_complex_efield(predicted_e[position], epsilon=data.epsilon[original], dx=float(data.dx[original]), dy=float(data.dy[original]))
            residual = evaluate_te_bloch_eigen_residual(canonical, epsilon=data.epsilon[original], eigenfrequency=float(frequency[position]), dx=float(data.dx[original]), dy=float(data.dy[original]), bloch_k_point=data.k_point[original])
            residual_value, boundary_value = float(residual["relative_residual"]), float(residual["boundary_relative_residual"])
        except ValueError:
            residual_value = boundary_value = float("nan")
        residual_values.append(residual_value); boundary_values.append(boundary_value)
        rows.append({"record_id": str(data.record_id[original]), "source_sample_id": str(data.source_id[original]), "e_relative_l2": float(e_relative[position]), "h_relative_l2": float(h_relative[position]), "amplitude_mae": float(amplitude[position]), "phase_mae_rad": float(phase_mae[position]), "frequency_mre_pct": float(frequency_mre[position]), "maxwell_relative_residual": residual_value, "boundary_relative_residual": boundary_value})
    metrics = {"e_relative_l2": float(np.mean(e_relative)), "h_relative_l2": float(np.mean(h_relative)), "amplitude_mae": float(np.mean(amplitude)), "phase_mae_rad": float(np.nanmean(phase_mae)), "frequency_mre_pct": float(np.mean(frequency_mre)), "maxwell_relative_residual": float(np.nanmedian(residual_values)), "boundary_relative_residual": float(np.nanmedian(boundary_values)), "invalid_predicted_field_count": int(np.sum(~np.isfinite(residual_values)))}
    return metrics, rows

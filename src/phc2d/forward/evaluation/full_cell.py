"""Shared validation engine for normalized Full-Wh surrogate outputs.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import statistics
import time
from typing import Any, Callable, Sequence

import numpy as np

from phc2d.forward.evaluation.band_metrics import compute_gap_decision_metrics
from phc2d.forward.losses.sampled_edges import sampled_pair_edges


def evaluate_full_cell(
    model: Any,
    loader: Any,
    *,
    device: Any,
    mean: Any,
    std: Any,
    model_spec: Any,
    k_points: Any,
    lane_index: int | None,
    torch_module: Any,
    forward_model: Callable[..., Any],
    gap_lower_band_min_one_based: int | None = None,
    gap_lower_band_max_one_based: int | None = None,
    target_pair: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate full-spectrum errors and optional largest-gap decisions."""

    model.eval()
    squared = 0.0
    absolute = 0.0
    relative = 0.0
    relative_band1 = 0.0
    relative_all = 0.0
    normalized_squared = 0.0
    count = 0
    gap_predictions: list[np.ndarray] = []
    gap_targets: list[np.ndarray] = []
    pair_batches: list[np.ndarray] = []
    inference_start = time.perf_counter()
    with torch_module.no_grad():
        for xb, yb in loader:
            xb = xb.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            prediction_norm = forward_model(
                model,
                xb,
                model_spec=model_spec,
                k_points=k_points,
                lane_index=lane_index,
                torch=torch_module,
            )
            if not bool(torch_module.isfinite(prediction_norm).all().item()):
                raise RuntimeError("non-finite validation prediction")
            normalized_diff = prediction_norm - yb
            normalized_squared += float(
                torch_module.sum(normalized_diff * normalized_diff).detach().cpu()
            )
            prediction = prediction_norm * std + mean
            target = yb * std + mean
            if target_pair is not None:
                band = target_pair["lower_band"]
                bounds = (*sampled_pair_edges(prediction, band, band),
                          *sampled_pair_edges(target, band, band))
                pair_batches.append(torch_module.cat(bounds, dim=1).cpu().numpy())
            if gap_lower_band_min_one_based is not None:
                gap_predictions.append(prediction.detach().cpu().numpy())
                gap_targets.append(target.detach().cpu().numpy())
            diff = prediction - target
            squared += float(torch_module.sum(diff * diff).detach().cpu())
            absolute += float(torch_module.sum(torch_module.abs(diff)).detach().cpu())
            relative += float(
                torch_module.sum(
                    torch_module.abs(diff[..., 1:])
                    / torch_module.clamp(torch_module.abs(target[..., 1:]), min=1.0e-8)
                )
                .detach()
                .cpu()
            )
            relative_band1 += float(
                torch_module.sum(
                    torch_module.abs(diff[..., :1])
                    / torch_module.clamp(torch_module.abs(target[..., :1]), min=1.0e-8)
                )
                .detach()
                .cpu()
            )
            relative_all += float(
                torch_module.sum(
                    torch_module.abs(diff)
                    / torch_module.clamp(torch_module.abs(target), min=1.0e-8)
                )
                .detach()
                .cpu()
            )
            count += int(target.numel())
    elapsed = time.perf_counter() - inference_start
    band_count = count * max(int(mean.shape[-1]) - 1, 0) / max(int(mean.shape[-1]), 1)
    sample_count = max(count // int(mean.shape[-1]), 1)
    metrics: dict[str, Any] = {
        "mse": squared / max(count, 1),
        "normalized_mse": normalized_squared / max(count, 1),
        "mae": absolute / max(count, 1),
        "rmse": float(np.sqrt(squared / max(count, 1))),
        "bands_2_10_mre_pct": 100.0 * relative / max(band_count, 1),
        "band1_mre_pct": 100.0 * relative_band1 / sample_count,
        "bands_1_10_mre_pct": 100.0 * relative_all / max(count, 1),
        "eval_time_s": elapsed,
    }
    if gap_lower_band_min_one_based is not None:
        metrics.update(
            compute_gap_decision_metrics(
                np.concatenate(gap_predictions, axis=0),
                np.concatenate(gap_targets, axis=0),
                lower_band_min_one_based=gap_lower_band_min_one_based,
                lower_band_max_one_based=gap_lower_band_max_one_based,
            )
        )
    if target_pair is not None:
        pred_l, pred_u, true_l, true_u = np.concatenate(pair_batches).T
        frequency = target_pair["frequency"]
        pred_margin = np.minimum(frequency - pred_l, pred_u - frequency)
        true_margin = np.minimum(frequency - true_l, true_u - frequency)
        hit, predicted_hit = true_margin > 0, pred_margin > 0
        metrics["sampled_target_pair"] = {
            **target_pair,
            "sample_count": len(hit),
            "lower_edge_mae": float(np.abs(pred_l - true_l).mean()),
            "upper_edge_mae": float(np.abs(pred_u - true_u).mean()),
            "margin_mae": float(np.abs(pred_margin - true_margin).mean()),
            "true_positive": int(np.sum(hit & predicted_hit)),
            "false_positive": int(np.sum(~hit & predicted_hit)),
            "false_negative": int(np.sum(hit & ~predicted_hit)),
            "true_negative": int(np.sum(~hit & ~predicted_hit)),
        }
    return metrics


def evaluate_frozen_full_cell_lane(
    model: Any,
    loader: Any,
    *,
    lane: str,
    lane_index: int | None,
    mean: Any,
    std: Any,
    model_spec: Any,
    k_points: Any,
    sample_indices: Sequence[int],
    device: Any,
    torch: Any,
    forward_model: Callable[..., Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Compute denormalized errors for a frozen lane, by band and original dataset index."""

    model.eval()
    squared = 0.0
    absolute = 0.0
    full_relative = 0.0
    count = 0
    per_band_sum: np.ndarray | None = None
    per_band_count = 0
    per_sample_rows: list[dict[str, Any]] = []
    sample_offset = 0
    if device.type == "cuda":
        torch.cuda.synchronize(device)
    started = time.perf_counter()
    with torch.no_grad():
        for xb, yb in loader:
            xb = xb.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            prediction_norm = forward_model(
                model,
                xb,
                model_spec=model_spec,
                k_points=k_points,
                lane_index=lane_index,
                torch=torch,
            )
            prediction = prediction_norm * std + mean
            target = yb * std + mean
            pred_np = prediction.detach().cpu().numpy().astype(np.float64, copy=False)
            target_np = target.detach().cpu().numpy().astype(np.float64, copy=False)
            diff = pred_np - target_np
            relative = np.abs(diff) / np.maximum(np.abs(target_np), 1.0e-8)
            squared += float(np.sum(diff * diff))
            absolute += float(np.sum(np.abs(diff)))
            full_relative += float(np.sum(relative))
            count += int(diff.size)
            band_values = np.sum(relative, axis=(0, 1))
            per_band_sum = band_values if per_band_sum is None else per_band_sum + band_values
            per_band_count += int(diff.shape[0] * diff.shape[1])
            sample_mre = 100.0 * np.mean(relative[..., 1:], axis=(1, 2))
            sample_full_mre = 100.0 * np.mean(relative, axis=(1, 2))
            ordering = np.mean(np.diff(pred_np, axis=-1) < 0.0, axis=(1, 2))
            if sample_offset + int(diff.shape[0]) > len(sample_indices):
                raise RuntimeError("test loader produced more samples than the frozen index contract")
            for local_index in range(diff.shape[0]):
                per_sample_rows.append(
                    {
                        "lane": lane,
                        "sample_order": sample_offset + local_index,
                        "dataset_index": int(sample_indices[sample_offset + local_index]),
                        "bands_2_10_mre_pct": float(sample_mre[local_index]),
                        "full_matrix_mre_pct": float(sample_full_mre[local_index]),
                        "ordering_violation_rate": float(ordering[local_index]),
                    }
                )
            sample_offset += int(diff.shape[0])
    if sample_offset != len(sample_indices):
        raise RuntimeError(
            f"test loader produced {sample_offset} samples, expected {len(sample_indices)}"
        )
    if device.type == "cuda":
        torch.cuda.synchronize(device)
    elapsed = time.perf_counter() - started
    assert per_band_sum is not None
    per_band_rows = [
        {"lane": lane, "band_one_based": index + 1, "mre_pct": float(100.0 * value / per_band_count)}
        for index, value in enumerate(per_band_sum)
    ]
    headline = [row["bands_2_10_mre_pct"] for row in per_sample_rows]
    metrics = {
        "lane": lane,
        "test_bands_2_10_mre_pct": float(statistics.fmean(headline)),
        "test_full_matrix_mre_pct": 100.0 * full_relative / max(count, 1),
        "test_mae": absolute / max(count, 1),
        "test_rmse": float(np.sqrt(squared / max(count, 1))),
        "test_ordering_violation_rate": float(
            statistics.fmean(float(row["ordering_violation_rate"]) for row in per_sample_rows)
        ),
        "n_test": len(per_sample_rows),
        "eval_time_s": elapsed,
        "inference_time_per_sample_ms": 1000.0 * elapsed / max(len(per_sample_rows), 1),
        "throughput_samples_per_s": len(per_sample_rows) / max(elapsed, 1.0e-12),
    }
    return metrics, per_band_rows, per_sample_rows


__all__ = ["evaluate_frozen_full_cell_lane", "evaluate_full_cell"]

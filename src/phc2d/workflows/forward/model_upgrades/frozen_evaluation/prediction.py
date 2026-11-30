"""Evaluate a frozen checkpoint on one planned cell."""

from __future__ import annotations

import math
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.forward.checkpoints import checkpoint_array, full_cell_target_normalizer
from phc2d.forward.datasets import FullCellH5Dataset
from phc2d.forward.inference import forward_full_cell_model
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.evidence import _sha256_array


def _as_numpy(value: Any) -> np.ndarray:
    """Compatibility for callers of the historical evaluation module."""
    return checkpoint_array(value)


def _source_normalizer(payload: Mapping[str, Any], *, source_lane: str, target_lane: str) -> tuple[np.ndarray, np.ndarray]:
    if source_lane == "J":
        lane_name = "binary" if target_lane == "B" else "graded"
        return full_cell_target_normalizer(payload, lane=lane_name)
    return full_cell_target_normalizer(payload)


def _evaluate_cell(
    *,
    model: Any,
    model_spec: Any,
    payload: Mapping[str, Any],
    row: Mapping[str, str],
    dataset_contract: Mapping[str, Any],
    root: Path,
    device_info: Any,
    torch: Any,
) -> tuple[dict[str, Any], list[dict[str, Any]], np.ndarray, np.ndarray]:
    import h5py
    from torch.utils.data import DataLoader

    target_lane = str(row["target_lane"])
    source_lane = str(row["source_lane"])
    resolution = int(row["evaluation_resolution"])
    path = _resolve(root, dataset_contract["path"])
    if path.stat().st_size != int(dataset_contract["size_bytes"]):
        raise RuntimeError(f"dataset size changed after evaluation freeze: {path}")
    with h5py.File(path, "r") as handle:
        indices = np.asarray(handle["idx_test"], dtype=np.int64)
        k_points_np = np.asarray(handle["k_points"], dtype=np.float32)
    if _sha256_array(indices) != dataset_contract["idx_test_sha256"]:
        raise RuntimeError(f"test split hash changed for lane {target_lane}")
    if _sha256_array(k_points_np) != dataset_contract["k_points_sha256"]:
        raise RuntimeError(f"k-point hash changed for lane {target_lane}")
    mean_np, std_np = _source_normalizer(payload, source_lane=source_lane, target_lane=target_lane)
    dataset = FullCellH5Dataset(
        path=path,
        indices=indices,
        grid_field=str(dict(dataset_contract["grid_fields"])[resolution]),
        layout=str(model_spec.input_layout),
        sampling=str(dataset_contract["sampling"]),
        threshold=dataset_contract["threshold"],
        target_mean=mean_np,
        target_std=std_np,
    )
    loader = DataLoader(
        dataset,
        batch_size=64,
        shuffle=False,
        num_workers=int(device_info.num_workers),
        pin_memory=bool(device_info.pin_memory),
    )
    k_points = (
        torch.as_tensor(k_points_np, dtype=torch.float32, device=device_info.torch_device)
        if model_spec.accepts_k_points
        else None
    )
    lane_index = None if source_lane != "J" else (0 if target_lane == "B" else 1)
    model.eval()
    squared = 0.0
    absolute = 0.0
    relative_sum = 0.0
    count = 0
    sample_offset = 0
    per_band_sum: np.ndarray | None = None
    per_band_count = 0
    sample_mre: list[np.ndarray] = []
    sample_full_mre: list[np.ndarray] = []
    sample_ordering: list[np.ndarray] = []
    mean = torch.as_tensor(mean_np, dtype=torch.float32, device=device_info.torch_device)
    std = torch.as_tensor(std_np, dtype=torch.float32, device=device_info.torch_device)
    if device_info.is_cuda:
        torch.cuda.synchronize(device_info.torch_device)
    started = time.perf_counter()
    with torch.no_grad():
        for xb, yb in loader:
            xb = xb.to(device_info.torch_device, non_blocking=True)
            yb = yb.to(device_info.torch_device, non_blocking=True)
            prediction_norm = forward_full_cell_model(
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
            relative_sum += float(np.sum(relative))
            count += int(diff.size)
            band_values = np.sum(relative, axis=(0, 1))
            per_band_sum = band_values if per_band_sum is None else per_band_sum + band_values
            per_band_count += int(diff.shape[0] * diff.shape[1])
            sample_mre.append(100.0 * np.mean(relative[..., 1:], axis=(1, 2)))
            sample_full_mre.append(100.0 * np.mean(relative, axis=(1, 2)))
            sample_ordering.append(np.mean(np.diff(pred_np, axis=-1) < 0.0, axis=(1, 2)))
            sample_offset += int(diff.shape[0])
    if device_info.is_cuda:
        torch.cuda.synchronize(device_info.torch_device)
    elapsed = time.perf_counter() - started
    if sample_offset != int(dataset_contract["test_count"]) or per_band_sum is None:
        raise RuntimeError(f"test sample count mismatch for {row['evaluation_id']}")
    sample_values = np.concatenate(sample_mre).astype(np.float64, copy=False)
    full_values = np.concatenate(sample_full_mre).astype(np.float64, copy=False)
    ordering_values = np.concatenate(sample_ordering).astype(np.float64, copy=False)
    metrics = {
        "test_bands_2_10_mre_pct": float(np.mean(sample_values)),
        "test_full_matrix_mre_pct": float(np.mean(full_values)),
        "test_mae": absolute / max(count, 1),
        "test_rmse": math.sqrt(squared / max(count, 1)),
        "test_ordering_violation_rate": float(np.mean(ordering_values)),
        "n_test": int(sample_values.size),
        "eval_time_s": elapsed,
        "inference_time_per_sample_ms": 1000.0 * elapsed / max(sample_values.size, 1),
        "throughput_samples_per_s": sample_values.size / max(elapsed, 1.0e-12),
    }
    if not all(math.isfinite(float(value)) for value in metrics.values()):
        raise RuntimeError(f"non-finite evaluation metrics: {row['evaluation_id']}")
    per_band = [
        {
            "evaluation_id": row["evaluation_id"],
            "band_one_based": index + 1,
            "mre_pct": float(100.0 * value / per_band_count),
        }
        for index, value in enumerate(per_band_sum)
    ]
    return metrics, per_band, indices, sample_values

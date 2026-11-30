"""Rank candidate tensors and construct secondary surrogate objectives.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import time
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.data import load_forward_dataset
from phc2d.inverse.config import GenerativeInverseConfig
from phc2d.inverse.runtime_support import _as_mapping
from phc2d.inverse.surrogate_runtime import build_surrogate
from phc2d.surrogates import predict_bands_torch
from phc2d.training import (
    ResolvedDeviceInfo,
    synchronize_device,
)


def relative_mre(prediction: np.ndarray, target: np.ndarray) -> np.ndarray:
    pred = np.asarray(prediction, dtype=np.float32)
    tgt = np.asarray(target, dtype=np.float32)
    tgt = np.broadcast_to(tgt, pred.shape)
    return np.abs(pred - tgt) / np.maximum(np.abs(tgt), 1.0e-8)


@lru_cache(maxsize=16)
def dataset_band_count(dataset_path: str) -> int:
    return int(getattr(load_forward_dataset(Path(dataset_path)), "nb", 0) or 0)


def surrogate_error_tensor(predictions: Any, target: Any, cfg: GenerativeInverseConfig, torch: Any) -> tuple[Any, dict[str, float]]:
    metric = str(cfg.ranking.get("error_metric", "full_mre")).lower()
    flat_pred = predictions.reshape(int(predictions.shape[0]), -1)
    target_broadcast = target.reshape(1, -1).expand_as(flat_pred)
    errors = torch.abs(flat_pred - target_broadcast) / torch.clamp(torch.abs(target_broadcast), min=1.0e-8)
    full_errors = errors.mean(dim=1)

    metrics: dict[str, float] = {
        "best_of_k_surrogate_mre_full": float(full_errors.min().detach().cpu().item())
        if int(full_errors.numel())
        else 0.0,
    }
    if metric not in {"bands_2_10_mre", "avg_mre_bands_2_10_pct", "bands2_10_mre"}:
        return full_errors, metrics

    nb = dataset_band_count(str(cfg.dataset_path))
    if nb < 2 or int(flat_pred.shape[1]) % nb != 0:
        metrics["ranking_metric_fallback_full_mre"] = 1.0
        return full_errors, metrics

    reshaped_pred = flat_pred.reshape(int(flat_pred.shape[0]), -1, nb)
    reshaped_target = target_broadcast.reshape(int(flat_pred.shape[0]), -1, nb)
    band_pred = reshaped_pred[:, :, 1:]
    band_target = reshaped_target[:, :, 1:]
    band_errors = torch.abs(band_pred - band_target) / torch.clamp(torch.abs(band_target), min=1.0e-8)
    candidate_errors = band_errors.reshape(int(flat_pred.shape[0]), -1).mean(dim=1)
    metrics["best_of_k_surrogate_mre_bands_2_10"] = float(candidate_errors.min().detach().cpu().item())
    metrics["ranking_band_range_start_one_based"] = 2.0
    metrics["ranking_band_range_end_one_based"] = float(nb)
    return candidate_errors, metrics


def rank_candidates_on_device(
    *,
    candidates: Any,
    surrogate: Any,
    target: Any,
    cfg: GenerativeInverseConfig,
    torch: Any,
    device_info: ResolvedDeviceInfo,
) -> tuple[dict[str, Any], dict[str, float]]:
    device = device_info.torch_device
    synchronize_device(device, torch_module=torch)
    start = time.perf_counter()
    predictions = predict_bands_torch(surrogate, candidates, no_grad=True)
    candidate_errors, metric_payload = surrogate_error_tensor(predictions, target, cfg, torch)
    ranked = torch.argsort(candidate_errors, stable=True)
    selected = ranked[: max(1, min(int(cfg.surrogate_top_m), int(ranked.numel())))]
    synchronize_device(device, torch_module=torch)
    elapsed = time.perf_counter() - start
    selected_predictions = predictions.index_select(0, selected)
    selected_errors = candidate_errors.index_select(0, selected)
    best_prediction = selected_predictions[0].reshape(-1)
    flat_target = target.reshape(-1)
    best_delta = best_prediction - flat_target
    best_abs = torch.abs(best_delta)
    best_rel = best_abs / torch.clamp(torch.abs(flat_target), min=1.0e-8)
    metrics = {
        "surrogate_ranking_time_s": float(elapsed),
        "inference_time_per_sample_ms": float((elapsed / max(int(candidates.shape[0]), 1)) * 1000.0),
        "best_of_k_surrogate_mre": float(selected_errors.min().detach().cpu().item()) if int(selected_errors.numel()) else 0.0,
        **metric_payload,
    }
    payload = {
        "ranked_indices": ranked.detach().cpu().numpy().astype(np.int64),
        "selected_indices": selected.detach().cpu().numpy().astype(np.int64),
        "selected_predictions": selected_predictions.detach().cpu().numpy().astype(np.float32),
        "selected_errors": selected_errors.detach().cpu().numpy().astype(np.float32),
        "best_prediction": best_prediction.detach().cpu().numpy().astype(np.float32),
        "best_per_band_mre_pct": (best_rel * 100.0).detach().cpu().numpy().astype(np.float64),
        "best_per_band_mae": best_abs.detach().cpu().numpy().astype(np.float64),
        "best_per_band_rmse": torch.sqrt(torch.square(best_delta)).detach().cpu().numpy().astype(np.float64),
    }
    return payload, metrics


def objective_secondary_surrogate_config(cfg: GenerativeInverseConfig, objective: Mapping[str, Any]) -> dict[str, Any]:
    secondary = _as_mapping(objective.get("secondary_surrogate"))
    if not secondary:
        secondary = _as_mapping(objective.get("cross_surrogate"))
    return secondary


def build_objective_secondary_surrogate(
    cfg: GenerativeInverseConfig,
    objective: Mapping[str, Any],
    *,
    input_dim: int,
    target_shape: tuple[int, ...],
    torch: Any,
    device: Any,
) -> Any | None:
    secondary_cfg = objective_secondary_surrogate_config(cfg, objective)
    cross_weight = float(objective.get("cross_surrogate_weight", 0.0) or 0.0)
    if not secondary_cfg:
        if cross_weight:
            raise ValueError(
                "cross-surrogate objective requires inverse.ranking.objective.secondary_surrogate "
                "with a resolvable frozen forward/query checkpoint"
            )
        return None
    secondary_parent = replace(cfg, surrogate=secondary_cfg)
    try:
        return build_surrogate(
            secondary_parent,
            input_dim=input_dim,
            target_shape=target_shape,
            torch=torch,
            device=device,
        )
    except ValueError as exc:
        raise ValueError(
            "cross-surrogate objective could not build secondary surrogate; "
            "check inverse.ranking.objective.secondary_surrogate checkpoint fields"
        ) from exc

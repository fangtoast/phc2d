"""Construct and score configured single- or multi-surrogate strategies.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import time
from dataclasses import replace
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.inverse.config import GenerativeInverseConfig
from phc2d.inverse.generative.surrogate_ranking import surrogate_error_tensor
from phc2d.inverse.runtime_support import _as_mapping
from phc2d.inverse.surrogate_runtime import build_surrogate
from phc2d.surrogates import predict_bands_torch
from phc2d.training import (
    ResolvedDeviceInfo,
    synchronize_device,
)


def strategy_id(strategy: Mapping[str, Any], index: int) -> str:
    explicit = str(strategy.get("id", strategy.get("name", ""))).strip()
    if explicit:
        return explicit
    kind = str(strategy.get("kind", "surrogate")).strip() or "surrogate"
    model = str(strategy.get("model_name", "")).strip()
    input_repr = str(strategy.get("input_repr", "")).strip()
    parts = [kind]
    if model:
        parts.append(model)
    if input_repr:
        parts.append(input_repr)
    parts.append(str(index))
    return "_".join(parts)


def rerank_strategy_specs(cfg: GenerativeInverseConfig) -> list[dict[str, Any]]:
    rerank_cfg = _as_mapping(cfg.rerank)
    strategies = rerank_cfg.get("strategies")
    if not isinstance(strategies, list) or not strategies:
        base = dict(cfg.surrogate)
        base.setdefault("id", "configured_surrogate")
        strategies = [base]
    resolved: list[dict[str, Any]] = []
    for index, item in enumerate(strategies):
        if not isinstance(item, Mapping):
            raise TypeError("rerank.strategies entries must be mappings")
        strategy = dict(item)
        strategy["id"] = strategy_id(strategy, index)
        resolved.append(strategy)
    return resolved


def strategy_components(strategy: Mapping[str, Any]) -> list[dict[str, Any]]:
    kind = str(strategy.get("kind", "")).strip().lower()
    if kind == "hybrid":
        raw_components = strategy.get("components")
        if not isinstance(raw_components, list) or not raw_components:
            raise ValueError(f"Hybrid strategy {strategy.get('id')} requires non-empty components")
        components: list[dict[str, Any]] = []
        for raw_component in raw_components:
            if not isinstance(raw_component, Mapping):
                raise TypeError("Hybrid strategy components must be mappings")
            component = dict(raw_component)
            component.setdefault("weight", 1.0)
            components.append(component)
        return components
    component = dict(strategy)
    component.setdefault("weight", 1.0)
    return [component]


def component_surrogate_cfg(component: Mapping[str, Any]) -> dict[str, Any]:
    nested = component.get("surrogate")
    if isinstance(nested, Mapping):
        surrogate_cfg = dict(nested)
    else:
        surrogate_cfg = dict(component)
    for key in ("id", "name", "weight", "components", "ranking"):
        surrogate_cfg.pop(key, None)
    return surrogate_cfg


def error_bundle(
    predictions: Any,
    target: Any,
    *,
    target_shape: tuple[int, int],
    torch: Any,
) -> dict[str, Any]:
    flat_pred = predictions.reshape(int(predictions.shape[0]), -1)
    flat_target = target.reshape(1, -1).expand_as(flat_pred)
    delta = flat_pred - flat_target
    rel = torch.abs(delta) / torch.clamp(torch.abs(flat_target), min=1.0e-8)
    abs_delta = torch.abs(delta)
    squared_delta = torch.square(delta)
    nk, nb = int(target_shape[0]), int(target_shape[1])
    rel_matrix = rel.reshape(int(flat_pred.shape[0]), nk, nb)
    abs_matrix = abs_delta.reshape(int(flat_pred.shape[0]), nk, nb)
    sq_matrix = squared_delta.reshape(int(flat_pred.shape[0]), nk, nb)
    bands_1_n = rel_matrix.reshape(int(flat_pred.shape[0]), -1).mean(dim=1)
    if nb >= 2:
        bands_2_n = rel_matrix[:, :, 1:].reshape(int(flat_pred.shape[0]), -1).mean(dim=1)
    else:
        bands_2_n = bands_1_n
    return {
        "bands_1_n": bands_1_n,
        "bands_2_n": bands_2_n,
        "full": bands_1_n,
        "per_band_mre": rel_matrix.mean(dim=1),
        "per_band_mae": abs_matrix.mean(dim=1),
        "per_band_rmse": torch.sqrt(sq_matrix.mean(dim=1)),
    }


def build_rerank_strategy(
    cfg: GenerativeInverseConfig,
    strategy: Mapping[str, Any],
    *,
    candidate_dim: int,
    target_shape: tuple[int, int],
    torch: Any,
    device: Any,
) -> dict[str, Any]:
    components: list[dict[str, Any]] = []
    for raw_component in strategy_components(strategy):
        component_cfg = component_surrogate_cfg(raw_component)
        ranking_cfg = dict(cfg.ranking)
        if isinstance(strategy.get("ranking"), Mapping):
            ranking_cfg.update(dict(strategy["ranking"]))
        if isinstance(raw_component.get("ranking"), Mapping):
            ranking_cfg.update(dict(raw_component["ranking"]))
        component_inverse_cfg = replace(cfg, surrogate=component_cfg, ranking=ranking_cfg)
        surrogate = build_surrogate(
            component_inverse_cfg,
            input_dim=candidate_dim,
            target_shape=target_shape,
            torch=torch,
            device=device,
        )
        components.append(
            {
                "weight": float(raw_component.get("weight", 1.0)),
                "cfg": component_inverse_cfg,
                "surrogate": surrogate,
                "surrogate_cfg": component_cfg,
            }
        )
    return {
        "id": str(strategy["id"]),
        "kind": str(strategy.get("kind", "surrogate")),
        "components": components,
        "raw": dict(strategy),
    }


def rank_with_rerank_strategy(
    *,
    candidates: Any,
    target: Any,
    strategy: Mapping[str, Any],
    target_shape: tuple[int, int],
    top_m: int,
    torch: Any,
    device_info: ResolvedDeviceInfo,
) -> tuple[dict[str, Any], dict[str, float], list[dict[str, Any]]]:
    device = device_info.torch_device
    synchronize_device(device, torch_module=torch)
    start = time.perf_counter()
    combined_errors = None
    weighted_predictions = None
    total_weight = 0.0
    component_rows: list[dict[str, Any]] = []
    for component in strategy["components"]:
        weight = float(component["weight"])
        if weight <= 0.0:
            continue
        component_cfg = component["cfg"]
        surrogate = component["surrogate"]
        predictions = predict_bands_torch(surrogate, candidates, no_grad=True)
        candidate_errors, metric_payload = surrogate_error_tensor(predictions, target, component_cfg, torch)
        flat_predictions = predictions.reshape(int(predictions.shape[0]), -1)
        combined_errors = candidate_errors * weight if combined_errors is None else combined_errors + candidate_errors * weight
        weighted_predictions = (
            flat_predictions * weight
            if weighted_predictions is None
            else weighted_predictions + flat_predictions * weight
        )
        total_weight += weight
        component_rows.append(
            {
                "strategy_id": str(strategy["id"]),
                "component_kind": str(component["surrogate_cfg"].get("kind", "")),
                "component_model_name": str(component["surrogate_cfg"].get("model_name", "")),
                "component_input_repr": str(component["surrogate_cfg"].get("input_repr", "")),
                "component_weight": weight,
                "checkpoint_path": str(getattr(surrogate, "checkpoint_path", "")),
                **{key: float(value) for key, value in metric_payload.items() if isinstance(value, (int, float))},
            }
        )
    if combined_errors is None or weighted_predictions is None or total_weight <= 0.0:
        raise ValueError(f"Strategy {strategy['id']} did not produce any positive-weight component scores")

    combined_errors = combined_errors / float(total_weight)
    weighted_predictions = weighted_predictions / float(total_weight)
    ranked = torch.argsort(combined_errors, stable=True)
    selected = ranked[: max(1, min(int(top_m), int(ranked.numel())))]
    synchronize_device(device, torch_module=torch)
    elapsed = time.perf_counter() - start

    selected_predictions = weighted_predictions.index_select(0, selected)
    selected_errors = combined_errors.index_select(0, selected)
    errors = error_bundle(weighted_predictions, target, target_shape=target_shape, torch=torch)
    selected_bands_1_n = errors["bands_1_n"].index_select(0, selected)
    selected_bands_2_n = errors["bands_2_n"].index_select(0, selected)
    metrics = {
        "surrogate_ranking_time_s": float(elapsed),
        "inference_time_per_sample_ms": float((elapsed / max(int(candidates.shape[0]), 1)) * 1000.0),
        "best_of_k_surrogate_mre": float(selected_errors.min().detach().cpu().item())
        if int(selected_errors.numel())
        else 0.0,
        "best_of_k_surrogate_mre_bands_2_10": float(selected_bands_2_n.min().detach().cpu().item())
        if int(selected_bands_2_n.numel())
        else 0.0,
        "best_of_k_surrogate_mre_bands_1_10": float(selected_bands_1_n.min().detach().cpu().item())
        if int(selected_bands_1_n.numel())
        else 0.0,
        "best_of_k_surrogate_mre_full": float(selected_bands_1_n.min().detach().cpu().item())
        if int(selected_bands_1_n.numel())
        else 0.0,
        "best_of_k_surrogate_mre_bands_2_10_pct": float(selected_bands_2_n.min().detach().cpu().item() * 100.0)
        if int(selected_bands_2_n.numel())
        else 0.0,
        "best_of_k_surrogate_mre_bands_1_10_pct": float(selected_bands_1_n.min().detach().cpu().item() * 100.0)
        if int(selected_bands_1_n.numel())
        else 0.0,
    }
    payload = {
        "ranked_indices": ranked.detach().cpu().numpy().astype(np.int64),
        "selected_indices": selected.detach().cpu().numpy().astype(np.int64),
        "selected_predictions": selected_predictions.reshape(int(selected_predictions.shape[0]), *target_shape)
        .detach()
        .cpu()
        .numpy()
        .astype(np.float32),
        "selected_errors": selected_errors.detach().cpu().numpy().astype(np.float32),
        "best_prediction": selected_predictions[0].reshape(*target_shape).detach().cpu().numpy().astype(np.float32),
        "best_per_band_mre_pct": (errors["per_band_mre"].index_select(0, selected[:1])[0] * 100.0)
        .detach()
        .cpu()
        .numpy()
        .astype(np.float64),
        "best_per_band_mae": errors["per_band_mae"].index_select(0, selected[:1])[0]
        .detach()
        .cpu()
        .numpy()
        .astype(np.float64),
        "best_per_band_rmse": errors["per_band_rmse"].index_select(0, selected[:1])[0]
        .detach()
        .cpu()
        .numpy()
        .astype(np.float64),
    }
    return payload, metrics, component_rows


def selection_overlap(a: list[int], b: list[int]) -> float:
    left = set(int(item) for item in a)
    right = set(int(item) for item in b)
    union = left | right
    if not union:
        return 0.0
    return float(len(left & right) / len(union))

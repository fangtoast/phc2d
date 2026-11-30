"""Candidate geometry filters for NumPy pools and differentiable Torch batches.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from phc2d.inverse.candidates import (
    CandidateBatch,
    separated_candidate_indices,
)
from phc2d.inverse.config import GenerativeInverseConfig
from phc2d.inverse.runtime_support import _as_mapping


def apply_filters(
    batch: CandidateBatch,
    cfg: GenerativeInverseConfig,
) -> tuple[CandidateBatch, dict[str, float]]:
    arr = batch.candidates
    mins, maxs = cfg.candidate_value_range
    within = np.isfinite(arr).all(axis=tuple(range(1, arr.ndim)))
    within &= (arr >= float(mins)).all(axis=tuple(range(1, arr.ndim)))
    within &= (arr <= float(maxs)).all(axis=tuple(range(1, arr.ndim)))

    min_fill = float(cfg.morphology_filters.get("min_fill_fraction", 0.0))
    max_fill = float(cfg.morphology_filters.get("max_fill_fraction", 1.0))
    fill = np.array([float(np.mean(np.asarray(item) >= cfg.threshold)) for item in arr], dtype=np.float32)
    within &= (fill >= min_fill) & (fill <= max_fill)

    if not bool(np.any(within)):
        within = np.zeros(arr.shape[0], dtype=bool)
        within[0] = True

    idx = np.where(within)[0]
    separation_cfg = _as_mapping(cfg.candidate_separation)
    separation_enabled = bool(separation_cfg.get("enabled", False))
    deduplicate_binary = bool(separation_cfg.get("deduplicate_binary", False))
    raw_min_hamming = separation_cfg.get("min_hamming", 0.0)
    if isinstance(raw_min_hamming, str):
        normalized = raw_min_hamming.strip().lower()
        if normalized in {
            "auto",
            "auto_1_over_dim",
            "auto_1_over_geometry_dof_count",
            "one_bit",
            "1/candidate_dim",
        }:
            min_hamming = 1.0 / float(max(int(arr.reshape(int(arr.shape[0]), -1).shape[1]), 1))
        else:
            raise ValueError(f"Unsupported inverse.candidate_separation.min_hamming: {raw_min_hamming!r}")
    else:
        min_hamming = float(raw_min_hamming or 0.0)
    if separation_enabled or deduplicate_binary or min_hamming > 0.0:
        local_idx = separated_candidate_indices(
            arr[idx],
            threshold=cfg.threshold,
            deduplicate_binary=deduplicate_binary or separation_enabled,
            min_hamming=min_hamming,
        )
        idx = idx[local_idx]
    filtered = CandidateBatch(
        target_id=batch.target_id,
        condition=batch.condition,
        rho_candidates=arr[idx] if batch.candidate_kind == "rho_candidates" else None,
        grid_candidates=arr[idx] if batch.candidate_kind == "grid_candidates" else None,
        input_repr=batch.input_repr,
        metadata=[dict(item) for item in [batch.metadata[int(i)] for i in idx]],
    )
    metrics = {
        "filter_pass_ratio": float(idx.size / max(arr.shape[0], 1)),
        "candidate_count_raw": float(arr.shape[0]),
        "candidate_count_filtered": float(filtered.n_candidates),
        "candidate_separation_enabled": float(bool(separation_enabled or deduplicate_binary or min_hamming > 0.0)),
        "candidate_separation_deduplicate_binary": float(bool(deduplicate_binary or separation_enabled)),
        "candidate_separation_min_hamming": float(min_hamming),
    }
    return filtered, metrics


def filter_candidate_tensor(raw: Any, cfg: GenerativeInverseConfig, torch: Any) -> tuple[Any, dict[str, float], np.ndarray]:
    lo, hi = cfg.candidate_value_range
    flat = raw.reshape(int(raw.shape[0]), -1)
    within = torch.isfinite(flat).all(dim=1)
    within = within & (flat >= float(lo)).all(dim=1) & (flat <= float(hi)).all(dim=1)
    fill = (flat >= float(cfg.threshold)).to(dtype=torch.float32).mean(dim=1)
    min_fill = float(cfg.morphology_filters.get("min_fill_fraction", 0.0))
    max_fill = float(cfg.morphology_filters.get("max_fill_fraction", 1.0))
    within = within & (fill >= min_fill) & (fill <= max_fill)
    if not bool(torch.any(within).item()):
        within = torch.zeros_like(within, dtype=torch.bool)
        within[0] = True
    idx = torch.nonzero(within, as_tuple=False).flatten()
    filtered = raw.index_select(0, idx)
    separation_cfg = _as_mapping(cfg.candidate_separation)
    separation_enabled = bool(separation_cfg.get("enabled", False))
    deduplicate_binary = bool(separation_cfg.get("deduplicate_binary", False))
    raw_min_hamming = separation_cfg.get("min_hamming", 0.0)
    if isinstance(raw_min_hamming, str):
        normalized = raw_min_hamming.strip().lower()
        if normalized in {
            "auto",
            "auto_1_over_dim",
            "auto_1_over_geometry_dof_count",
            "one_bit",
            "1/candidate_dim",
        }:
            min_hamming = 1.0 / float(max(int(flat.shape[1]), 1))
        else:
            raise ValueError(f"Unsupported inverse.candidate_separation.min_hamming: {raw_min_hamming!r}")
    else:
        min_hamming = float(raw_min_hamming or 0.0)
    if separation_enabled or deduplicate_binary or min_hamming > 0.0:
        local_idx_np = separated_candidate_indices(
            filtered.detach().cpu().numpy(),
            threshold=cfg.threshold,
            deduplicate_binary=deduplicate_binary or separation_enabled,
            min_hamming=min_hamming,
        )
        local_idx = torch.as_tensor(local_idx_np, dtype=torch.long, device=idx.device)
        idx = idx.index_select(0, local_idx)
        filtered = filtered.index_select(0, local_idx)
    metrics = {
        "filter_pass_ratio": float(idx.numel() / max(int(raw.shape[0]), 1)),
        "candidate_count_raw": float(int(raw.shape[0])),
        "candidate_count_filtered": float(int(filtered.shape[0])),
        "candidate_separation_enabled": float(bool(separation_enabled or deduplicate_binary or min_hamming > 0.0)),
        "candidate_separation_deduplicate_binary": float(bool(deduplicate_binary or separation_enabled)),
        "candidate_separation_min_hamming": float(min_hamming),
    }
    return filtered, metrics, idx.detach().cpu().numpy().astype(np.int64)

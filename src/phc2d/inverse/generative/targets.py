"""Resolve frozen inverse targets from the configured dataset and split."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.data import load_forward_dataset
from phc2d.inverse.config import GenerativeInverseConfig


def load_targets(
    cfg: GenerativeInverseConfig,
) -> tuple[np.ndarray, np.ndarray, int, list[dict[str, Any]]]:
    bundle = load_forward_dataset(cfg.dataset_path)
    split = str(cfg.target_split).strip().lower()
    if split in {"train", "idx_train"}:
        indices = bundle.idx_train
    elif split in {"val", "validation", "idx_val"}:
        indices = bundle.idx_val
    elif split in {"test", "idx_test"}:
        indices = bundle.idx_test
    else:
        raise ValueError(f"Unknown target split '{cfg.target_split}'")
    if len(indices) == 0:
        raise ValueError(f"No data for split '{split}' in {cfg.dataset_path}")
    indices = np.asarray(indices, dtype=np.int64)
    split_indices = indices.copy()
    if cfg.target_manifest_path is not None:
        manifest_path = Path(cfg.target_manifest_path)
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest_indices = payload.get("target_indices")
        if not isinstance(manifest_indices, list) or not manifest_indices:
            raise ValueError(f"target manifest has no target_indices: {manifest_path}")
        indices = np.asarray([int(item) for item in manifest_indices], dtype=np.int64)
        if int(np.unique(indices).size) != int(indices.size):
            raise ValueError(f"target manifest contains duplicate indices: {manifest_path}")
        split_set = {int(item) for item in split_indices}
        if any(int(item) not in split_set for item in indices):
            raise ValueError(
                f"target manifest contains an index outside split '{split}': {manifest_path}"
            )
        manifest_split = str(payload.get("dataset_split", "")).strip().lower()
        if manifest_split and manifest_split not in {split, "validation" if split == "val" else split}:
            raise ValueError(
                f"target manifest split mismatch: manifest={manifest_split!r}, config={split!r}"
            )
    elif cfg.target_limit is not None and int(cfg.target_limit) < int(indices.size):
        limit = int(cfg.target_limit)
        if cfg.target_selection_seed is None:
            indices = indices[:limit]
        else:
            rng = np.random.default_rng(int(cfg.target_selection_seed))
            selected = rng.choice(indices, size=limit, replace=False)
            indices = np.asarray(sorted(int(item) for item in selected), dtype=np.int64)
    if cfg.target_limit is not None and int(indices.size) > int(cfg.target_limit):
        raise ValueError(
            "target_limit cannot truncate an explicit target manifest; "
            "use a manifest with the intended target count"
        )
    candidate_dim = int(np.asarray(bundle.rho, dtype=np.float32).reshape(int(bundle.rho.shape[0]), -1).shape[1])
    dataset_id = Path(cfg.dataset_path).stem
    target_metadata: list[dict[str, Any]] = []
    for index in indices:
        idx = int(index)
        metadata = dict(bundle.metadata[idx]) if idx < len(bundle.metadata) and isinstance(bundle.metadata[idx], dict) else {}
        metadata.setdefault("dataset_id", dataset_id)
        target_metadata.append(metadata)
    return (
        np.asarray(indices, dtype=np.int64),
        np.asarray(bundle.Wh, dtype=np.float32),
        int(candidate_dim),
        target_metadata,
    )

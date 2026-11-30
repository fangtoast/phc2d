"""Full-cell inverse variant datasets and train/validation tensor splits.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import (
    Any,
    Sequence,
)

import numpy as np

from phc2d.data.full_cell import (
    FULL_CELL_SCHEMA_VERSION,
    FullCellStructureSpec,
)
from phc2d.inverse.generative.full_cell.codec import (
    FULL_CELL_VARIANTS,
    FullCellAnalyticCodec,
    fit_full_cell_analytic_codecs,
    full_cell_variant_id,
)


def decode_text(value: Any) -> str:
    return value.decode("utf-8") if isinstance(value, bytes) else str(value)


@dataclass(frozen=True)
class FullCellInverseVariantDataset:
    """One variant aligned to global HDF5 rows and frozen route normalization."""

    dataset_path: Path
    variant_id: str
    structures: tuple[FullCellStructureSpec, ...]
    global_indices: np.ndarray
    Wh: np.ndarray
    encoded_parameters: np.ndarray
    idx_train: np.ndarray
    idx_val: np.ndarray
    idx_test: np.ndarray
    condition_mean: np.ndarray
    condition_std: np.ndarray
    codec: FullCellAnalyticCodec

    def normalized_conditions(self, local_indices: Sequence[int] | np.ndarray) -> np.ndarray:
        """Return flattened route-normalized Wh conditions for local rows."""

        indices = np.asarray(local_indices, dtype=np.int64).reshape(-1)
        values = (self.Wh[indices] - self.condition_mean) / self.condition_std
        return np.asarray(values, dtype=np.float32).reshape(int(indices.size), -1)


def load_full_cell_inverse_variant_datasets(
    path: str | Path,
    *,
    variants: Sequence[str] | None = None,
    require_production_contract: bool = True,
) -> dict[str, FullCellInverseVariantDataset]:
    """Load all requested variants without reading stored raster datasets."""

    try:
        import h5py
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError("h5py is required for full-cell inverse training data") from exc

    source = Path(path)
    requested = tuple(str(item) for item in (variants or FULL_CELL_VARIANTS))
    unknown = sorted(set(requested) - set(FULL_CELL_VARIANTS))
    if unknown:
        raise ValueError(f"Unknown full-cell inverse variants: {', '.join(unknown)}")
    with h5py.File(source, "r") as handle:
        if str(handle.attrs.get("schema_version", "")) != FULL_CELL_SCHEMA_VERSION:
            raise ValueError(f"Not a phc2d full-cell v1 HDF5 dataset: {source}")
        required = {"structure_json", "Wh", "idx_train", "idx_val", "idx_test"}
        missing = sorted(required - set(handle.keys()))
        if missing:
            raise ValueError(f"Full-cell HDF5 is missing fields {missing}: {source}")
        structures = tuple(
            FullCellStructureSpec.from_mapping(json.loads(decode_text(value)))
            for value in handle["structure_json"][:]
        )
        wh = np.asarray(handle["Wh"], dtype=np.float32)
        split_global = {
            "train": np.asarray(handle["idx_train"], dtype=np.int64),
            "val": np.asarray(handle["idx_val"], dtype=np.int64),
            "test": np.asarray(handle["idx_test"], dtype=np.int64),
        }
    if wh.ndim != 3 or wh.shape[0] != len(structures):
        raise ValueError("Full-cell Wh must have shape [n_structures, n_k_points, n_bands]")
    merged = np.concatenate(tuple(split_global.values()))
    if sorted(int(item) for item in merged) != list(range(len(structures))):
        raise ValueError("Full-cell train/val/test indices must partition all structures")

    route_train = wh[split_global["train"]]
    condition_mean = np.mean(route_train, axis=0, dtype=np.float64).astype(np.float32)
    condition_std = np.std(route_train, axis=0, dtype=np.float64).astype(np.float32)
    condition_std = np.maximum(condition_std, np.float32(1.0e-6))
    variant_labels = np.asarray([full_cell_variant_id(item) for item in structures], dtype=object)
    datasets: dict[str, FullCellInverseVariantDataset] = {}
    for variant in requested:
        global_indices = np.flatnonzero(variant_labels == variant).astype(np.int64)
        if global_indices.size == 0:
            continue
        global_to_local = {int(global_index): local for local, global_index in enumerate(global_indices)}
        local_splits = {
            name: np.asarray(
                [global_to_local[int(index)] for index in indices if int(index) in global_to_local],
                dtype=np.int64,
            )
            for name, indices in split_global.items()
        }
        variant_structures = tuple(structures[int(index)] for index in global_indices)
        train_structures = tuple(variant_structures[int(index)] for index in local_splits["train"])
        codec = fit_full_cell_analytic_codecs(
            train_structures,
            require_all_variants=False,
            require_production_contract=require_production_contract,
        )[variant]
        encoded = codec.encode_many(variant_structures).astype(np.float32)
        datasets[variant] = FullCellInverseVariantDataset(
            dataset_path=source,
            variant_id=variant,
            structures=variant_structures,
            global_indices=global_indices,
            Wh=np.asarray(wh[global_indices], dtype=np.float32),
            encoded_parameters=encoded,
            idx_train=local_splits["train"],
            idx_val=local_splits["val"],
            idx_test=local_splits["test"],
            condition_mean=condition_mean,
            condition_std=condition_std,
            codec=codec,
        )
    return datasets


def split_tensors(data, batch_size, torch):
    """Prepare train and validation tensors without reading test targets."""
    train_conditions = torch.as_tensor(
        data.normalized_conditions(data.idx_train),
        dtype=torch.float32,
    )
    train_targets = torch.as_tensor(data.encoded_parameters[data.idx_train], dtype=torch.float32)
    val_conditions = torch.as_tensor(
        data.normalized_conditions(data.idx_val),
        dtype=torch.float32,
    )
    val_targets = torch.as_tensor(data.encoded_parameters[data.idx_val], dtype=torch.float32)
    if int(train_conditions.shape[0]) < batch_size or int(val_conditions.shape[0]) == 0:
        raise ValueError("Stage-A train/validation split is too small for the configured batches")
    return train_conditions, train_targets, val_conditions, val_targets

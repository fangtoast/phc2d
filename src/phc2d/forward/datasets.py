"""HDF5 samples, dataset splits and target normalization for full-cell forward models.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.sampling import select_nested_sample_indices


def split_index_hash(values: np.ndarray) -> str:
    return hashlib.sha256(np.asarray(values, dtype=np.int64).tobytes()).hexdigest()


def select_full_cell_train_indices(
    idx_train: np.ndarray,
    sample_ids: Sequence[str],
    *,
    train_size: int,
    salt: str,
) -> np.ndarray:
    """Select a deterministic nested subset using stable sample-ID hashes."""

    return select_nested_sample_indices(
        idx_train,
        sample_ids,
        size=train_size,
        salt=salt,
    )


class FullCellH5Dataset:
    """Worker-safe, read-only HDF5 sample adapter."""

    def __init__(
        self,
        path: Path,
        indices: np.ndarray,
        *,
        grid_field: str,
        layout: str,
        sampling: str,
        threshold: float | None,
        target_mean: np.ndarray,
        target_std: np.ndarray,
        cache_in_memory: bool = False,
    ) -> None:
        self.path = Path(path)
        self.indices = np.asarray(indices, dtype=np.int64)
        self.grid_field = str(grid_field)
        self.layout = str(layout)
        self.sampling = str(sampling)
        self.threshold = threshold
        self.target_mean = np.asarray(target_mean, dtype=np.float32)
        self.target_std = np.asarray(target_std, dtype=np.float32)
        self._handle: Any | None = None
        self._cached = None
        if cache_in_memory:
            import h5py

            order = np.argsort(self.indices)
            inverse = np.argsort(order)
            with h5py.File(self.path, "r") as handle:
                self._cached = tuple(
                    np.asarray(handle[field][self.indices[order]], dtype=np.float32)[inverse]
                    for field in (self.grid_field, "Wh")
                )

    def __len__(self) -> int:
        return int(self.indices.size)

    def __getitem__(self, position: int) -> tuple[np.ndarray, np.ndarray]:
        if self._cached is not None:
            x, y = (array[int(position)] for array in self._cached)
        else:
            if self._handle is None:
                import h5py

                self._handle = h5py.File(self.path, "r")
            index = int(self.indices[int(position)])
            x = np.asarray(self._handle[self.grid_field][index], dtype=np.float32)
            y = np.asarray(self._handle["Wh"][index], dtype=np.float32)
        if self.sampling == "deterministic_threshold":
            x = (x >= float(self.threshold)).astype(np.float32)
        if self.layout == "flat":
            x = x.reshape(-1, order="C")
        y = (y - self.target_mean) / self.target_std
        return x, y

    def __del__(self) -> None:  # pragma: no cover - worker process lifecycle
        if self._handle is not None:
            self._handle.close()


def read_full_cell_contract(resolved: Mapping[str, Any]) -> dict[str, Any]:
    """Resolve HDF5 shapes, split identities and train-subset normalization."""

    import h5py

    dataset = dict(resolved["dataset"])
    representation = dict(resolved["representation"])
    training = dict(resolved["training"])
    path = Path(str(dataset["path"]))
    grid_field = str(dataset.get("grid_field", "material_weight_grid_64"))
    with h5py.File(path, "r") as handle:
        required = {grid_field, "Wh", "idx_train", "idx_val", "idx_test"}
        missing = sorted(required.difference(handle.keys()))
        if missing:
            raise KeyError(f"full-cell HDF5 missing required fields: {missing}")
        idx_train = np.asarray(handle["idx_train"], dtype=np.int64)
        idx_val = np.asarray(handle["idx_val"], dtype=np.int64)
        idx_test = np.asarray(handle["idx_test"], dtype=np.int64)
        sorted_train = np.sort(idx_train)
        total_samples = int(handle["Wh"].shape[0])
        train_size = int(training.get("train_size", sorted_train.size))
        subset_salt = str(training.get("train_subset_salt", "phc2d-full-cell-50k-v1"))
        full_dataset_final_fit = False
        if train_size < int(sorted_train.size):
            if "sample_id" not in handle:
                raise KeyError("nested train subsets require the HDF5 sample_id field")
            sample_ids = np.asarray(handle["sample_id"][sorted_train]).astype("U").tolist()
            selected_train = select_full_cell_train_indices(
                sorted_train,
                sample_ids,
                train_size=train_size,
                salt=subset_salt,
            )
        elif train_size == int(sorted_train.size):
            selected_train = sorted_train
        elif train_size == total_samples:
            selected_train = np.arange(total_samples, dtype=np.int64)
            full_dataset_final_fit = True
        else:
            raise ValueError(
                f"training.train_size={train_size} must not exceed idx_train size "
                f"{sorted_train.size} unless it equals the full dataset size {total_samples}"
            )
        grid_shape = tuple(int(v) for v in handle[grid_field].shape[1:])
        target_shape = tuple(int(v) for v in handle["Wh"].shape[1:])
        y_train = np.asarray(handle["Wh"][selected_train], dtype=np.float32)
        k_points = np.asarray(handle["k_points"], dtype=np.float32) if "k_points" in handle else None
        schema_version = str(handle.attrs.get("schema_version", ""))
    if len(grid_shape) != 2 or len(target_shape) != 2:
        raise ValueError(f"unexpected grid/target shapes: {grid_shape}, {target_shape}")
    if k_points is not None and k_points.shape != (target_shape[0], 2):
        raise ValueError(
            f"k_points shape {tuple(k_points.shape)} does not match target k-axis {target_shape[0]}"
        )
    expected_resolution = int(representation.get("resolution", grid_shape[0]))
    if grid_shape != (expected_resolution, expected_resolution):
        raise ValueError(f"grid field shape {grid_shape} does not match resolution {expected_resolution}")
    hashes = {
        "dataset_sha256": str(dataset.get("expected_dataset_sha256") or file_sha256(path)),
        "idx_train_hash": split_index_hash(idx_train),
        "idx_val_hash": split_index_hash(idx_val),
        "idx_test_hash": split_index_hash(idx_test),
    }
    for key, actual in hashes.items():
        expected = dataset.get(f"expected_{key}")
        if expected and str(expected) != actual:
            raise ValueError(f"{key} mismatch: {actual} != {expected}")
    target_mean = np.mean(y_train, axis=0, dtype=np.float64).astype(np.float32)
    target_std = np.std(y_train, axis=0, dtype=np.float64).astype(np.float32)
    target_std = np.maximum(target_std, np.float32(1.0e-6))
    return {
        "path": path,
        "grid_field": grid_field,
        "grid_shape": grid_shape,
        "target_shape": target_shape,
        "schema_version": schema_version,
        "idx_train": idx_train,
        "selected_train": selected_train,
        "train_subset_hash": split_index_hash(selected_train),
        "train_subset_salt": subset_salt,
        "idx_val": idx_val,
        "idx_test": idx_test,
        "full_dataset_final_fit": full_dataset_final_fit,
        "validation_overlap_count": int(np.intersect1d(selected_train, idx_val).size),
        "test_overlap_count": int(np.intersect1d(selected_train, idx_test).size),
        "target_mean": target_mean,
        "target_std": target_std,
        "k_points": k_points,
        "k_points_sha256": (
            hashlib.sha256(np.ascontiguousarray(k_points).tobytes()).hexdigest()
            if k_points is not None
            else None
        ),
        **hashes,
    }

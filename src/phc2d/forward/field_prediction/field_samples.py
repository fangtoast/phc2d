"""Reference eigenfields, periodic sample grids and train-only dense frequency supervision.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

ROOT = Path(__file__).resolve().parents[4]


@dataclass(frozen=True)
class FieldEigenData:
    grid: np.ndarray
    context: np.ndarray
    target: np.ndarray
    frequency: np.ndarray
    epsilon: np.ndarray
    k_point: np.ndarray
    dx: np.ndarray
    dy: np.ndarray
    record_id: np.ndarray
    source_id: np.ndarray
    split: np.ndarray
    indices: dict[str, np.ndarray]
    dataset_hash: str
    field_shape: tuple[int, int]


@dataclass(frozen=True)
class DenseFrequencyData:
    """Train-only dense-k frequency contexts bound to B3 source structures."""

    source_grid: np.ndarray
    source_epsilon: np.ndarray
    source_index: np.ndarray
    context: np.ndarray
    frequency: np.ndarray
    source_ids: np.ndarray
    v2_dataset_hash: str
    k_path_hash: str


def file_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def decode_text(values: np.ndarray) -> np.ndarray:
    return np.asarray([value.decode("utf-8") if isinstance(value, bytes) else str(value) for value in values])


def complex_to_active_channels(values: np.ndarray) -> np.ndarray:
    """Encode complex ``Ex/Ey/Hz`` as real channels without inactive TE zeros."""

    array = np.asarray(values)
    if array.ndim != 4 or array.shape[-1] != 3:
        raise ValueError("Active TE values must have shape (sample, nx, ny, 3).")
    return np.concatenate((array.real, array.imag), axis=-1).transpose(0, 3, 1, 2).astype(np.float32)


def active_channels_to_complex(values: np.ndarray) -> np.ndarray:
    array = np.asarray(values)
    if array.ndim != 4 or array.shape[1] != 6:
        raise ValueError("Active TE channels must have shape (sample, 6, nx, ny).")
    moved = array.transpose(0, 2, 3, 1)
    return moved[..., :3] + 1j * moved[..., 3:]


def reconstruct_full_te_fields(active: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    values = np.asarray(active)
    if values.ndim != 4 or values.shape[-1] != 3:
        raise ValueError("Active TE complex fields must contain Ex/Ey/Hz.")
    shape = (*values.shape[:3], 1, 3)
    efield = np.zeros(shape, dtype=values.dtype)
    hfield = np.zeros(shape, dtype=values.dtype)
    efield[..., 0, :2] = values[..., :2]
    hfield[..., 0, 2] = values[..., 2]
    return efield, hfield


def periodic_grid(epsilon: np.ndarray, nx: int, ny: int, *, include_coordinates: bool, epsilon_range: tuple[float, float]) -> np.ndarray:
    if nx % epsilon.shape[1] or ny % epsilon.shape[2]:
        raise ValueError("epsilon-to-field grid ratio is not integral.")
    low, high = epsilon_range
    lifted = np.repeat(np.repeat((epsilon - low) / max(high - low, 1.0e-12), nx // epsilon.shape[1], axis=1), ny // epsilon.shape[2], axis=2)
    channels = [lifted[:, None].astype(np.float32)]
    if include_coordinates:
        x = np.arange(nx, dtype=np.float32) / float(nx)
        y = np.arange(ny, dtype=np.float32) / float(ny)
        coordinate = np.stack(np.meshgrid(x, y, indexing="ij"), axis=0)
        periodic = np.stack((np.sin(2 * np.pi * coordinate[0]), np.cos(2 * np.pi * coordinate[0]), np.sin(2 * np.pi * coordinate[1]), np.cos(2 * np.pi * coordinate[1])), axis=0)
        channels.append(np.broadcast_to(periodic[None], (len(epsilon), 4, nx, ny)).astype(np.float32))
    return np.concatenate(channels, axis=1)


def load_field_eigen_v2(path: Path, cfg: Mapping[str, Any]) -> FieldEigenData:
    import h5py

    with h5py.File(path, "r") as handle:
        efield = np.asarray(handle["efield_complex"])
        hfield = np.asarray(handle["hfield_complex"])
        epsilon = np.asarray(handle["epsilon"], dtype=np.float32)
        k_point = np.asarray(handle["k_points"], dtype=np.float32)
        band = np.asarray(handle["band_index"], dtype=np.float32)
        frequency = np.asarray(handle["eigenfrequency"], dtype=np.float32)
        dx = np.asarray(handle["dx"], dtype=np.float32)
        dy = np.asarray(handle["dy"], dtype=np.float32)
        split = decode_text(np.asarray(handle["source_split"]))
        record_id = decode_text(np.asarray(handle["record_id"]))
        source_id = decode_text(np.asarray(handle["source_sample_id"]))
        polarization = decode_text(np.asarray(handle["polarization"]))
    if set(value.upper() for value in polarization) != {"TE"}:
        raise ValueError("B3 active component codec currently accepts only TE records.")
    if efield.shape != hfield.shape or efield.ndim != 5 or efield.shape[-2:] != (1, 3):
        raise ValueError("Field HDF5 must expose matching MPB Cartesian E/H tensors.")
    active = np.concatenate((efield[..., 0, :2], hfield[..., 0, 2:3]), axis=-1)
    target = complex_to_active_channels(active)
    nx, ny = int(efield.shape[1]), int(efield.shape[2])
    representation = dict(cfg.get("representation") or {})
    normalization = dict(cfg.get("normalization") or {})
    eps_range = tuple(float(value) for value in normalization.get("epsilon_range", (1.0, 8.9)))
    grid = periodic_grid(epsilon, nx, ny, include_coordinates=bool(representation.get("periodic_coordinates", True)), epsilon_range=eps_range)
    k_scale = float(normalization.get("k_scale", 0.5))
    band_range = tuple(float(value) for value in normalization.get("band_range_one_based", (float(band.min()), float(band.max()))))
    context = np.stack((k_point[:, 0] / k_scale, k_point[:, 1] / k_scale, (band - band_range[0]) / max(band_range[1] - band_range[0], 1.0)), axis=1).astype(np.float32)
    indices = {name: np.flatnonzero(split == name).astype(np.int64) for name in ("train", "val", "test")}
    expected = dict(dict(cfg.get("dataset") or {}).get("expected_split_records") or {})
    if expected and {name: len(indices[name]) for name in indices} != {name: int(expected[name]) for name in indices}:
        raise ValueError("Field HDF5 does not match configured frozen source_split record counts.")
    source_sets = {name: set(source_id[index].tolist()) for name, index in indices.items()}
    if source_sets["train"] & source_sets["val"] or source_sets["train"] & source_sets["test"] or source_sets["val"] & source_sets["test"]:
        raise ValueError("source_sample_id leakage across field source_split.")
    return FieldEigenData(grid, context, target, frequency, epsilon, k_point, dx, dy, record_id, source_id, split, indices, file_digest(path), (nx, ny))


def source_index(source_id: str) -> int:
    try:
        return int(str(source_id).rsplit("_", 1)[1])
    except (IndexError, ValueError) as exc:
        raise ValueError(f"Cannot map B3 source_sample_id {source_id!r} to V2 source index.") from exc


def load_dense_frequency_supervision(
    data: FieldEigenData,
    cfg: Mapping[str, Any],
) -> DenseFrequencyData | None:
    """Load train-only V2 dense-k labels without adding frequency to model inputs."""

    training = dict(cfg.get("training") or {})
    raw = dict(training.get("dense_frequency_supervision") or {})
    if not bool(raw.get("enabled", False)):
        return None
    dataset_path = ROOT / str(raw["v2_frequency_dataset_path"])
    k_path_path = ROOT / str(raw["k_path_sidecar_path"])
    expected_dataset_hash = str(raw["v2_frequency_dataset_sha256"])
    expected_k_path_hash = str(raw["k_path_sidecar_sha256"])
    if file_digest(dataset_path) != expected_dataset_hash:
        raise ValueError("Dense-frequency V2 dataset SHA256 mismatch.")
    if file_digest(k_path_path) != expected_k_path_hash:
        raise ValueError("Dense-frequency k-path sidecar SHA256 mismatch.")
    sidecar = json.loads(k_path_path.read_text(encoding="utf-8"))
    points = np.asarray(sidecar.get("k_points"), dtype=np.float32)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) != int(sidecar.get("Nk", -1)):
        raise ValueError("Dense-frequency sidecar has invalid k_points.")
    with np.load(dataset_path, allow_pickle=False) as bundle:
        wh = np.asarray(bundle["Wh"], dtype=np.float32)
        idx_train = set(int(value) for value in np.asarray(bundle["idx_train"], dtype=np.int64).tolist())
    band_range = tuple(int(value) for value in dict(cfg.get("normalization") or {})["band_range_one_based"])
    bands = np.arange(band_range[0], band_range[1] + 1, dtype=np.int64)
    if wh.ndim != 3 or wh.shape[1] != len(points) or int(bands[-1]) > wh.shape[2]:
        raise ValueError("Dense-frequency Wh shape does not match configured k-path or band range.")
    train_sources = sorted(set(str(data.source_id[index]) for index in data.indices["train"]))
    source_to_record: dict[str, int] = {}
    for index in data.indices["train"]:
        source_to_record.setdefault(str(data.source_id[index]), int(index))
    if set(source_to_record) != set(train_sources):
        raise ValueError("Dense-frequency source map must contain exactly B3 train sources.")
    source_rows: list[int] = []
    source_ids: list[str] = []
    for source_id in train_sources:
        index = source_index(source_id)
        if index not in idx_train:
            raise ValueError(f"Dense-frequency source {source_id!r} is not in the V2 train split.")
        source_rows.append(source_to_record[source_id]); source_ids.append(source_id)
    source_grid = data.grid[np.asarray(source_rows, dtype=np.int64)]
    source_epsilon = data.epsilon[np.asarray(source_rows, dtype=np.int64)]
    source_indices = np.repeat(np.arange(len(source_rows), dtype=np.int64), len(points) * len(bands))
    repeated_points = np.tile(np.repeat(points, len(bands), axis=0), (len(source_rows), 1))
    repeated_bands = np.tile(np.tile(bands, len(points)), len(source_rows))
    k_scale = float(dict(cfg.get("normalization") or {})["k_scale"])
    context = np.stack((repeated_points[:, 0] / k_scale, repeated_points[:, 1] / k_scale, (repeated_bands - bands[0]) / max(float(bands[-1] - bands[0]), 1.0)), axis=1).astype(np.float32)
    frequency = wh[np.repeat(np.asarray([source_index(value) for value in source_ids], dtype=np.int64), len(points) * len(bands)), np.tile(np.repeat(np.arange(len(points)), len(bands)), len(source_rows)), np.tile(np.tile(bands - 1, len(points)), len(source_rows))]
    if not np.isfinite(frequency).all() or np.any(frequency <= 0.0):
        raise ValueError("Dense-frequency supervision contains non-positive or non-finite frequencies.")
    return DenseFrequencyData(source_grid, source_epsilon, source_indices, context, frequency.astype(np.float32), np.asarray(source_ids), expected_dataset_hash, expected_k_path_hash)

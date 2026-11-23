"""Connectivity of periodic binary cells.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any
import hashlib

import numpy as np


def symmetry_signature(mask: np.ndarray) -> bytes:
    """Hash a periodic translation and square-D4 invariant spectrum."""
    power = np.floor(np.abs(np.fft.fft2(mask)) ** 2 + 0.5000001).astype(np.int64)
    return hashlib.sha256(np.sort(power, axis=None).tobytes()).digest()


def periodic_d4_equivalent(left: np.ndarray, right: np.ndarray) -> bool:
    """Return whether binary grids agree under torus translations and D4."""
    target = np.fft.fft2(left)
    phase_size = int(left.sum())
    for flipped in (False, True):
        transformed = np.fliplr(right) if flipped else right
        for turns in range(4):
            candidate = np.rot90(transformed, turns)
            if int(candidate.sum()) != phase_size:
                continue
            overlap = np.fft.ifft2(target * np.conj(np.fft.fft2(candidate))).real
            if np.max(overlap) > phase_size - 0.25:
                return True
    return False


def aligned_hamming(left: np.ndarray, right: np.ndarray) -> float:
    """Minimum Hamming fraction over torus translations and square D4."""
    target = np.fft.fft2(left)
    maximum = -1.
    for flipped in (False, True):
        image = np.fliplr(right) if flipped else right
        for turns in range(4):
            transformed = np.rot90(image, turns)
            overlap = np.fft.ifft2(target * np.conj(np.fft.fft2(transformed))).real
            maximum = max(maximum, float(overlap.max()))
    return float((left.sum() + right.sum() - 2 * round(maximum)) / left.size)


def periodic_binary_offset(grid: Any, *, offset: float) -> np.ndarray:
    """Offset binary material on a unit square torus using cell-center distances.

    Offsets smaller than one pixel leave the raster unchanged. This is a grid
    approximation, not a continuous manufacturing-geometry guarantee.
    """
    from scipy.ndimage import distance_transform_edt

    array = np.asarray(grid)
    if array.ndim != 2 or array.shape[0] != array.shape[1] or array.shape[0] == 0:
        raise ValueError("grid must be a nonempty square binary array")
    if not np.isfinite(array).all() or not np.isin(array, (0, 1)).all():
        raise ValueError("grid must contain only finite binary values")
    if not np.isfinite(offset):
        raise ValueError("offset must be finite")
    material = array.astype(bool)
    if offset == 0 or not material.any() or material.all():
        return material.copy()
    size = material.shape[0]
    tiled = np.tile(material, (3, 3))
    distance = distance_transform_edt(~tiled if offset > 0 else tiled,
                                      sampling=1.0 / size)[size:2*size, size:2*size]
    if offset > 0:
        return material | (distance <= offset)
    return material & (distance > -offset)


def periodic_component_sizes(binary: Any) -> tuple[int, ...]:
    """Return four-neighbor component areas in pixels on a 2D torus."""
    mask = np.asarray(binary, dtype=bool)
    if mask.ndim != 2:
        raise ValueError('periodic connectivity expects a 2D grid')
    rows, cols = mask.shape
    parent: dict[int, int] = {}

    def root(value: int) -> int:
        parent.setdefault(value, value)
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    def union(a: int, b: int) -> None:
        a_root, b_root = root(a), root(b)
        if a_root != b_root:
            parent[b_root] = a_root

    for row in range(rows):
        for col in range(cols):
            if not mask[row, col]:
                continue
            current = row * cols + col
            parent.setdefault(current, current)
            for nr, nc in ((row, (col + 1) % cols), ((row + 1) % rows, col)):
                if mask[nr, nc]:
                    union(current, nr * cols + nc)
    counts: dict[int, int] = {}
    for value in parent:
        representative = root(value)
        counts[representative] = counts.get(representative, 0) + 1
    return tuple(sorted(counts.values()))

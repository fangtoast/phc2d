"""Connectivity of periodic binary cells.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
from typing import Any

import numpy as np


def homometric_tile_pair(occupancy: np.ndarray, motif: np.ndarray) -> np.ndarray:
    """Repeat a binary motif and its inversion on the same occupied sites.

    A full-cell Fourier coefficient factors into the site sum and a motif
    sum. Inversion conjugates the latter up to a shift phase, so the two
    arrays have identical Fourier magnitudes. Callers must still exclude
    equivalent pairs under rigid symmetries.
    """
    sites, tile = np.asarray(occupancy), np.asarray(motif)
    for grid in (sites, tile):
        if grid.ndim != 2 or not grid.size or not np.isin(grid, (0, 1)).all():
            raise ValueError("Expected nonempty binary site and motif matrices")
    return np.stack([np.kron(sites, t) for t in (tile, tile[::-1, ::-1])]).astype(np.uint8)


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


def periodic_signed_distance(
    values: Any,
    *,
    is_levelset: bool = False,
    upsample: int = 4,
) -> np.ndarray:
    """Return an Eikonal-calibrated periodic Euclidean SDF in unit-cell coordinates (a=1).

    Positive values lie inside the high-dielectric phase; negative values lie in air.
    For continuous level sets (``is_levelset=True``), the field is upsampled on the
    periodic torus prior to half-pixel-centered Euclidean distance re-distancing so
    arbitrary non-unit-gradient fields satisfy ``||grad(phi)||_2 ~= 1`` and boundary
    shifts ``(sdf + delta_r_over_a) >= 0`` match physical normal offsets ``+-delta_r``.
    """
    from scipy.ndimage import distance_transform_edt, map_coordinates

    arr = np.asarray(values, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] < 4:
        raise ValueError("expected square 2D grid with side >= 4")
    if not np.isfinite(arr).all():
        raise ValueError("input array must be finite")
    if int(upsample) < 1:
        raise ValueError("upsample must be >= 1")

    side = int(arr.shape[0])
    if not is_levelset:
        if not np.isin(arr, (0.0, 1.0)).all():
            raise ValueError("binary mask must contain only 0 and 1 when is_levelset=False")
        mat = arr >= 0.5
        work_side = side
        factor = 1
    else:
        factor = int(upsample)
        work_side = side * factor
        if factor == 1:
            mat = arr >= 0.0
        else:
            # Map cell-center coordinates from fine grid back to coarse periodic torus.
            fine_idx = (np.arange(work_side, dtype=np.float64) + 0.5) / factor - 0.5
            yy, xx = np.meshgrid(fine_idx, fine_idx, indexing="ij")
            fine_level = map_coordinates(arr, [yy, xx], order=1, mode="grid-wrap")
            mat = fine_level >= 0.0

    if mat.all():
        return np.ones((side, side), dtype=np.float64)
    if not mat.any():
        return -np.ones((side, side), dtype=np.float64)

    tiled = np.tile(mat, (3, 3))
    h = 1.0 / float(work_side)
    dist_in = distance_transform_edt(tiled, sampling=h)[work_side : 2 * work_side, work_side : 2 * work_side]
    dist_out = distance_transform_edt(~tiled, sampling=h)[work_side : 2 * work_side, work_side : 2 * work_side]
    sdf_fine = np.where(mat, np.maximum(dist_in - 0.5 * h, 0.0), -np.maximum(dist_out - 0.5 * h, 0.0))

    if factor == 1:
        return sdf_fine.astype(np.float64, copy=False)
    return sdf_fine.reshape(side, factor, side, factor).mean(axis=(1, 3)).astype(np.float64, copy=False)


def periodic_warp(grid: Any, *, amplitudes: tuple[float, float], phases: tuple[float, float]) -> np.ndarray:
    """Warp a binary square cell with periodic sinusoidal displacements in pixels."""
    from scipy.ndimage import map_coordinates

    mask = np.asarray(grid)
    if (mask.ndim != 2 or not mask.size or mask.shape[0] != mask.shape[1]
            or not np.isin(mask, (0, 1)).all() or len(amplitudes) != 2 or len(phases) != 2
            or not np.isfinite([*amplitudes, *phases]).all()):
        raise ValueError('expected a square binary cell and finite displacement parameters')
    side = mask.shape[0]
    y, x = np.indices(mask.shape)
    coords = [y + amplitudes[0] * np.sin(2 * np.pi * (x + .5) / side + phases[0]),
              x + amplitudes[1] * np.sin(2 * np.pi * (y + .5) / side + phases[1])]
    return (map_coordinates(mask.astype(float), coords, order=1, mode='grid-wrap') >= .5).astype(np.uint8)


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


def independent_periodic_field(sample_seed: int, side: int) -> tuple[np.ndarray, dict]:
    """Generate one traceable periodic Fourier field from an independent seed."""
    if side < 2:
        raise ValueError("grid side must be at least two")
    yy, xx = (np.indices((side, side)) + .5) / side
    random = np.random.default_rng(sample_seed)
    cutoff = int(random.integers(2, 6))
    field = np.zeros((side, side))
    for mx in range(cutoff + 1):
        for my in range(-cutoff, cutoff + 1):
            if (mx == 0 and my <= 0) or mx * mx + my * my > cutoff * cutoff:
                continue
            a, b = random.normal(size=2)
            phase = 2 * np.pi * (mx * xx + my * yy)
            field += (a * np.cos(phase) + b * np.sin(phase)) / np.hypot(mx, my)
    fraction = float(random.uniform(.3, .8))
    return field >= np.quantile(field, 1 - fraction), {"seed": sample_seed,
            "cutoff": cutoff, "material_fraction": fraction}


def periodic_d4_reference_index(masks: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    from scipy import fft

    masks = np.asarray(masks)
    if masks.ndim != 3 or masks.shape[1] != masks.shape[2] or not np.isin(masks, (0, 1)).all():
        raise ValueError('reference masks must be square binary grids')
    masks = masks.astype(np.uint8, copy=False)
    counts = masks.sum(axis=(1, 2), dtype=np.int64)
    transformed = fft.rfft2(masks.astype(np.float32), axes=(-2, -1), workers=1)
    return counts, transformed


def periodic_d4_matches(mask: np.ndarray, counts: np.ndarray, transformed: np.ndarray, *,
               max_pixels: int, exclude_index: int | None = None, chunk: int = 128) -> list[dict]:
    """Find every reference within the pixel threshold under translations and D4."""
    from scipy import fft

    mask = np.asarray(mask)
    if mask.ndim != 2 or mask.shape[0] != mask.shape[1] or max_pixels < 0 or chunk < 1:
        raise ValueError('invalid mask or threshold')
    if not np.isin(mask, (0, 1)).all() or len(counts) != len(transformed):
        raise ValueError('invalid reference index')
    mask = mask.astype(np.uint8, copy=False)
    total = int(mask.sum())
    eligible = np.flatnonzero(np.abs(counts - total) <= max_pixels)
    if exclude_index is not None:
        eligible = eligible[eligible != exclude_index]
    best = np.full(len(eligible), mask.size + 1, dtype=np.int64)
    for flipped in (False, True):
        base = np.fliplr(mask) if flipped else mask
        for turn in range(4):
            target = fft.rfft2(np.rot90(base, turn).astype(np.float32), workers=1)
            for start in range(0, len(eligible), chunk):
                ids = eligible[start:start + chunk]
                correlation = fft.irfft2(target * np.conj(transformed[ids]), s=mask.shape, axes=(-2, -1), workers=1)
                overlap = np.rint(correlation.max(axis=(-2, -1))).astype(np.int64)
                distance = total + counts[ids] - 2 * overlap
                best[start:start + len(ids)] = np.minimum(best[start:start + len(ids)], distance)
    return [{'reference_index': int(i), 'distance_pixels': int(d)}
            for i, d in zip(eligible, best) if d <= max_pixels]


def periodic_winding_rank(binary: Any) -> int:
    """Rank of lattice translations realized by four-neighbor closed paths."""
    from scipy.ndimage import label

    labels, _ = label(np.asarray(binary, dtype=bool))
    graph = {}
    for dx, dy, left, right in ((1, 0, labels[:, -1], labels[:, 0]),
                               (0, 1, labels[-1], labels[0])):
        for a, b in zip(left, right):
            if a and b:
                graph.setdefault(a, set()).add((b, dx, dy))
                graph.setdefault(b, set()).add((a, -dx, -dy))
    offsets = {}
    first = None
    for start in graph:
        if start in offsets:
            continue
        offsets[start] = (0, 0)
        stack = [start]
        while stack:
            a = stack.pop()
            x, y = offsets[a]
            for b, dx, dy in graph[a]:
                if b not in offsets:
                    offsets[b] = (x + dx, y + dy)
                    stack.append(b)
                    continue
                u, v = x + dx - offsets[b][0], y + dy - offsets[b][1]
                if first is None and (u or v):
                    first = (u, v)
                elif first and first[0] * v != first[1] * u:
                    return 2
    return int(first is not None)

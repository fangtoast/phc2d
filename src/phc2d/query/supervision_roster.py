"""Freeze additional query points on training geometries only."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def select_query_points(bands, grid, rng, *, jitter=1 / 36):
    """Select four uniform and four perturbed coarse extrema on the BZ torus."""
    values = np.asarray(bands, dtype=np.float64)
    points = np.asarray(grid, dtype=np.float64)
    if values.ndim != 2 or points.shape != (len(values), 2) or values.shape[1] < 3:
        raise ValueError('inconsistent band and k grid')
    if not np.isfinite(values).all() or not np.isfinite(points).all() or jitter <= 0:
        raise ValueError('invalid frequencies, points or jitter')
    candidates = []
    for band in range(1, values.shape[1]):
        candidates.extend((points[values[:, band].argmin()], points[values[:, band].argmax()]))
    selected = []
    for i in range(8):
        for _ in range(100):
            if i < 4:
                k = rng.uniform(-0.5, 0.5, size=2)
            else:
                k = candidates[int(rng.integers(len(candidates)))] + rng.uniform(-jitter, jitter, size=2)
                k = (k + 0.5) % 1.0 - 0.5
            if np.min(np.max(np.abs(points - k), axis=1)) > 1e-7 and all(np.max(np.abs(k - q)) > 1e-7 for q in selected):
                selected.append(k)
                break
        else:
            raise ValueError('failed to sample distinct off-grid points')
    return np.stack(selected)


def make_roster(path: Path, output: Path, *, expected_sha256: str, seed: int, per_stratum: int):
    import h5py

    if output.exists():
        raise FileExistsError(output)
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    if digest.hexdigest() != expected_sha256:
        raise ValueError('dataset hash mismatch')
    rng = np.random.default_rng(seed)
    with h5py.File(path) as data:
        train = np.sort(np.asarray(data['idx_train'][:], dtype=np.int64))
        if len(np.unique(train)) != len(train):
            raise ValueError('duplicate training indices')
        x = np.asarray(data['material_area_fraction_grid_64'][train], dtype=np.float32)
        means = x.mean(axis=(1, 2))
        bins = np.clip(np.floor((means - 0.5) / 0.1).astype(int), 0, 3)
        selected = []
        for stratum in range(4):
            members = train[bins == stratum]
            if len(members) < per_stratum:
                raise ValueError(f'insufficient training structures in stratum {stratum}')
            selected.extend((int(i), stratum) for i in rng.choice(members, per_stratum, replace=False))
        selected.sort()
        grid = np.asarray(data['k_points'][:], dtype=np.float64)
        rows = [{'cell': cell, 'stratum': stratum,
                 'k_points': select_query_points(data['Wh'][cell], grid, rng).tolist()}
                for cell, stratum in selected]
    payload = {'dataset_sha256': digest.hexdigest(), 'split': 'idx_train', 'seed': seed,
               'per_stratum': per_stratum, 'points_per_structure': 8,
               'selection': 'four uniform and four perturbed training-grid extrema', 'rows': rows}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, sort_keys=True, separators=(',', ':')), encoding='utf8')
    return {'structures': len(rows), 'roster_sha256': hashlib.sha256(output.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--seed', type=int, default=20261228)
    parser.add_argument('--per-stratum', type=int, default=128)
    args = parser.parse_args()
    print(json.dumps(make_roster(args.dataset, args.output, expected_sha256=args.sha256,
                                seed=args.seed, per_stratum=args.per_stratum)), flush=True)


if __name__ == '__main__':
    main()

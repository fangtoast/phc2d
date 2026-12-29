"""Shared MPB stencil labels for derivative versus frequency supervision."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import multiprocessing
import time
from pathlib import Path

import numpy as np


def stencil_points(centers, step):
    """Return center, ±kx and ±ky in physical reduced coordinates."""
    k = np.asarray(centers, dtype=np.float64)
    if k.ndim != 2 or k.shape[1] != 2 or not np.isfinite(k).all() or not np.isfinite(step) or step <= 0:
        raise ValueError('invalid stencil centers or step')
    offsets = np.asarray([[0, 0], [step, 0], [-step, 0], [0, step], [0, -step]])
    return (k[:, None, :] + offsets[None, :, :] + 0.5) % 1.0 - 0.5


def labels_from_stencil(frequencies, step, threshold):
    """Return ten-band values and finite nondegenerate central derivatives."""
    f = np.asarray(frequencies, dtype=np.float64)
    if f.ndim != 3 or f.shape[1] != 5 or f.shape[2] < 11 or not np.isfinite(f).all() or step <= 0 or threshold < 0:
        raise ValueError('invalid stencil frequencies')
    center = f[:, 0, :]
    denominator = np.maximum(np.maximum(np.abs(f[:, :, 1:]), np.abs(f[:, :, :-1])), 1e-12)
    separation = np.diff(f, axis=-1) / denominator
    simple = np.ones((len(f), 5, 10), dtype=bool)
    simple[:, :, 1:] &= separation[:, :, :9] > threshold
    simple &= separation[:, :, :10] > threshold
    simple &= f[:, :, :10] > 1e-8
    simple = simple.all(axis=1)
    slopes = np.stack(((f[:, 1, :10] - f[:, 2, :10]) / (2*step),
                       (f[:, 3, :10] - f[:, 4, :10]) / (2*step)), axis=-1)
    return center[:, :10], slopes, np.broadcast_to(simple[..., None], slopes.shape).copy()


def _solve(task):
    from phc2d.data.full_cell import FullCellStructureSpec
    from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig, make_adaptive_te_solver

    row, resolution, step, audit_half_step = task
    started = time.monotonic()
    points = stencil_points(row['k_points'], step)
    config = FullCellMpbBandSolverConfig(num_bands=11, resolution=resolution, polarization='TE',
                                         epsilon_air=1.0, epsilon_material=8.9,
                                         eigensolver_tolerance=1e-9, band_guard_count=1)
    solver = make_adaptive_te_solver(FullCellStructureSpec.from_mapping(row['structure']), config)
    f = np.asarray(solver(points.reshape(-1, 2)), dtype=np.float64).reshape(len(points), 5, 11)
    if not np.isfinite(f).all():
        raise ValueError('nonfinite MPB stencil frequencies')
    half = None
    if audit_half_step:
        half_points = stencil_points(row['k_points'][:1], step / 2)
        half = np.asarray(solver(half_points.reshape(-1, 2)), dtype=np.float64).reshape(1, 5, 11)
        if not np.isfinite(half).all():
            raise ValueError('nonfinite MPB half-step frequencies')
    return {'cell': int(row['cell']), 'points': points.tolist(), 'frequencies': f.tolist(),
            'half_step_frequencies': None if half is None else half.tolist(),
            'elapsed_seconds': time.monotonic() - started}


def run(roster: Path, output: Path, *, workers: int, resolution: int, step: float, threshold: float):
    source = json.loads(roster.read_text(encoding='utf8'))
    rows = source['rows']
    if output.exists():
        raise FileExistsError(output)
    if workers < 1 or not rows or len({r['cell'] for r in rows}) != len(rows):
        raise ValueError('invalid roster')
    if any('structure' not in row for row in rows):
        raise ValueError('every training row requires its original structure')
    output.mkdir(parents=True)
    tasks = [(row, resolution, step, i % 10 == 0) for i, row in enumerate(rows)]
    records = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn')) as pool:
        for record in pool.map(_solve, tasks):
            records.append(record)
            if len(records) % 16 == 0 or len(records) == len(tasks):
                (output / 'partial.json').write_text(json.dumps(records), encoding='utf8')
    (output / 'records.json').write_text(json.dumps(records), encoding='utf8')
    cells, centers, frequency, slope, slope_mask, dense_k, dense_f = [], [], [], [], [], [], []
    half_step_checks, half_step_rejected = 0, 0
    for record in records:
        k = np.asarray(record['points']); f = np.asarray(record['frequencies'])
        center, grad, mask = labels_from_stencil(f, step, threshold)
        if record['half_step_frequencies'] is not None:
            _, half_grad, half_mask = labels_from_stencil(record['half_step_frequencies'], step / 2, threshold)
            difference = np.linalg.norm(grad[0] - half_grad[0], axis=-1)
            limit = np.maximum(1e-3, 0.05 * np.linalg.norm(half_grad[0], axis=-1))
            passes = (difference <= limit) & half_mask[0].all(axis=-1)
            half_step_checks += int(mask[0].all(axis=-1).sum())
            half_step_rejected += int((mask[0].all(axis=-1) & ~passes).sum())
            mask[0] &= passes[:, None]
        cells.append(record['cell']); centers.append(k[:, 0]); frequency.append(center)
        slope.append(grad); slope_mask.append(mask)
        dense_k.append(k.reshape(-1, 2)); dense_f.append(f[:, :, :10].reshape(-1, 10))
    common = dict(cell_ids=np.asarray(cells), dataset_sha256=np.asarray(source['dataset_sha256']))
    frequency = np.asarray(frequency); slope = np.asarray(slope); dense_f = np.asarray(dense_f)
    np.savez_compressed(output / 'mpb_derivative.npz', **common, k_points=np.asarray(centers),
                        frequency=frequency, frequency_mask=np.isfinite(frequency),
                        slopes=slope, slope_mask=np.asarray(slope_mask))
    np.savez_compressed(output / 'mpb_dense.npz', **common, k_points=np.asarray(dense_k),
                        frequency=dense_f, frequency_mask=np.isfinite(dense_f),
                        slopes=np.zeros(dense_f.shape + (2,)), slope_mask=np.zeros(dense_f.shape + (2,), dtype=bool))
    hashes = {name: hashlib.sha256((output / name).read_bytes()).hexdigest()
              for name in ('records.json', 'mpb_derivative.npz', 'mpb_dense.npz')}
    result = {'structures': len(records), 'resolution': resolution, 'step': step,
              'near_degeneracy_threshold': threshold, 'half_step_checked_bands': half_step_checks,
              'half_step_rejected_bands': half_step_rejected, 'hashes': hashes}
    (output / 'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--roster', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--workers', type=int, required=True)
    parser.add_argument('--resolution', type=int, default=64)
    parser.add_argument('--step', type=float, default=1/288)
    parser.add_argument('--threshold', type=float, default=1e-4)
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.output, workers=args.workers, resolution=args.resolution,
                         step=args.step, threshold=args.threshold)), flush=True)


if __name__ == '__main__':
    main()

"""Same-wavevector MPB reference for hybrid Bloch calibration."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import multiprocessing
import time
from pathlib import Path

import numpy as np


def calibration_points(lower, upper, step):
    """Return edge, equivalent boundary and central-difference wavevectors."""
    if not np.isfinite(step) or step <= 0:
        raise ValueError('step must be positive and finite')
    points = [lower, upper, [0.5, 0.25], [-0.5, 0.25], [0.17, 0.23]]
    for axis in range(2):
        for sign in (-1, 1):
            p = [0.17, 0.23]
            p[axis] += sign * step
            points.append(p)
    points.append([-0.17, -0.23])
    for axis in range(2):
        for sign in (-1, 1):
            p = [0.17, 0.23]
            p[axis] += sign * step / 2
            points.append(p)
    result = np.asarray(points, dtype=np.float64)
    if result.shape != (14, 2) or not np.isfinite(result).all():
        raise ValueError('invalid wavevectors')
    return result


def _solve(task):
    from phc2d.data.full_cell import FullCellStructureSpec
    from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig, make_adaptive_te_solver

    row, resolution, step = task
    start = time.monotonic()
    points = calibration_points(row['lower_k'], row['upper_k'], step)
    cfg = FullCellMpbBandSolverConfig(num_bands=11, resolution=resolution, polarization='TE',
                                      epsilon_air=1.0, epsilon_material=8.9,
                                      eigensolver_tolerance=1e-9, band_guard_count=1)
    solver = make_adaptive_te_solver(FullCellStructureSpec.from_mapping(row['structure']), cfg)
    frequencies = np.asarray(solver(points), dtype=np.float64)
    if frequencies.shape != (len(points), 11) or not np.isfinite(frequencies).all():
        raise ValueError('invalid MPB output')
    return {'cell': row['cell'], 'band': row['band'], 'resolution': resolution,
            'k_points': points.tolist(), 'frequencies': frequencies.tolist(),
            'elapsed_seconds': time.monotonic() - start}


def run(roster: Path, output: Path, workers: int):
    data = json.loads(roster.read_text(encoding='utf8'))
    rows, resolutions, step = data['rows'], data['resolutions'], data['step']
    if output.exists():
        raise FileExistsError(output)
    if workers < 1 or not rows or len({r['cell'] for r in rows}) != len(rows):
        raise ValueError('invalid workers or roster')
    output.mkdir(parents=True)
    tasks = [(row, res, step) for row in rows for res in resolutions]
    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn')) as pool:
        for result in pool.map(_solve, tasks):
            results.append(result)
            (output / 'partial.json').write_text(json.dumps(results), encoding='utf8')
    (output / 'results.json').write_text(json.dumps(results), encoding='utf8')
    return {'completed': len(results), 'expected': len(tasks)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--roster', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--workers', required=True, type=int)
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.output, args.workers)), flush=True)


if __name__ == '__main__':
    main()

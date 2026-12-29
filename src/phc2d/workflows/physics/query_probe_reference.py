"""Independent grid, off-grid, boundary and extrema MPB frequency probes."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import multiprocessing
import time
from pathlib import Path

import numpy as np

from phc2d.workflows.physics.query_coarse import coarse_grid


def probe_points(cell, lower_k, upper_k, *, random_count=8, seed=20261229):
    """Generate frozen random and equivalent-boundary probes plus true extrema."""
    if random_count < 1:
        raise ValueError('random count must be positive')
    rng = np.random.default_rng(np.random.SeedSequence([seed, int(cell)]))
    grid = coarse_grid()
    random = rng.uniform(-.5, .5, size=(random_count, 2))
    boundary = np.asarray([[.5, .17], [-.5, .17], [.23, .5], [.23, -.5]])
    extrema = np.asarray([lower_k, upper_k], dtype=float)
    if extrema.shape != (2, 2) or not np.isfinite(extrema).all():
        raise ValueError('invalid independent extrema')
    points = np.vstack((grid, random, boundary, extrema))
    category = np.asarray(['grid'] * len(grid) + ['offgrid'] * len(random)
                          + ['boundary'] * len(boundary) + ['extrema'] * len(extrema))
    return points, category


def _task(item):
    from phc2d.data.full_cell import FullCellStructureSpec
    from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig, make_adaptive_te_solver

    output, row, random_count, seed = item
    points, category = probe_points(row['cell'], row['lower_k'], row['upper_k'],
                                    random_count=random_count, seed=seed)
    structure = FullCellStructureSpec.from_mapping(row['structure'])
    start = time.process_time()
    for resolution in (64, 128):
        cfg = FullCellMpbBandSolverConfig(num_bands=11, resolution=resolution, polarization='TE',
                                          epsilon_air=1., epsilon_material=8.9,
                                          eigensolver_tolerance=1e-9, band_guard_count=1)
        bands = np.asarray(make_adaptive_te_solver(structure, cfg)(points), dtype=float)
        if bands.shape != (len(points), 11) or not np.isfinite(bands).all():
            raise ValueError('invalid MPB probe frequencies')
        np.savez_compressed(Path(output)/f"{int(row['cell'])}_r{resolution}.npz",
                            k=points, bands=bands, category=category)
    return {'cell': int(row['cell']), 'points': len(points), 'cpu_seconds': time.process_time()-start}


def run(roster: Path, output: Path, *, workers: int, random_count=8, seed=20261229):
    if output.exists():
        raise FileExistsError(output)
    raw = roster.read_bytes()
    rows = json.loads(raw)['rows']
    if workers < 1 or not rows or len({int(r['cell']) for r in rows}) != len(rows):
        raise ValueError('invalid independent frequency probe roster')
    output.mkdir(parents=True)
    manifest = {'roster_sha256': hashlib.sha256(raw).hexdigest(), 'resolutions': [64, 128],
                'random_count': random_count, 'seed': seed, 'cells': len(rows),
                'scope': 'same-resolution MPB probes; extrema from independent refined references'}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    start, results = time.monotonic(), []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn')) as pool:
        for result in pool.map(_task, [(str(output), row, random_count, seed) for row in rows]):
            results.append(result)
            with (output/'partial.jsonl').open('a', encoding='utf8') as stream:
                stream.write(json.dumps(result)+'\n')
    summary = {'completed': len(results), 'expected': len(rows), 'wall_seconds': time.monotonic()-start,
               'summed_process_cpu_seconds': sum(r['cpu_seconds'] for r in results)}
    (output/'results.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roster', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, required=True)
    parser.add_argument('--random-count', type=int, default=8)
    parser.add_argument('--seed', type=int, default=20261229)
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.output, workers=args.workers,
                         random_count=args.random_count, seed=args.seed)))


if __name__ == '__main__':
    main()

"""Generate independent MPB coarse spectra for preassigned query cohorts."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import multiprocessing
import time
from pathlib import Path

import numpy as np


def coarse_grid(side=9):
    if not isinstance(side, int) or side < 3 or side % 2 != 1:
        raise ValueError('coarse grid side must be odd and at least three')
    x = np.arange(-(side // 2), side // 2 + 1, dtype=float) / side
    return np.asarray([(a, b) for a in x for b in x])


def _solve(record):
    from phc2d.data.full_cell import FullCellStructureSpec
    from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig, make_adaptive_te_solver

    index, structure, points, resolution = record
    started = time.process_time()
    cfg = FullCellMpbBandSolverConfig(num_bands=11, resolution=resolution, polarization='TE',
                                      epsilon_air=1.0, epsilon_material=8.9,
                                      eigensolver_tolerance=1e-9, band_guard_count=1)
    solver = make_adaptive_te_solver(FullCellStructureSpec.from_mapping(structure), cfg)
    w = np.asarray(solver(points), dtype=float)
    if w.shape != (len(points), 11) or not np.isfinite(w).all():
        raise ValueError(f'invalid MPB spectrum for candidate {index}')
    return {'candidate_index': index, 'spectrum': w.tolist(), 'cpu_seconds': time.process_time()-started}


def run(structures_path: Path, output: Path, *, workers: int, resolution=64, limit=None):
    if output.exists():
        raise FileExistsError(output)
    if workers < 1 or resolution < 1 or (limit is not None and limit < 1):
        raise ValueError('invalid execution parameters')
    raw = structures_path.read_bytes()
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    if limit is not None:
        rows = rows[:limit]
    if not rows:
        raise ValueError('empty geometry roster')
    points = coarse_grid()
    output.mkdir(parents=True)
    manifest = {'source_sha256': hashlib.sha256(raw).hexdigest(), 'candidates': len(rows),
                'resolution': resolution, 'k_points': points.tolist(), 'bands': 11,
                'scope': 'independent MPB coarse spectrum; not an extrema reference'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    tasks = [(i, row, points, resolution) for i, row in enumerate(rows)]
    start = time.monotonic()
    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn')) as pool:
        for result in pool.map(_solve, tasks):
            results.append(result)
            with (output / 'partial.jsonl').open('a', encoding='utf8') as handle:
                handle.write(json.dumps(result) + '\n')
    summary = {'completed': len(results), 'expected': len(tasks), 'workers': workers,
               'wall_seconds': time.monotonic()-start,
               'summed_process_cpu_seconds': sum(r['cpu_seconds'] for r in results)}
    (output / 'results.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--structures', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, required=True)
    parser.add_argument('--resolution', type=int, default=64)
    parser.add_argument('--limit', type=int)
    args = parser.parse_args()
    print(json.dumps(run(args.structures, args.output, workers=args.workers,
                         resolution=args.resolution, limit=args.limit)), flush=True)


if __name__ == '__main__':
    main()

"""Independent MPB evaluation at frozen, model-nominated wavevectors."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import multiprocessing
import time
from pathlib import Path

import numpy as np

from phc2d.query.adaptive_search import wrap_k


def merge_named_points(named_points):
    """Deduplicate periodic wavevectors and retain each method's mapping."""
    if not named_points:
        raise ValueError('at least one frozen method is required')
    unique, mapping = {}, {}
    for name, raw in named_points.items():
        points = wrap_k(raw)
        if not name or points.ndim != 2 or not len(points):
            raise ValueError('each method must nominate nonempty points')
        indices = []
        for point in points:
            key = tuple(np.round(point, 12))
            if key not in unique:
                unique[key] = len(unique)
            indices.append(unique[key])
        mapping[name] = indices
    return np.asarray(list(unique.keys()), dtype=float), mapping


def _task(item):
    from phc2d.data.full_cell import FullCellStructureSpec
    from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig, make_adaptive_te_solver

    output, row = item
    points, mapping = merge_named_points(row['named_points'])
    cfg = FullCellMpbBandSolverConfig(num_bands=11, resolution=128, polarization='TE',
                                      epsilon_air=1., epsilon_material=8.9,
                                      eigensolver_tolerance=1e-9, band_guard_count=1)
    solver = make_adaptive_te_solver(FullCellStructureSpec.from_mapping(row['structure']), cfg)
    start = time.process_time()
    bands = np.asarray(solver(points), dtype=float)
    if bands.shape != (len(points), 11) or not np.isfinite(bands).all():
        raise ValueError('invalid MPB same-wavevector output')
    cell = int(row['cell'])
    np.savez_compressed(Path(output) / f'{cell}.npz', k=points, bands=bands)
    return {'cell': cell, 'unique_points': len(points), 'method_indices': mapping,
            'cpu_seconds': time.process_time()-start}


def run(roster: Path, output: Path, *, workers: int):
    if output.exists():
        raise FileExistsError(output)
    raw = roster.read_bytes()
    rows = json.loads(raw)['rows']
    if workers < 1 or not rows or len({int(row['cell']) for row in rows}) != len(rows):
        raise ValueError('invalid frozen same-k roster')
    output.mkdir(parents=True)
    manifest = {'roster_sha256': hashlib.sha256(raw).hexdigest(), 'resolution': 128,
                'bands': 11, 'cells': len(rows), 'scope': 'same-k MPB; not extrema search'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    start, results = time.monotonic(), []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn')) as pool:
        for row in pool.map(_task, [(str(output), row) for row in rows]):
            results.append(row)
            with (output / 'partial.jsonl').open('a', encoding='utf8') as handle:
                handle.write(json.dumps(row) + '\n')
    summary = {'completed': len(results), 'expected': len(rows), 'wall_seconds': time.monotonic()-start,
               'summed_process_cpu_seconds': sum(r['cpu_seconds'] for r in results)}
    (output / 'results.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roster', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.output, workers=args.workers)), flush=True)


if __name__ == '__main__':
    main()

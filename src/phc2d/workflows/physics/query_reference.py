"""Independent geometry and near-closure band reference for query pilots."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import multiprocessing
from pathlib import Path

import numpy as np

from phc2d.workflows.physics.narrow_audit import solve_case


def select_band(coarse):
    """Choose the closest-to-closure pair among B2--B10 without model outputs."""
    bands = np.asarray(coarse, dtype=float)
    if bands.ndim != 2 or bands.shape[1] < 3 or not np.isfinite(bands).all():
        raise ValueError('invalid coarse spectrum')
    gaps = bands[:, 1:].min(axis=0) - bands[:, :-1].max(axis=0)
    index = 1 + int(np.argmin(np.abs(gaps[1:])))
    return index + 1


def _solve(args):
    output, cfg, row, structure, k, truth = args
    case_dir = Path(output) / str(row[0])
    case_dir.mkdir()
    result = solve_case((case_dir, cfg, row, structure, k, truth))
    # Near-zero signed gaps are unknown even when their point estimate is negative.
    gap, uncertainty = result['gap'], result['u']
    result['category'] = 'A' if gap > 2 * uncertainty else 'B' if gap < -2 * uncertainty else 'C'
    (case_dir / f'{row[0]}.json').write_text(json.dumps(result), encoding='utf8')
    return result


def run(roster: Path, output: Path, workers: int):
    if output.exists():
        raise FileExistsError('refusing to overwrite reference run')
    source = json.loads(roster.read_text(encoding='utf8'))
    if len(source['rows']) != 32 or workers < 1:
        raise ValueError('expected frozen 32-cell roster and positive worker count')
    output.mkdir(parents=True)
    cfg = {'resolutions': [64, 96, 128], 'levels': 4, 'tolerance': 1e-9, 'floor': 5e-5}
    k = np.asarray(source['k_points'], dtype=float)
    tasks, manifest = [], []
    for record in source['rows']:
        truth = np.asarray(record['coarse_bands'], dtype=float)
        band = select_band(truth)
        cell = int(record['cell'])
        manifest.append({'cell': cell, 'band': band, 'geometry_hash': record['geometry_hash']})
        tasks.append((str(output), cfg, (cell, band, 'independent'), record['structure'], k, truth))
    (output / 'manifest.json').write_text(json.dumps({'roster_sha256': hashlib.sha256(roster.read_bytes()).hexdigest(),
        'selection': 'smallest absolute 81-point coarse gap among B2-B10; no model outputs',
        'config': cfg, 'cases': manifest}, indent=2), encoding='utf8')
    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn')) as pool:
        for item in pool.map(_solve, tasks):
            results.append(item)
            (output / 'partial.json').write_text(json.dumps(results), encoding='utf8')
    (output / 'results.json').write_text(json.dumps(results, indent=2), encoding='utf8')
    return {'completed': len(results), 'unknown': sum(r['category'] == 'C' for r in results)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--roster', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.output, args.workers)))


if __name__ == '__main__':
    main()

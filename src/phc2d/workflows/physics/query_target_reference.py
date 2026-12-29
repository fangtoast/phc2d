"""Independent MPB reference for a frozen, preassigned set of band pairs."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import multiprocessing
import time
from pathlib import Path

import numpy as np


def classify_gap(gap, uncertainty):
    if not np.isfinite(gap) or not np.isfinite(uncertainty) or uncertainty < 0:
        raise ValueError('gap and uncertainty must be finite with nonnegative uncertainty')
    return 'A' if gap > 2 * uncertainty else 'B' if gap < -2 * uncertainty else 'C'


def _task(item):
    from phc2d.workflows.physics.narrow_audit import solve_case

    output, cfg, record, k = item
    cell, band = int(record['cell']), int(record['band'])
    directory = Path(output) / str(cell)
    directory.mkdir()
    coarse = np.asarray(record['coarse_bands'], dtype=float)
    if coarse.ndim != 2 or len(coarse) != len(k) or not 1 <= band < coarse.shape[1] or not np.isfinite(coarse).all():
        raise ValueError(f'invalid frozen coarse spectrum for {cell}')
    result = solve_case((directory, cfg, (cell, band, record['group']), record['structure'], k, coarse))
    result['category'] = classify_gap(result['gap'], result['u'])
    (directory / f'{cell}.json').write_text(json.dumps(result), encoding='utf8')
    return result


def run(roster: Path, output: Path, *, workers: int):
    if output.exists():
        raise FileExistsError(output)
    raw = roster.read_bytes()
    source = json.loads(raw)
    rows = source['rows']
    k = np.asarray(source['k_points'], dtype=float)
    if (workers < 1 or not rows or k.ndim != 2 or k.shape[1] != 2 or not np.isfinite(k).all()
            or len({int(r['cell']) for r in rows}) != len(rows)):
        raise ValueError('invalid frozen reference roster')
    config = {'resolutions': [64, 96, 128], 'levels': 4, 'tolerance': 1e-9, 'floor': 5e-5}
    output.mkdir(parents=True)
    manifest = {'roster_sha256': hashlib.sha256(raw).hexdigest(), 'config': config,
                'cases': [{'cell': r['cell'], 'band': r['band'], 'group': r['group']} for r in rows],
                'scope': 'independent targeted MPB reference'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    start = time.monotonic()
    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn')) as pool:
        for result in pool.map(_task, [(str(output), config, r, k) for r in rows]):
            results.append(result)
            with (output / 'partial.jsonl').open('a', encoding='utf8') as handle:
                handle.write(json.dumps(result) + '\n')
    summary = {'completed': len(results), 'expected': len(rows), 'wall_seconds': time.monotonic()-start,
               'summed_process_cpu_seconds': sum(r['cpu'] for r in results),
               'unknown': sum(r['category'] == 'C' for r in results)}
    (output / 'results.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roster', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--workers', required=True, type=int)
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.output, workers=args.workers)), flush=True)


if __name__ == '__main__':
    main()

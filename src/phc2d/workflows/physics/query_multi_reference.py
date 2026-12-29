"""Compute shared, independently refined references for all adjacent gaps."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import multiprocessing
import time
from pathlib import Path

import numpy as np

from phc2d.physics.bz_gap_refinement import propose_gap_extrema_refinement_points
from phc2d.query.multipair_reference import all_pair_edges, summarize_convergence
from phc2d.workflows.physics.narrow_audit import canonical


def solve_shared_edges(solver_factory, coarse_k, coarse_bands, *, resolutions=(64, 96, 128), levels=4):
    """Refine all pairs together, sharing every physical solve across bands.

    The r64 coarse spectrum must come from the same independent MPB geometry
    and solver configuration. Higher-resolution grids are recomputed.
    """
    k = np.asarray(coarse_k, dtype=float)
    coarse = np.asarray(coarse_bands, dtype=float)
    if (k.ndim != 2 or k.shape[1] != 2 or coarse.ndim != 2 or len(coarse) != len(k)
            or len(k) == 0 or coarse.shape[1] < 2 or not np.isfinite(k).all()
            or not np.isfinite(coarse).all() or len(resolutions) < 2 or levels < 1
            or resolutions[0] != 64 or not np.allclose(k * 144, np.rint(k * 144), atol=1e-8, rtol=0)
            or tuple(resolutions) != tuple(sorted(set(resolutions)))):
        raise ValueError('invalid shared reference inputs')
    keys0 = canonical(k)
    extra = canonical([[.5, 0], [0, .5], [.5, .5], [.5, .25], [.25, .5], [.5, -.25], [-.25, .5]])
    traces, point_counts, samples = [], [], []
    for pos, resolution in enumerate(resolutions):
        solver = solver_factory(resolution)

        def solve(keys):
            if not keys:
                return np.empty((0, 2)), np.empty((0, coarse.shape[1]))
            points = np.asarray(sorted(keys), dtype=float) / 144.0
            bands = np.asarray(solver(points), dtype=float)
            if bands.shape != (len(points), coarse.shape[1]) or not np.isfinite(bands).all():
                raise ValueError('invalid MPB result')
            return points, bands

        keys = keys0 | extra
        if pos == 0:
            pts, bands = solve(extra - keys0)
            pts = np.vstack((pts, k))
            bands = np.vstack((bands, coarse))
        else:
            pts, bands = solve(keys)
        trace = [all_pair_edges(bands)]
        for level in range(1, levels + 1):
            proposed = propose_gap_extrema_refinement_points(
                pts, bands, step=1 / (9 * 2**level),
                lower_band_min_one_based=1, lower_band_max_one_based=coarse.shape[1] - 1)
            new = canonical(proposed) - keys
            if new:
                p, w = solve(new)
                pts, bands = np.vstack((pts, p)), np.vstack((bands, w))
                keys |= new
            trace.append(all_pair_edges(bands))
        traces.append(trace)
        point_counts.append(len(pts))
        samples.append({'resolution': resolution, 'k_points': pts, 'bands': bands})
    edges = np.asarray(traces)
    return {'edge_traces': edges, 'convergence': summarize_convergence(edges),
            'point_counts': point_counts, 'samples': samples}


def _task(item):
    from phc2d.data.full_cell import FullCellStructureSpec
    from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig, make_adaptive_te_solver

    output, record, k = item
    cell = int(record['cell'])
    structure = FullCellStructureSpec.from_mapping(record['structure'])
    coarse = np.asarray(record['coarse_bands'], dtype=float)
    if coarse.ndim != 2 or len(coarse) != len(k) or coarse.shape[1] < 10 or not np.isfinite(coarse).all():
        raise ValueError(f'invalid frozen coarse spectrum for {cell}')
    started = time.process_time()

    def factory(resolution):
        cfg = FullCellMpbBandSolverConfig(num_bands=10, resolution=resolution, polarization='TE',
                                          epsilon_air=1., epsilon_material=8.9,
                                          eigensolver_tolerance=1e-9, band_guard_count=1)
        return make_adaptive_te_solver(structure, cfg)

    result = solve_shared_edges(factory, k, coarse[:, :10])
    directory = Path(output) / str(cell)
    directory.mkdir()
    for sample in result['samples']:
        np.savez_compressed(directory / f"r{sample['resolution']}.npz",
                            k=sample['k_points'], bands=sample['bands'])
    conv = result['convergence']
    row = {'cell': cell, 'group': record['group'], 'cpu_seconds': time.process_time()-started,
           'edge_traces': result['edge_traces'].tolist(), 'point_counts': result['point_counts'],
           **{name: value.tolist() for name, value in conv.items()}}
    (directory / 'result.json').write_text(json.dumps(row), encoding='utf8')
    return row


def run(roster: Path, output: Path, *, workers: int):
    if output.exists():
        raise FileExistsError(output)
    raw = roster.read_bytes()
    source = json.loads(raw)
    rows, k = source['rows'], np.asarray(source['k_points'], dtype=float)
    if (workers < 1 or not rows or k.ndim != 2 or k.shape[1] != 2 or not np.isfinite(k).all()
            or len({int(r['cell']) for r in rows}) != len(rows)):
        raise ValueError('invalid frozen shared-reference roster')
    output.mkdir(parents=True)
    manifest = {'roster_sha256': hashlib.sha256(raw).hexdigest(), 'resolutions': [64, 96, 128],
                'levels': 4, 'pairs': list(range(1, 10)), 'cases': len(rows),
                'scope': 'independent shared-grid MPB reference; no model outputs'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    start = time.monotonic()
    completed = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn')) as pool:
        for result in pool.map(_task, [(str(output), r, k) for r in rows]):
            completed.append(result)
            with (output / 'partial.jsonl').open('a', encoding='utf8') as handle:
                handle.write(json.dumps(result) + '\n')
    summary = {'completed': len(completed), 'expected': len(rows), 'wall_seconds': time.monotonic()-start,
               'summed_process_cpu_seconds': sum(r['cpu_seconds'] for r in completed)}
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

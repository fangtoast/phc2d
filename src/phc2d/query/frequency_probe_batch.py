"""Evaluate matched query heads on frozen independent MPB probe frequencies."""
from __future__ import annotations

import argparse
import io
import json
import tarfile
from pathlib import Path

import numpy as np

from phc2d.query.comparison import PeriodicInterpolator
from phc2d.query.frozen_models import file_sha256, load_query_model
from phc2d.query.nine_pair_pipeline import benchmark_interleaved
from phc2d.query.probe_metrics import frequency_probe_metrics
from phc2d.query.targeted_batch import load_cells
from phc2d.workflows.physics.query_coarse import coarse_grid


def load_probe_archive(path):
    """Read both solver resolutions without extracting untrusted paths."""
    values = {}
    with tarfile.open(path, 'r:gz') as tar:
        for member in tar:
            parts = Path(member.name).parts
            if len(parts) != 2 or parts[0] != 'results' or not parts[1].endswith('.npz'):
                continue
            stem = Path(parts[1]).stem
            cell, sep, resolution = stem.rpartition('_r')
            if not sep or not cell.isdigit() or resolution not in ('64', '128'):
                continue
            key = int(cell), int(resolution)
            if key in values:
                raise ValueError('duplicate probe result')
            with np.load(io.BytesIO(tar.extractfile(member).read()), allow_pickle=False) as data:
                values[key] = {'k': data['k'], 'bands': data['bands'], 'category': data['category']}
    cells = {cell for cell, _ in values}
    if not cells or set(values) != {(cell, r) for cell in cells for r in (64, 128)}:
        raise ValueError('incomplete two-resolution probe archive')
    for cell in cells:
        a, b = values[cell, 64], values[cell, 128]
        if not np.array_equal(a['k'], b['k']) or not np.array_equal(a['category'], b['category']):
            raise ValueError('resolution probe points do not match')
    return values


def run(roster, geometry, probe_archive, fixed_dir, query_dir, output, *, fixed_sha256, query_sha256,
        probe_sha256, warmups=20, repeats=5, smoke=False, limit=None):
    import torch
    from phc2d.query.cached_oracles import ContinuousBandOracle

    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if not torch.cuda.is_available() or file_sha256(probe_archive) != probe_sha256:
        raise ValueError('CUDA or frozen MPB archive hash mismatch')
    rows, images = load_cells(roster, geometry)
    probes = load_probe_archive(probe_archive)
    if {int(r['cell']) for r in rows} != {cell for cell, _ in probes}:
        raise ValueError('geometry and independent probes differ')
    if limit is not None:
        if limit < 1:
            raise ValueError('limit must be positive')
        rows = rows[:limit]
    torch.set_num_threads(4)
    fixed = load_query_model(fixed_dir, model_sha256=fixed_sha256, smoke=smoke)
    query = load_query_model(query_dir, model_sha256=query_sha256, smoke=smoke)
    if fixed['kind'] != 'dense' or query['kind'] != 'k_conditioned':
        raise ValueError('paired model heads are not fixed and continuous')
    kgrid = coarse_grid()
    output.mkdir(parents=True)
    manifest = {'roster_sha256': file_sha256(roster), 'geometry_sha256': file_sha256(geometry),
                'probe_sha256': probe_sha256, 'fixed_sha256': fixed['model_hash'],
                'query_sha256': query['model_hash'], 'warmups': warmups, 'repeats': repeats,
                'stage': 'smoke' if smoke else 'remote_mpb_evaluation', 'cases': len(rows),
                'scope': 'same-resolution and r128 MPB probes; formal WSL acceptance pending'}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    records = []
    with (output/'partial.jsonl').open('w', encoding='utf8') as stream:
        for row in rows:
            cell = int(row['cell']); image = images[int(row['image_index'])]
            points = probes[cell, 64]['k']
            def fixed_predict():
                x = torch.as_tensor(image[None], dtype=torch.float32, device='cuda')
                with torch.no_grad():
                    w = (fixed['model'](x)*torch.as_tensor(fixed['std'], device='cuda')
                         + torch.as_tensor(fixed['mean'], device='cuda'))[0].cpu().numpy()
                return PeriodicInterpolator(kgrid, w, kind='cubic')(points)
            def query_predict():
                return ContinuousBandOracle(query['model'], image, query['mean'], query['std']).frequencies(points)
            predictions = {'fixed_cubic': fixed_predict(), 'continuous': query_predict()}
            timing = benchmark_interleaved({'fixed_cubic': fixed_predict, 'continuous': query_predict},
                                           warmups=warmups, repeats=repeats, synchronize=torch.cuda.synchronize)
            score = {name: {str(resolution): frequency_probe_metrics(pred, probes[cell, resolution]['bands'][:, :10],
                                                                      probes[cell, resolution]['category'])
                            for resolution in (64, 128)} for name, pred in predictions.items()}
            record = {'cell': cell, 'band': int(row['band']), 'group': row['group'], 'metrics': score, 'timing': timing}
            records.append(record); stream.write(json.dumps(record)+'\n')
    result = {'completed': len(records), 'expected': len(rows), 'stage': manifest['stage']}
    (output/'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('roster', 'geometry', 'probe-archive', 'fixed-dir', 'query-dir', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('fixed-sha256', 'query-sha256', 'probe-sha256'):
        parser.add_argument('--'+name, required=True)
    parser.add_argument('--warmups', type=int, default=20)
    parser.add_argument('--repeats', type=int, default=5)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--smoke', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.geometry, args.probe_archive, args.fixed_dir, args.query_dir, args.output,
                         fixed_sha256=args.fixed_sha256, query_sha256=args.query_sha256, probe_sha256=args.probe_sha256,
                         warmups=args.warmups, repeats=args.repeats, smoke=args.smoke, limit=args.limit)))


if __name__ == '__main__':
    main()

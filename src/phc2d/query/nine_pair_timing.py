"""Interleave complete nine-pair pipelines on one GPU and frozen geometries."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.query.frozen_models import file_sha256, load_frozen_models, load_query_model
from phc2d.query.model_predictor import make_query_predictor
from phc2d.query.nine_pair_batch import load_cells
from phc2d.query.nine_pair_pipeline import benchmark_many, evaluate_nine_pairs, full_nine_pair_eigen, nine_pair_candidate_pool
from phc2d.workflows.physics.query_coarse import coarse_grid


def run(roster, geometry, protocol, output, *, protocol_sha256, fixed_dir, query_dir, guided_dir,
        eigen_dir, fixed_sha256, query_sha256, guided_sha256, eigen_sha256,
        warmups=20, repeats=5, smoke=False, limit=None):
    import torch
    from phc2d.query.cached_oracles import HybridBandOracle

    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if not torch.cuda.is_available() or file_sha256(protocol) != protocol_sha256:
        raise ValueError('CUDA or locked protocol hash mismatch')
    locked = json.loads(Path(protocol).read_text(encoding='utf8'))
    if not locked['locked_before_nine_pair_test_labels']:
        raise ValueError('nine-pair protocol was not locked')
    strategy = locked['strategy']
    rows, images = load_cells(roster, geometry)
    if limit is not None:
        if not smoke or limit < 1:
            raise ValueError('cell limit is allowed only for preflight')
        rows = rows[:limit]
    torch.set_num_threads(4)
    k = coarse_grid()
    fixed = load_frozen_models(fixed_dir, eigen_dir, images.shape[1:], k, eigen_sha256=eigen_sha256,
                               model_sha256=fixed_sha256, smoke=smoke)
    query = load_query_model(query_dir, model_sha256=query_sha256, smoke=smoke)
    guided = load_query_model(guided_dir, model_sha256=guided_sha256, smoke=smoke)
    if ([fixed['kind'], query['kind'], guided['kind']] != ['dense', 'k_conditioned', 'k_conditioned']
            or len({fixed['seed'], query['seed'], guided['seed']}) != 1
            or len({fixed['dataset_sha256'], query['dataset_sha256'], guided['dataset_sha256']}) != 1
            or len({fixed['initial_backbone_sha256'], query['initial_backbone_sha256'], guided['initial_backbone_sha256']}) != 1):
        raise ValueError('timed heads do not share seed, dataset and initial backbone')
    image_by_cell = {int(row['cell']): images[int(row['image_index'])] for row in rows}
    eigen = fixed['eigen']

    def model_call(frozen, cell, reviewed):
        image = image_by_cell[cell]
        predictor = make_query_predictor(frozen, image)
        pool = nine_pair_candidate_pool(predictor.frequencies, k, strategy=strategy,
                                        batch_value_and_gradient=predictor.gradients)
        if reviewed:
            physical = HybridBandOracle(eigen, image)
            return evaluate_nine_pairs(predictor.frequencies, physical.frequencies, pool['points'], review_budget=32)
        bands = np.asarray(predictor.frequencies(pool['points']))
        return bands[:, 1:].min(axis=0)-bands[:, :-1].max(axis=0)

    def physical_call(cell):
        oracle = HybridBandOracle(eigen, image_by_cell[cell])
        return full_nine_pair_eigen(oracle.frequencies, k)

    methods = {'fixed': lambda cell: model_call(fixed, cell, False),
               'fixed_review': lambda cell: model_call(fixed, cell, True),
               'continuous': lambda cell: model_call(query, cell, False),
               'continuous_review': lambda cell: model_call(query, cell, True),
               'guided': lambda cell: model_call(guided, cell, False),
               'guided_review': lambda cell: model_call(guided, cell, True),
               'full_eigen': physical_call}
    torch.cuda.reset_peak_memory_stats()
    timing = benchmark_many(methods, [int(row['cell']) for row in rows], warmups=warmups,
                            repeats=repeats, synchronize=torch.cuda.synchronize)
    for row, source in zip(timing['rows'], rows):
        row['group'] = source['group']
    output.mkdir(parents=True)
    manifest = {'stage': 'smoke' if smoke else 'timing', 'roster_sha256': file_sha256(roster),
                'geometry_sha256': file_sha256(geometry), 'protocol_sha256': protocol_sha256,
                'model_sha256': {'fixed': fixed['model_hash'], 'continuous': query['model_hash'],
                                 'guided': guided['model_hash']}, 'reviewer_sha256': eigen_sha256,
                'seed': fixed['seed'], 'strategy': strategy, 'physical_budget': 32,
                'gpu': torch.cuda.get_device_name(), 'peak_gpu_bytes': torch.cuda.max_memory_allocated(),
                'scope': 'host geometry to returned nine pairs; transfer, encoding and physical search included'}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    (output/'timings.json').write_text(json.dumps(timing), encoding='utf8')
    result = {'completed': len(rows), 'expected': len(rows), 'stage': manifest['stage']}
    (output/'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('roster', 'geometry', 'protocol', 'fixed-dir', 'query-dir', 'guided-dir', 'eigen-dir', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('protocol-sha256', 'fixed-sha256', 'query-sha256', 'guided-sha256', 'eigen-sha256'):
        parser.add_argument('--'+name, required=True)
    parser.add_argument('--warmups', type=int, default=20)
    parser.add_argument('--repeats', type=int, default=5)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--smoke', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.geometry, args.protocol, args.output, protocol_sha256=args.protocol_sha256,
                         fixed_dir=args.fixed_dir, query_dir=args.query_dir, guided_dir=args.guided_dir,
                         eigen_dir=args.eigen_dir, fixed_sha256=args.fixed_sha256, query_sha256=args.query_sha256,
                         guided_sha256=args.guided_sha256, eigen_sha256=args.eigen_sha256,
                         warmups=args.warmups, repeats=args.repeats, limit=args.limit, smoke=args.smoke)))


if __name__ == '__main__':
    main()

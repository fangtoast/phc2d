"""Run a locked nine-pair model and shared F-Eigen review on frozen cells."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from phc2d.query.frozen_models import file_sha256, load_frozen_models
from phc2d.query.model_predictor import make_query_predictor
from phc2d.query.nine_pair_pipeline import evaluate_nine_pairs, full_nine_pair_eigen, nine_pair_candidate_pool
from phc2d.workflows.physics.query_coarse import coarse_grid


def load_cells(roster_path, geometry_path):
    roster = json.loads(Path(roster_path).read_text(encoding='utf8'))
    with np.load(geometry_path, allow_pickle=False) as data:
        images = np.asarray(data['area'], dtype=np.float32)
    rows = roster['rows']
    if (not rows or images.ndim != 3 or not np.isfinite(images).all()
            or file_sha256(geometry_path) != roster['geometry_sha256']
            or len({int(row['cell']) for row in rows}) != len(rows)):
        raise ValueError('invalid frozen nine-pair cohort')
    for row in rows:
        if (set(row) != {'cell', 'image_index', 'group'} or
                not 0 <= int(row['image_index']) < len(images)):
            raise ValueError('prediction roster has invalid identity or contains extra data')
    return rows, images


def run(roster_path, geometry_path, model_dir, eigen_dir, output, *, model_sha256, eigen_sha256,
        strategy, budgets=(16, 32, 64), include_full_eigen=False, reviewer_gate='not_evaluated',
        smoke=False, limit=None):
    import torch
    from phc2d.query.cached_oracles import HybridBandOracle

    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if (not torch.cuda.is_available() or strategy not in ('coarse', 'grid', 'gradient')
            or not budgets or any(b < 1 for b in budgets)
            or reviewer_gate not in ('passed', 'failed', 'not_evaluated')):
        raise ValueError('invalid CUDA, strategy, budgets or gate')
    rows, images = load_cells(roster_path, geometry_path)
    if limit is not None:
        if limit < 1:
            raise ValueError('limit must be positive')
        rows = rows[:limit]
    torch.set_num_threads(4)
    k = coarse_grid()
    frozen = load_frozen_models(model_dir, eigen_dir, images.shape[1:], k, eigen_sha256=eigen_sha256,
                                model_sha256=model_sha256, smoke=smoke)
    eigen, kind = frozen['eigen'], frozen['kind']
    output.mkdir(parents=True)
    manifest = {'roster_sha256': file_sha256(roster_path), 'geometry_sha256': file_sha256(geometry_path),
                'model_sha256': frozen['model_hash'], 'model_epoch': frozen['model_epoch'], 'model_head': kind,
                'reviewer_sha256': eigen_sha256, 'reviewer_original_f2b_gate': reviewer_gate,
                'strategy': strategy, 'budgets': list(budgets), 'stage': 'smoke' if smoke else 'frozen_predictions',
                'query_count_note': 'predictor_counts separates frequency points and gradient calls; dense counts are interpolation points',
                'mpb_reference_loaded': False, 'cases': len(rows)}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    results = []
    for row in rows:
        torch.cuda.synchronize(); begin = time.perf_counter()
        image = images[int(row['image_index'])]
        counter = make_query_predictor(frozen, image)
        torch.cuda.synchronize(); model_encode = time.perf_counter()-begin
        started = time.perf_counter(); physical = HybridBandOracle(eigen, image); torch.cuda.synchronize()
        reviewer_encode = time.perf_counter()-started
        started = time.perf_counter()
        pool = nine_pair_candidate_pool(counter.frequencies, k, strategy=strategy, batch_value_and_gradient=counter.gradients)
        torch.cuda.synchronize(); pool_seconds = time.perf_counter()-started
        record = {'cell': int(row['cell']), 'group': row['group'], 'model_encoding_seconds': model_encode,
                  'reviewer_encoding_seconds': reviewer_encode, 'candidate_pool_seconds': pool_seconds,
                  'candidate_pool_size': len(pool['points']), 'candidate_searches': pool['searches'], 'methods': {}}
        for budget in budgets:
            record['methods'][str(budget)] = evaluate_nine_pairs(
                counter.frequencies, physical.frequencies, pool['points'], review_budget=budget, synchronize=torch.cuda.synchronize)
        record['predictor_counts'] = counter.snapshot()
        if include_full_eigen:
            torch.cuda.synchronize(); started = time.perf_counter()
            full = full_nine_pair_eigen(physical.frequencies, k)
            torch.cuda.synchronize(); record['full_eigen'] = {**full, 'search_seconds': time.perf_counter()-started}
        results.append(record)
        with (output/'partial.jsonl').open('a', encoding='utf8') as stream:
            stream.write(json.dumps(record)+'\n')
    summary = {'completed': len(results), 'expected': len(rows), 'stage': manifest['stage'],
               'reviewer_original_f2b_gate': reviewer_gate}
    (output/'results.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('roster', 'geometry', 'model-dir', 'eigen-dir', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--model-sha256', required=True)
    parser.add_argument('--eigen-sha256', required=True)
    parser.add_argument('--strategy', choices=('coarse', 'grid', 'gradient'), required=True)
    parser.add_argument('--budgets', nargs='+', type=int, default=[16, 32, 64])
    parser.add_argument('--include-full-eigen', action='store_true')
    parser.add_argument('--reviewer-gate', choices=('passed', 'failed', 'not_evaluated'), default='not_evaluated')
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--limit', type=int)
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.geometry, args.model_dir, args.eigen_dir, args.output,
                         model_sha256=args.model_sha256, eigen_sha256=args.eigen_sha256,
                         strategy=args.strategy, budgets=tuple(args.budgets),
                         include_full_eigen=args.include_full_eigen, reviewer_gate=args.reviewer_gate,
                         smoke=args.smoke, limit=args.limit)))


if __name__ == '__main__':
    main()

"""Run frozen model-only and F-Eigen-reviewed targeted searches."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
from phc2d.query.comparison import PeriodicInterpolator, adaptive_band_edges
from phc2d.query.frozen_models import load_frozen_models
from phc2d.query.targeted_pipeline import CountingPredictor, evaluate_case
from phc2d.workflows.physics.query_coarse import coarse_grid


def _sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def load_cells(roster_path, geometry_path):
    """Read frozen identities and images only; reject accidental truth fields."""
    roster = json.loads(Path(roster_path).read_text(encoding='utf8'))
    with np.load(geometry_path, allow_pickle=False) as data:
        images = np.asarray(data['area'], dtype=np.float32)
    rows = roster['rows']
    if (not rows or images.ndim != 3 or not np.isfinite(images).all()
            or _sha(geometry_path) != roster['geometry_sha256']
            or len({int(row['cell']) for row in rows}) != len(rows)):
        raise ValueError('invalid frozen prediction cohort')
    for row in rows:
        if (set(row) != {'cell', 'image_index', 'band', 'group'} or
                not 0 <= int(row['image_index']) < len(images) or not 1 <= int(row['band']) <= 9):
            raise ValueError('prediction roster has invalid identity or contains extra data')
    return rows, images


def run(roster_path, geometry_path, model_dir, eigen_dir, output, *, eigen_sha256,
        budgets=(8, 16, 32), limit=None, smoke=False, reviewer_gate='not_evaluated',
        model_sha256=None, include_full_eigen=False):
    import torch
    from phc2d.query.cached_oracles import ContinuousBandOracle, HybridBandOracle

    roster_path, geometry_path, model_dir, eigen_dir, output = map(Path,
        (roster_path, geometry_path, model_dir, eigen_dir, output))
    if output.exists():
        raise FileExistsError(output)
    if (not torch.cuda.is_available() or not budgets or any(b < 1 for b in budgets)
            or reviewer_gate not in ('passed', 'failed', 'not_evaluated')):
        raise ValueError('CUDA and positive review budgets are required')
    rows, images = load_cells(roster_path, geometry_path)
    if limit is not None:
        if limit < 1:
            raise ValueError('limit must be positive')
        rows = rows[:limit]
    torch.set_num_threads(4)
    k = coarse_grid()
    frozen = load_frozen_models(model_dir, eigen_dir, images.shape[1:], k, eigen_sha256=eigen_sha256,
                                model_sha256=model_sha256, smoke=smoke)
    model, eigen, mean, std, kind = (frozen[key] for key in ('model', 'eigen', 'mean', 'std', 'kind'))
    output.mkdir(parents=True)
    manifest = {'roster_sha256': _sha(roster_path), 'geometry_sha256': _sha(geometry_path),
                'model_sha256': frozen['model_hash'], 'model_epoch': frozen['model_epoch'],
                'model_head': kind, 'reviewer_sha256': eigen_sha256, 'budgets': list(budgets),
                'stage': 'smoke' if smoke else 'frozen_predictions',
                'reviewer_original_f2b_gate': reviewer_gate,
                'query_count_note': 'predictor_counts separates frequency points and gradient calls; dense counts are interpolation points',
                'mpb_reference_loaded': False, 'cases': len(rows)}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    results = []
    for row in rows:
        torch.cuda.synchronize(); begin = time.perf_counter()
        image = images[int(row['image_index'])]
        x = torch.as_tensor(image[None], dtype=torch.float32, device='cuda')
        if kind == 'dense':
            with torch.no_grad():
                grid = (model(x) * torch.as_tensor(std, device='cuda') + torch.as_tensor(mean, device='cuda'))[0].cpu().numpy()
            interpolation = PeriodicInterpolator(k, grid, kind='cubic')
            predict = interpolation
            def gradient(point, band):
                q = np.asarray(point, dtype=float)
                h = 1e-4
                offsets = np.asarray([[h, 0], [-h, 0], [0, h], [0, -h]])
                f = interpolation(np.vstack((q, q + offsets)))[:, band-1]
                return float(f[0]), np.asarray([(f[1]-f[2])/(2*h), (f[3]-f[4])/(2*h)])
        else:
            oracle = ContinuousBandOracle(model, image, mean, std)
            predict, gradient = oracle.frequencies, oracle.frequency_and_gradient
        counter = CountingPredictor(predict, gradient, gradient_frequency_points=5 if kind == 'dense' else 1)
        torch.cuda.synchronize(); model_encoding_seconds = time.perf_counter()-begin
        reviewer_start = time.perf_counter()
        physical = HybridBandOracle(eigen, image)
        torch.cuda.synchronize(); reviewer_encoding_seconds = time.perf_counter()-reviewer_start
        record = {'cell': int(row['cell']), 'band': int(row['band']), 'group': row['group'],
                  'model_encoding_seconds': model_encoding_seconds,
                  'reviewer_encoding_seconds': reviewer_encoding_seconds, 'methods': {}}
        for budget in budgets:
            for search, grad in (('grid', None), ('gradient', gradient)):
                before = counter.snapshot()
                score = evaluate_case(counter.frequencies, physical.frequencies, k, int(row['band']),
                                      review_budget=budget, value_and_gradient=counter.gradient if grad else None,
                                      synchronize=torch.cuda.synchronize)
                after = counter.snapshot()
                score['predictor_counts'] = {key: after[key]-before[key] for key in before}
                record['methods'][f'{search}_{budget}'] = score
        if include_full_eigen:
            torch.cuda.synchronize(); started = time.perf_counter()
            full = adaptive_band_edges(physical.frequencies, k, int(row['band']), initial_step=1/9, levels=4)
            torch.cuda.synchronize()
            record['full_eigen'] = {**full, 'search_seconds': time.perf_counter()-started}
        results.append(record)
        with (output / 'partial.jsonl').open('a', encoding='utf8') as stream:
            stream.write(json.dumps(record) + '\n')
    summary = {'completed': len(results), 'expected': len(rows), 'stage': manifest['stage'],
               'reviewer_original_f2b_gate': manifest['reviewer_original_f2b_gate']}
    (output / 'results.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('roster', 'geometry', 'model-dir', 'eigen-dir', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    parser.add_argument('--eigen-sha256', required=True)
    parser.add_argument('--budgets', nargs='+', type=int, default=[8, 16, 32])
    parser.add_argument('--limit', type=int)
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--reviewer-gate', choices=('passed', 'failed', 'not_evaluated'), default='not_evaluated')
    parser.add_argument('--model-sha256')
    parser.add_argument('--include-full-eigen', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.roster, args.geometry, args.model_dir, args.eigen_dir, args.output,
                         eigen_sha256=args.eigen_sha256, budgets=tuple(args.budgets),
                         limit=args.limit, smoke=args.smoke, reviewer_gate=args.reviewer_gate,
                         model_sha256=args.model_sha256, include_full_eigen=args.include_full_eigen)), flush=True)


if __name__ == '__main__':
    main()

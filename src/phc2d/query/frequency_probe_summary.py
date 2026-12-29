"""Summarize paired matched-query experiments by seed and geometry stratum."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def summarize(seed_records, *, resamples=10000, seed=0):
    """Bootstrap mothers after averaging matched seeds, never treating seeds as mothers."""
    if len(seed_records) != 3 or resamples < 1:
        raise ValueError('expected three matched seed result sets')
    maps = [{int(r['cell']): r for r in rows} for rows in seed_records]
    cells = set(maps[0])
    if not cells or any(set(m) != cells or len(m) != len(rows) for m, rows in zip(maps, seed_records)):
        raise ValueError('seed cohorts do not match')
    groups = sorted({r['group'] for r in maps[0].values()})
    if any(m[cell]['group'] != maps[0][cell]['group'] for m in maps for cell in cells):
        raise ValueError('seed geometry strata do not match')
    rng = np.random.default_rng(seed)
    summary = []
    for group in groups:
        subset = sorted(cell for cell in cells if maps[0][cell]['group'] == group)
        for resolution in ('64', '128'):
            for category in ('grid', 'offgrid', 'boundary', 'extrema'):
                for metric in ('mae', 'mre_pct'):
                    values = []
                    for model in ('fixed_cubic', 'continuous'):
                        values.append(np.asarray([[m[cell]['metrics'][model][resolution][category][metric]
                                                   for cell in subset] for m in maps], dtype=object))
                    valid = np.asarray([all(v is not None and np.isfinite(float(v))
                                            for array in values for v in array[:, j]) for j in range(len(subset))])
                    if not valid.any():
                        summary.append({'group': group, 'resolution': resolution, 'category': category,
                                        'metric': metric, 'mothers': 0, 'assessable': False})
                        continue
                    fixed_seeds, continuous_seeds = (array[:, valid].astype(float) for array in values)
                    fixed, continuous = fixed_seeds.mean(axis=0), continuous_seeds.mean(axis=0)
                    delta = continuous-fixed
                    samples = np.empty(resamples)
                    for i in range(resamples):
                        idx = rng.integers(0, len(delta), size=len(delta)); samples[i] = delta[idx].mean()
                    summary.append({'group': group, 'resolution': resolution, 'category': category,
                                    'metric': metric, 'mothers': len(delta), 'assessable': True,
                                    'fixed_mean': float(fixed.mean()), 'continuous_mean': float(continuous.mean()),
                                    'fixed_seed_means': fixed_seeds.mean(axis=1).tolist(),
                                    'continuous_seed_means': continuous_seeds.mean(axis=1).tolist(),
                                    'continuous_minus_fixed': float(delta.mean()),
                                    'paired_95_interval': np.quantile(samples, [.025, .975]).tolist()})
        for model in ('fixed_cubic', 'continuous'):
            times = [value for m in maps for cell in subset for value in m[cell]['timing'][model]['seconds']]
            if not times or any(not np.isfinite(t) or t <= 0 for t in times):
                raise ValueError('invalid measured latency')
            summary.append({'group': group, 'model': model, 'metric': 'end_to_end_latency_seconds',
                            'mothers': len(subset), 'repetitions': len(times),
                            'median': float(np.median(times)), 'p95': float(np.quantile(times, .95)),
                            'seed_medians': [float(np.median([value for cell in subset
                                for value in m[cell]['timing'][model]['seconds']])) for m in maps]})
    return {'status': 'remote_mpb_summary_formal_wsl_pending', 'seed_count': 3, 'resamples': resamples,
            'mothers': len(cells), 'stratified': summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed-dirs', nargs=3, type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    records = []
    for path in args.seed_dirs:
        result = json.loads((path/'results.json').read_text(encoding='utf8'))
        rows = [json.loads(line) for line in (path/'partial.jsonl').read_text(encoding='utf8').splitlines()]
        if result['stage'] != 'remote_mpb_evaluation' or result['completed'] != result['expected'] or len(rows) != result['completed']:
            raise ValueError('incomplete paired frequency-probe evaluation')
        records.append(rows)
    result = summarize(records)
    if args.output.exists():
        raise FileExistsError(args.output)
    args.output.write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps({'status': result['status'], 'mothers': result['mothers']}))


if __name__ == '__main__':
    main()

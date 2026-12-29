"""Score targeted model records against archived independent MPB results."""
from __future__ import annotations

import argparse
import io
import json
import tarfile
from collections import defaultdict
from pathlib import Path

import numpy as np

from phc2d.query.targeted_metrics import paired_omission_improvement
from phc2d.query.targeted_scoring import score_full_eigen, score_method
from phc2d.query.frozen_models import file_sha256


def _reference_archive(path):
    rows, arrays = {}, {}
    with tarfile.open(path, 'r:gz') as tar:
        for member in tar:
            if member.name == 'results/partial.jsonl':
                stream = tar.extractfile(member)
                for line in stream:
                    row = json.loads(line); cell = int(row['cell'])
                    if cell in rows:
                        raise ValueError('duplicate reference case')
                    rows[cell] = row
            elif member.name.endswith('_128.npz'):
                parts = Path(member.name).parts
                if len(parts) != 3 or parts[0] != 'results' or not parts[1].isdigit():
                    continue
                cell = int(parts[1])
                if parts[2] != f'{cell}_128.npz' or cell in arrays:
                    raise ValueError('invalid or duplicate reference spectrum')
                with np.load(io.BytesIO(tar.extractfile(member).read()), allow_pickle=False) as data:
                    arrays[cell] = (data['k'], data['w'])
    if not rows or set(rows) != set(arrays):
        raise ValueError('missing reference cases')
    return {cell: (row, *arrays[cell]) for cell, row in rows.items()}


def _same_k_archive(path):
    rows, arrays = {}, {}
    with tarfile.open(path, 'r:gz') as tar:
        for member in tar:
            if member.name == 'results/partial.jsonl':
                for line in tar.extractfile(member):
                    row = json.loads(line); cell = int(row['cell'])
                    if cell in rows:
                        raise ValueError('duplicate same-k case')
                    rows[cell] = row['method_indices']
            elif member.name.startswith('results/') and member.name.endswith('.npz'):
                parts = Path(member.name).parts
                if len(parts) != 2 or not Path(parts[1]).stem.isdigit():
                    continue
                cell = int(Path(parts[1]).stem)
                if cell in arrays:
                    raise ValueError('duplicate same-k spectrum')
                with np.load(io.BytesIO(tar.extractfile(member).read()), allow_pickle=False) as data:
                    arrays[cell] = data['bands']
    if not rows or set(rows) != set(arrays):
        raise ValueError('missing same-k cases')
    return {cell: (mapping, arrays[cell]) for cell, mapping in rows.items()}


def summarize(rows):
    """Keep each model, seed, band, and sample stratum independently visible."""
    buckets = defaultdict(list)
    for row in rows:
        buckets[(row['model'], row['method'], row['group'], row['band'])].append(row)
    summary = []
    for (model, method, group, band), group_rows in sorted(buckets.items()):
        narrow = [r for r in group_rows if r['reference_category'] == 'A' and r['reference_gap'] <= .005]
        closed = [r for r in group_rows if r['reference_category'] == 'B']
        determinate = [r for r in group_rows if r['reference_category'] != 'C']
        count_open = lambda name, sample: sum(r[name] > 0 for r in sample)
        summary.append({'model': model, 'method': method, 'group': group, 'band': band,
                        'cases': len(group_rows), 'narrow': len(narrow), 'closed': len(closed),
                        'unknown': sum(r['reference_category'] == 'C' for r in group_rows),
                        'model_narrow_recovered': count_open('model_gap', narrow),
                        'reviewer_narrow_recovered': count_open('reviewer_gap', narrow),
                        'model_closed_false_open': count_open('model_gap', closed),
                        'reviewer_closed_false_open': count_open('reviewer_gap', closed),
                        'determinate_cases': len(determinate),
                        'mean_omission': float(np.mean([r['omission_overestimate'] for r in determinate])) if determinate else None,
                        'mean_reviewer_same_k_mae': float(np.mean([r['reviewer_same_k_mae'] for r in group_rows]))})
    return summary


def paired_derivative(rows, baseline_group='teacher_freq', candidate_group='teacher_grad', method='gradient_16',
                      *, candidate_method=None, stratum=None):
    """Compare matched seeds on mothers with a determinate independent reference."""
    candidate_method = candidate_method or method
    eligible = [r for r in rows if r['reference_category'] != 'C' and (stratum is None or r.get('group') == stratum)]
    lookup = {(r['model'], r['method'], r['cell']): r for r in eligible}
    mothers = sorted({r['cell'] for r in eligible})
    a, b = [], []
    for seed in range(3):
        left, right = f'{baseline_group}_seed{seed}', f'{candidate_group}_seed{seed}'
        valid = [cell for cell in mothers if (left, method, cell) in lookup and (right, candidate_method, cell) in lookup]
        if seed == 0:
            common = valid
        elif valid != common:
            raise ValueError('seed-paired mothers differ')
        a.append([lookup[(left, method, cell)]['omission_overestimate'] for cell in common])
        b.append([lookup[(right, candidate_method, cell)]['omission_overestimate'] for cell in common])
    if not common:
        return {'assessable': False, 'reason': 'no matched determinate mothers'}
    return {'assessable': True, **paired_omission_improvement(a, b)}


def development_discordance(rows, *, group='teacher_grad', method='gradient_16'):
    """Report paired narrow-gap decisions per seed on development mothers."""
    baseline = {r['cell']: r for r in rows if r['model'] == 'full_eigen' and r['method'] == 'full_eigen'
                and r['reference_category'] == 'A' and 0 < r['reference_gap'] <= .005}
    result = []
    for seed in range(3):
        candidate = {r['cell']: r for r in rows if r['model'] == f'{group}_seed{seed}' and r['method'] == method
                     and r['reference_category'] == 'A' and 0 < r['reference_gap'] <= .005}
        cells = sorted(set(baseline) & set(candidate))
        a = [candidate[cell]['reviewer_gap'] > 0 for cell in cells]
        b = [baseline[cell]['reviewer_gap'] > 0 for cell in cells]
        discordant = sum(x != y for x, y in zip(a, b))
        result.append({'seed': seed, 'matched_narrow_mothers': len(cells), 'discordant_mothers': discordant,
                       'discordance_rate': discordant/len(cells) if cells else None})
    return result


def run(prediction_dirs, reference_archives, same_k_archives, output, *, freeze_manifest,
        reference_sha256, same_k_sha256):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    frozen = json.loads(Path(freeze_manifest).read_text(encoding='utf8'))
    if (len(reference_archives) != len(reference_sha256) or len(same_k_archives) != len(same_k_sha256)
            or any(file_sha256(p) != h for p, h in zip(reference_archives, reference_sha256))
            or any(file_sha256(p) != h for p, h in zip(same_k_archives, same_k_sha256))):
        raise ValueError('independent physical archive hash mismatch')
    references, same_k = {}, {}
    for archive in reference_archives:
        part = _reference_archive(archive)
        if set(references) & set(part):
            raise ValueError('overlapping reference shards')
        references.update(part)
    for archive in same_k_archives:
        part = _same_k_archive(archive)
        if set(same_k) & set(part):
            raise ValueError('overlapping same-k shards')
        same_k.update(part)
    if not references or set(references) != set(same_k):
        raise ValueError('reference and same-k cohorts differ')
    output.mkdir(parents=True)
    scored, reviewer_gates = [], set()
    for directory in map(Path, prediction_dirs):
        if frozen['prediction_sha256'].get(str(directory)) != file_sha256(directory/'partial.jsonl'):
            raise ValueError(f'prediction changed after freezing: {directory}')
        manifest = json.loads((directory/'manifest.json').read_text(encoding='utf8'))
        reviewer_gates.add(manifest['reviewer_original_f2b_gate'])
        records = [json.loads(line) for line in (directory/'partial.jsonl').read_text(encoding='utf8').splitlines()]
        if (manifest['stage'] != 'frozen_predictions' or manifest['mpb_reference_loaded']
                or {int(r['cell']) for r in records} != set(references)):
            raise ValueError(f'invalid frozen prediction cohort {directory}')
        with (output/'scores.jsonl').open('a', encoding='utf8') as stream:
            for record in records:
                cell = int(record['cell']); ref, k, truth = references[cell]; mapping, same = same_k[cell]
                for method in record['methods']:
                    row = score_method(directory.name, method, record, ref, k, truth, mapping, same)
                    scored.append(row)
                    stream.write(json.dumps(row)+'\n')
                if 'full_eigen' in record:
                    row = score_full_eigen(directory.name, record, ref, mapping, same)
                    scored.append(row)
                    stream.write(json.dumps(row)+'\n')
    if len(reviewer_gates) != 1:
        raise ValueError('inconsistent reviewer gate across predictions')
    result = {'status': 'remote_mpb_scoring_formal_wsl_pending', 'reviewer_f2b_gate': reviewer_gates.pop(),
              'cases': len(references), 'score_rows': len(scored), 'stratified': summarize(scored),
              'teacher_derivative_gradient_16': paired_derivative(scored),
              'teacher_derivative_by_stratum': {group: paired_derivative(scored, stratum=group)
                                               for group in ('random', 'near')},
              'mpb_derivative_gradient_16': paired_derivative(scored, 'mpb_dense', 'mpb_grad'),
              'development_recall_discordance': {strategy: development_discordance(scored, method=f'{strategy}_16')
                                                for strategy in ('grid', 'gradient')},
              'teacher_gradient_search_vs_grid_16': paired_derivative(
                  scored, 'teacher_grad', 'teacher_grad', 'grid_16', candidate_method='gradient_16')}
    (output/'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return {'status': result['status'], 'cases': result['cases'], 'score_rows': result['score_rows']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--predictions', type=Path, nargs='+', required=True)
    parser.add_argument('--reference-archives', type=Path, nargs='+', required=True)
    parser.add_argument('--same-k-archives', type=Path, nargs='+', required=True)
    parser.add_argument('--freeze-manifest', type=Path, required=True)
    parser.add_argument('--reference-sha256', nargs='+', required=True)
    parser.add_argument('--same-k-sha256', nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.predictions, args.reference_archives, args.same_k_archives, args.output,
                         freeze_manifest=args.freeze_manifest, reference_sha256=args.reference_sha256,
                         same_k_sha256=args.same_k_sha256)))


if __name__ == '__main__':
    main()

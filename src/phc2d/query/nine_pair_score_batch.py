"""Score frozen nine-pair predictions against independent MPB references."""
from __future__ import annotations

import argparse
import json
import tarfile
from pathlib import Path

import numpy as np

from phc2d.query.frozen_models import file_sha256
from phc2d.query.paired_validation import classify_reference, paired_gap_comparison, screening_noninferiority


def absolute_counts(predicted, gaps, uncertainty):
    """Report per-seed and per-pair rates plus all-nine determinate accuracy."""
    p = np.asarray(predicted, dtype=float)
    truth = classify_reference(gaps, uncertainty)
    if p.ndim != 3 or p.shape[1:] != truth['narrow'].shape or not np.isfinite(p).all():
        raise ValueError('prediction shape does not match reference')
    open_truth = truth['narrow'] | truth['wide']
    determinate = open_truth | truth['closed']
    all_determinate = determinate.all(axis=1)
    result = []
    for seed in range(len(p)):
        opened = p[seed] > 0
        pair_rows = []
        for pair in range(p.shape[2]):
            n, c = truth['narrow'][:, pair], truth['closed'][:, pair]
            pair_rows.append({'pair': pair+1, 'narrow': int(n.sum()), 'closed': int(c.sum()),
                              'narrow_recovered': int((opened[:, pair] & n).sum()),
                              'closed_false_open': int((opened[:, pair] & c).sum()),
                              'unknown': int(truth['unknown'][:, pair].sum())})
        correct = ((opened == open_truth) | ~determinate).all(axis=1) & all_determinate
        result.append({'seed_index': seed, 'pairs': pair_rows,
                       'all_nine_determinate_mothers': int(all_determinate.sum()),
                       'all_nine_correct_mothers': int(correct.sum())})
    return {'narrow_mothers': int(truth['narrow'].any(axis=1).sum()),
            'closed_mothers': int(truth['closed'].any(axis=1).sum()), 'by_seed': result}


def _references(paths):
    rows = {}
    for path in paths:
        with tarfile.open(path, 'r:gz') as tar:
            stream = tar.extractfile('results/partial.jsonl')
            if stream is None:
                raise ValueError('reference shard lacks results')
            for line in stream:
                row = json.loads(line); cell = int(row['cell'])
                if cell in rows or len(row['gap']) != 9 or len(row['uncertainty']) != 9:
                    raise ValueError('invalid or duplicate nine-pair reference')
                rows[cell] = row
    return rows


def run(prediction_dirs, reference_archives, output, *, freeze_manifest, reference_sha256):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    frozen = json.loads(Path(freeze_manifest).read_text(encoding='utf8'))
    if len(reference_archives) != len(reference_sha256) or any(file_sha256(p) != h for p, h in zip(reference_archives, reference_sha256)):
        raise ValueError('nine-pair reference archive hash mismatch')
    references = _references(reference_archives)
    if not references:
        raise ValueError('empty nine-pair reference')
    predictions, gates = {}, set()
    for directory in map(Path, prediction_dirs):
        if frozen['prediction_sha256'].get(str(directory)) != file_sha256(directory/'partial.jsonl'):
            raise ValueError('nine-pair prediction changed after freezing')
        manifest = json.loads((directory/'manifest.json').read_text(encoding='utf8'))
        records = [json.loads(line) for line in (directory/'partial.jsonl').read_text(encoding='utf8').splitlines()]
        if (manifest['stage'] != 'frozen_predictions' or manifest['mpb_reference_loaded']
                or {int(r['cell']) for r in records} != set(references)):
            raise ValueError('invalid nine-pair prediction inventory')
        gates.add(manifest['reviewer_original_f2b_gate'])
        predictions[directory.name] = {int(r['cell']): r for r in records}
    if len(gates) != 1 or 'fixed_seed0' not in predictions:
        raise ValueError('missing baseline or inconsistent reviewer gate')
    expected = {f'{g}_seed{s}' for g in ('fixed', 'continuous', 'teacher_grad') for s in range(3)}
    if set(predictions) != expected:
        raise ValueError('expected fixed, continuous and guided heads at three seeds')
    strata = {group: sorted(cell for cell, row in references.items() if row['group'] == group)
              for group in ('random', 'enriched')}
    if any(not cells for cells in strata.values()):
        raise ValueError('both nine-pair strata are required')
    results = []
    for group in ('fixed', 'continuous', 'teacher_grad'):
        for budget in (16, 32, 64):
            for mode in ('model_only', 'reviewed'):
                comparisons, counts = {}, {}
                for stratum, cells in strata.items():
                    gaps = np.asarray([references[c]['gap'] for c in cells], dtype=float)
                    uncertainty = np.asarray([references[c]['uncertainty'] for c in cells], dtype=float)
                    baseline = np.asarray([[predictions['fixed_seed0'][c]['full_eigen']['gaps'] for c in cells]]*3)
                    pred = []
                    for seed in range(3):
                        rows = []
                        for cell in cells:
                            entry = predictions[f'{group}_seed{seed}'][cell]['methods'][str(budget)]
                            rows.append(entry['selection']['predicted_gaps'] if mode == 'model_only'
                                        else [r['gap'] for r in entry['pairs']])
                        pred.append(rows)
                    pred = np.asarray(pred, dtype=float)
                    comparisons[stratum] = paired_gap_comparison(pred, baseline, gaps, uncertainty)
                    counts[stratum] = absolute_counts(pred, gaps, uncertainty)
                gate = screening_noninferiority(comparisons['enriched'], comparisons['random'])
                results.append({'model_group': group, 'budget': budget, 'mode': mode,
                                'noninferiority': gate, 'absolute': counts, 'paired': comparisons})
    output.mkdir(parents=True)
    reviewer_gate = gates.pop()
    result = {'status': 'remote_mpb_scoring_formal_wsl_pending', 'reviewer_f2b_gate': reviewer_gate,
              'reviewer_gate_passed': reviewer_gate == 'passed', 'speed_status': 'requires interleaved benchmark',
              'system_acceptance': 'pending power, speed and formal WSL checks',
              'stratum_mothers': {key: len(value) for key, value in strata.items()}, 'results': results}
    (output/'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return {'status': result['status'], 'stratum_mothers': result['stratum_mothers'], 'comparisons': len(results)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--predictions', nargs='+', type=Path, required=True)
    parser.add_argument('--reference-archives', nargs='+', type=Path, required=True)
    parser.add_argument('--reference-sha256', nargs='+', required=True)
    parser.add_argument('--freeze-manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.predictions, args.reference_archives, args.output,
                         freeze_manifest=args.freeze_manifest, reference_sha256=args.reference_sha256)))


if __name__ == '__main__':
    main()

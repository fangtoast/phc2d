"""Paired hit-rate comparisons with explicit unresolved-outcome bounds.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import math
import argparse
import json
from pathlib import Path


def paired_hit_gain(left: list[str], right: list[str], *, alpha: float = .05) -> dict:
    """Bound paired gain and a conservative binomial interval within one training seed.

    Rows must already be aligned by sampling seed and noise ID. Clopper-Pearson
    intervals on positive and negative discordance probabilities use Bonferroni
    correction. Unresolved statuses are assigned in the most adverse direction.
    """
    from scipy.stats import beta

    allowed = {'confirmed_hit', 'confirmed_miss', 'unresolved'}
    if not left or len(left) != len(right) or not 0 < alpha < 1 or any(x not in allowed for x in left + right):
        raise ValueError('expected nonempty aligned physical statuses')
    interval = {'confirmed_hit': (1, 1), 'confirmed_miss': (0, 0), 'unresolved': (0, 1)}
    lo, hi = [], []
    plus_sure = plus_possible = minus_sure = minus_possible = 0
    for a, b in zip(left, right):
        al, au = interval[a]
        bl, bu = interval[b]
        lo.append(al - bu)
        hi.append(au - bl)
        plus_sure += al == 1 and bu == 0
        plus_possible += au == 1 and bl == 0
        minus_sure += au == 0 and bl == 1
        minus_possible += al == 0 and bu == 1
    n = len(left)

    def binomial_lower(k: int) -> float:
        return 0. if k == 0 else float(beta.ppf(alpha / 4, k, n - k + 1))

    def binomial_upper(k: int) -> float:
        return 1. if k == n else float(beta.ppf(1 - alpha / 4, k + 1, n - k))

    lower = max(-1., binomial_lower(plus_sure) - binomial_upper(minus_possible))
    upper = min(1., binomial_upper(plus_possible) - binomial_lower(minus_sure))
    assert math.isfinite(lower) and math.isfinite(upper)
    return {'paired_count': n, 'unresolved_pairs': sum(a == 'unresolved' or b == 'unresolved' for a, b in zip(left, right)),
            'identified_gain_lower': sum(lo) / n, 'identified_gain_upper': sum(hi) / n,
            'interval_lower': lower, 'interval_upper': upper, 'confidence': 1 - alpha}


def paired_frequency_report(rows: list[dict], *, lower_band: int, frequencies: tuple[float, float],
                            include_pair_only: bool = True) -> list[dict]:
    """Compare matched, swapped and pair-only conditions for each training seed."""
    f0, f1 = frequencies
    if f0 == f1:
        raise ValueError('two distinct frequencies are required')
    indexed: dict[tuple, dict] = {}
    batch_sizes: dict[tuple, set] = {}
    for row in rows:
        source, target = row['source_condition'], row['target']
        if (int(source['lower_band']) != lower_band or int(target['lower_band']) != lower_band
                or float(target['frequency']) not in frequencies):
            continue
        model, conditional = row['model_name'], row['frequency_condition']
        if model not in ('periodic_conditional_ddpm_grid', 'conditional_patch_dit', 'periodic_seam_dit', 'conditional_vae_grid'):
            continue
        noise_key = (row['training_seed'], row['sampling_seed'], row['noise_id'])
        batch_sizes.setdefault(noise_key, set()).add(row.get('sampling_batch_size'))
        if conditional and float(source['frequency']) not in frequencies:
            continue
        key = (model, conditional, row['training_seed'], row['sampling_seed'], row['noise_id'],
               float(source['frequency']) if conditional else None, float(target['frequency']))
        if key in indexed:
            raise ValueError('duplicate paired occurrence')
        indexed[key] = row
    if any(len(sizes) != 1 for sizes in batch_sizes.values()):
        raise ValueError('paired noise IDs use different sampling batch sizes')
    models = sorted({(key[0], key[2]) for key in indexed if key[1]}, key=lambda x: (str(x[0]), str(x[1])))
    reports = []
    for model, seed in models:
        identities = sorted({(key[3], key[4]) for key in indexed if key[0] == model and key[1] and key[2] == seed})
        matrix, directions = [], []
        for source_frequency in frequencies:
            for target_frequency in frequencies:
                values = [indexed[(model, True, seed, sampling_seed, noise, source_frequency, target_frequency)]
                          for sampling_seed, noise in identities]
                matrix.append({'source_frequency': source_frequency, 'target_frequency': target_frequency,
                    'generated': len(values), 'confirmed_hit': sum(x['status'] == 'confirmed_hit' for x in values),
                    'unresolved': sum(x['status'] == 'unresolved' for x in values)})
        for target_frequency, other in ((f0, f1), (f1, f0)):
            matching = [indexed[(model, True, seed, s, n, target_frequency, target_frequency)] for s, n in identities]
            switched = [indexed[(model, True, seed, s, n, other, target_frequency)] for s, n in identities]
            direction = {'target_frequency': target_frequency,
                'matching_minus_other': paired_hit_gain([x['status'] for x in matching], [x['status'] for x in switched])}
            margins = [a['margin'] - b['margin'] for a, b in zip(matching, switched)
                       if a['status'] != 'unresolved' and b['status'] != 'unresolved'
                       and a['margin'] is not None and b['margin'] is not None]
            direction['paired_margin_difference_mean'] = sum(margins) / len(margins) if margins else None
            direction['paired_margin_count'] = len(margins)
            if model == 'periodic_conditional_ddpm_grid' and include_pair_only:
                keys = [(model, False, seed, s, n, None, target_frequency) for s, n in identities]
                if not all(key in indexed for key in keys):
                    raise ValueError('pair-only comparison has missing noise identities')
                if keys:
                    baseline = [indexed[key] for key in keys]
                    direction['matching_minus_pair_only'] = paired_hit_gain(
                        [x['status'] for x in matching], [x['status'] for x in baseline])
                    baseline_margins = [a['margin'] - b['margin'] for a, b in zip(matching, baseline)
                                        if a['status'] != 'unresolved' and b['status'] != 'unresolved'
                                        and a['margin'] is not None and b['margin'] is not None]
                    direction['pair_only_margin_difference_mean'] = (sum(baseline_margins) / len(baseline_margins)
                                                                      if baseline_margins else None)
                    direction['pair_only_margin_count'] = len(baseline_margins)
            directions.append(direction)
        double_hits = {}
        for source_frequency in frequencies:
            pairs = [(indexed[(model, True, seed, s, n, source_frequency, f0)],
                      indexed[(model, True, seed, s, n, source_frequency, f1)]) for s, n in identities]
            double_hits[str(source_frequency)] = sum(a['status'] == b['status'] == 'confirmed_hit' for a, b in pairs)
        reports.append({'model_name': model, 'training_seed': seed, 'lower_band': lower_band,
                        'matrix': matrix, 'directions': directions, 'double_hits': double_hits})
    return reports


def paired_models_report(rows: list[dict], *, model_a: str, model_b: str) -> list[dict]:
    """Compare two models on matched target, training seed, sampling seed and noise ID."""
    if not model_a or not model_b or model_a == model_b:
        raise ValueError('two distinct model identities are required')
    indexed: dict[tuple, dict] = {}
    identities: dict[tuple, set] = {}
    for row in rows:
        model = row['model_name']
        if (model not in (model_a, model_b) or not row['frequency_condition']
                or row['source_condition'] != row['target']):
            continue
        target = row['target']
        group = (row['training_seed'], int(target['lower_band']), float(target['frequency']))
        noise = (row['sampling_seed'], row['noise_id'])
        key = (model, group, noise)
        if key in indexed:
            raise ValueError('duplicate model comparison occurrence')
        indexed[key] = row
        identities.setdefault((model, group), set()).add(noise)
    groups_a = {group for model, group in identities if model == model_a}
    groups_b = {group for model, group in identities if model == model_b}
    if not groups_a or groups_a != groups_b:
        raise ValueError('models have different target or training-seed groups')
    reports = []
    for group in sorted(groups_a):
        noise_ids = identities[(model_a, group)]
        if noise_ids != identities[(model_b, group)]:
            raise ValueError('model comparison noise identities differ')
        pairs = [(indexed[(model_a, group, noise)], indexed[(model_b, group, noise)])
                 for noise in sorted(noise_ids)]
        if any(a.get('sampling_batch_size') != b.get('sampling_batch_size') for a, b in pairs):
            raise ValueError('model comparison sampling batch sizes differ')
        gain = paired_hit_gain([a['status'] for a, _ in pairs], [b['status'] for _, b in pairs])
        margins = [a['margin'] - b['margin'] for a, b in pairs
                   if a['status'] != 'unresolved' and b['status'] != 'unresolved'
                   and a['margin'] is not None and b['margin'] is not None]
        reports.append({'training_seed': group[0], 'lower_band': group[1], 'frequency': group[2],
                        'model_a': model_a, 'model_b': model_b, 'hit_gain': gain,
                        'margin_difference_mean': sum(margins) / len(margins) if margins else None,
                        'margin_difference_count': len(margins)})
    return reports


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--summary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--lower-band', type=int, required=True)
    parser.add_argument('--frequencies', type=float, nargs=2, required=True)
    parser.add_argument('--without-pair-only', action='store_true',
                        help='Report frequency switching when the frozen roster has no pair-only arm')
    args = parser.parse_args()
    summary = json.loads(args.summary.read_text(encoding='utf8'))
    reports = paired_frequency_report(summary['occurrences'], lower_band=args.lower_band,
                                      frequencies=tuple(args.frequencies), include_pair_only=not args.without_pair_only)
    args.output.write_text(json.dumps({'reports': reports}, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()

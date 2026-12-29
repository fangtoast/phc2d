"""Geometry-paired uncertainty for nine-band physical validation."""
from __future__ import annotations

import numpy as np


def classify_reference(gap, uncertainty, *, narrow_max=0.005):
    """Partition true narrow gaps, closed cases, other opens and unknowns."""
    gap = np.asarray(gap, dtype=float)
    uncertainty = np.asarray(uncertainty, dtype=float)
    if gap.shape != uncertainty.shape or gap.ndim != 2 or (uncertainty[np.isfinite(uncertainty)] < 0).any() or narrow_max <= 0:
        raise ValueError('invalid reference gaps or uncertainty')
    valid = np.isfinite(gap) & np.isfinite(uncertainty)
    opened = valid & (gap > 2 * uncertainty)
    narrow = opened & (gap <= narrow_max)
    closed = valid & (gap < -2 * uncertainty)
    return {'narrow': narrow, 'closed': closed, 'wide': opened & ~narrow,
            'unknown': ~(opened | closed)}


def _rate(predicted_open, truth_mask):
    count = int(truth_mask.sum())
    if not count:
        return None
    return float((predicted_open & truth_mask[None, :, :]).sum(axis=(1, 2)).mean() / count)


def paired_gap_comparison(candidate, baseline, reference_gap, uncertainty, *, resamples=10000,
                          seed=0, min_narrow_mothers=64, min_closed_mothers=256):
    """Bootstrap paired seed-mean rate differences by structure, not band pair."""
    a, b = (np.asarray(value, dtype=float) for value in (candidate, baseline))
    truth = classify_reference(reference_gap, uncertainty)
    if (a.ndim != 3 or min(a.shape) == 0 or a.shape != b.shape or a.shape[1:] != truth['narrow'].shape
            or not np.isfinite(a).all() or not np.isfinite(b).all() or resamples < 1):
        raise ValueError('predictions must be finite (seeds, structures, pairs)')
    ao, bo = a > 0, b > 0
    n_narrow = int(truth['narrow'].any(axis=1).sum())
    n_closed = int(truth['closed'].any(axis=1).sum())
    observed = {}
    for key in ('narrow', 'closed'):
        x, y = _rate(ao, truth[key]), _rate(bo, truth[key])
        observed[key] = {'candidate_rate': x, 'baseline_rate': y,
                         'difference': None if x is None or y is None else x-y,
                         'pair_count': int(truth[key].sum()), 'mother_count': int(truth[key].any(axis=1).sum())}
    rng = np.random.default_rng(seed)
    differences = {'narrow': [], 'closed': []}
    counts = {key: truth[key].sum(axis=1) for key in differences}
    numerator = {key: ((ao.astype(np.int8)-bo.astype(np.int8))*truth[key][None, :, :]).sum(axis=2).mean(axis=0)
                 for key in differences}
    for start in range(0, resamples, 1024):
        indices = rng.integers(0, a.shape[1], size=(min(1024, resamples-start), a.shape[1]))
        for key in differences:
            denominator = counts[key][indices].sum(axis=1)
            valid = denominator > 0
            differences[key].extend((numerator[key][indices].sum(axis=1)[valid] / denominator[valid]).tolist())
    for key, values in differences.items():
        observed[key]['valid_bootstrap_samples'] = len(values)
        observed[key]['one_sided_95_lower'] = float(np.quantile(values, .05)) if values else None
        observed[key]['one_sided_95_upper'] = float(np.quantile(values, .95)) if values else None
    assessable = (n_narrow >= min_narrow_mothers and n_closed >= min_closed_mothers and
                  len(differences['narrow']) == resamples and len(differences['closed']) == resamples)
    passed = (observed['narrow']['one_sided_95_lower'] >= -0.05 and
              observed['closed']['one_sided_95_upper'] <= 0.01) if assessable else None
    return {'reference_counts': {key: int(mask.sum()) for key, mask in truth.items()},
            'narrow': observed['narrow'], 'closed': observed['closed'],
            'assessable': assessable, 'noninferiority_passed': passed,
            'resamples': resamples, 'seed': seed}


def screening_noninferiority(enriched_result, random_result, *, min_narrow_mothers=64, min_closed_mothers=256):
    """Use narrow-gap recall from enrichment and false-open rate from random sampling."""
    narrow = enriched_result['narrow']
    closed = random_result['closed']
    ready = (narrow['mother_count'] >= min_narrow_mothers and closed['mother_count'] >= min_closed_mothers
             and narrow['valid_bootstrap_samples'] == enriched_result['resamples']
             and closed['valid_bootstrap_samples'] == random_result['resamples'])
    passed = (narrow['one_sided_95_lower'] >= -0.05 and closed['one_sided_95_upper'] <= 0.01) if ready else None
    return {'assessable': ready, 'noninferiority_passed': passed,
            'recall_difference_lower': narrow['one_sided_95_lower'],
            'false_open_difference_upper': closed['one_sided_95_upper'],
            'narrow_mothers': narrow['mother_count'], 'closed_mothers': closed['mother_count']}


def paired_speed_comparison(candidate_seconds, baseline_seconds, *, resamples=10000, seed=0):
    """Bootstrap the ratio of median per-structure seed-mean total times."""
    a, b = (np.asarray(value, dtype=float) for value in (candidate_seconds, baseline_seconds))
    if a.ndim != 2 or min(a.shape) == 0 or a.shape != b.shape or not np.isfinite(a).all() or not np.isfinite(b).all() or (a <= 0).any() or (b <= 0).any() or resamples < 1:
        raise ValueError('times must be positive (seeds, structures) arrays')
    a, b = a.mean(axis=0), b.mean(axis=0)
    rng = np.random.default_rng(seed)
    ratios = []
    for _ in range(resamples):
        i = rng.integers(0, len(a), size=len(a))
        ratios.append(float(np.median(b[i]) / np.median(a[i])))
    ratio = float(np.median(b) / np.median(a))
    return {'median_speedup': ratio, 'one_sided_95_lower': float(np.quantile(ratios, .05)),
            'twofold_target_met': bool(ratio >= 2 and np.quantile(ratios, .05) > 1)}

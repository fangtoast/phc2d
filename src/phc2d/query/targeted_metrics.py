"""Independent targeted search omissions and paired-seed comparisons."""
from __future__ import annotations

import numpy as np


def candidate_gap_omission(reference_gap, sampled_mpb_bands, lower_band):
    """Separate point-selection error from errors of the physical reviewer."""
    w = np.asarray(sampled_mpb_bands, dtype=float)
    if (not np.isfinite(reference_gap) or w.ndim != 2 or len(w) == 0
            or not 1 <= lower_band < w.shape[1] or not np.isfinite(w).all()):
        raise ValueError('invalid candidate MPB spectrum')
    sampled_gap = float(w[:, lower_band].min()-w[:, lower_band-1].max())
    signed = sampled_gap-float(reference_gap)
    return {'sampled_gap': sampled_gap, 'signed_gap_overestimate': signed,
            'omission_overestimate': max(0., signed),
            'sampled_better_than_reference': signed < 0}


def paired_omission_improvement(baseline, candidate, *, resamples=10000, seed=0):
    """Bootstrap structures, averaging matched seeds within each structure."""
    a, b = (np.asarray(value, dtype=float) for value in (baseline, candidate))
    if (a.ndim != 2 or min(a.shape) == 0 or a.shape != b.shape or not np.isfinite(a).all()
            or not np.isfinite(b).all() or (a < 0).any() or (b < 0).any() or resamples < 1):
        raise ValueError('omissions must be nonnegative seed by mother arrays')
    a, b = a.mean(axis=0), b.mean(axis=0)
    base, new = float(a.mean()), float(b.mean())
    rng = np.random.default_rng(seed)
    delta = np.empty(resamples)
    for i in range(resamples):
        idx = rng.integers(0, len(a), size=len(a))
        delta[i] = np.mean(a[idx]-b[idx])
    ci = np.quantile(delta, [.025, .975])
    relative = None if base == 0 else (base-new)/base
    return {'baseline_mean': base, 'candidate_mean': new, 'absolute_improvement': base-new,
            'relative_improvement': relative, 'paired_95_interval': ci.tolist(),
            'target_met': None if relative is None else bool(relative >= .1 and ci[0] > 0),
            'mothers': len(a), 'resamples': resamples, 'seed': seed}

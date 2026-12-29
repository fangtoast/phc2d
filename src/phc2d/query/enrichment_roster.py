"""Select a pre-sized nine-pair enrichment cohort in frozen order."""
from __future__ import annotations

import numpy as np


def select_enrichment(coarse_gaps, random_reserved, *, target_size, near_fraction=0.25,
                      max_candidates=8192):
    """Use MPB coarse gaps only; positive gaps take precedence over near closure.

    The enrichment size must be determined before this function reads the test
    spectra. Random geometries are excluded and never replenish a short quota.
    """
    gaps = np.asarray(coarse_gaps, dtype=float)
    random = np.asarray(random_reserved, dtype=bool)
    if (gaps.ndim != 2 or gaps.shape[1] != 9 or random.shape != (len(gaps),)
            or not np.isfinite(gaps).all() or target_size < 1 or max_candidates < 1
            or not 0 < near_fraction < 1):
        raise ValueError('invalid enrichment inputs')
    positive = ((gaps > 0) & (gaps <= .01)).any(axis=1)
    near = ((gaps >= -.005) & (gaps <= 0)).any(axis=1) & ~positive
    near_quota = int(np.ceil(target_size * near_fraction))
    positive_quota = target_size - near_quota
    chosen_positive, chosen_near, screened = [], [], 0
    for i in range(len(gaps)):
        if random[i]:
            continue
        if screened >= max_candidates:
            break
        screened += 1
        if positive[i] and len(chosen_positive) < positive_quota:
            chosen_positive.append(i)
        elif near[i] and len(chosen_near) < near_quota:
            chosen_near.append(i)
        if len(chosen_positive) == positive_quota and len(chosen_near) == near_quota:
            break
    return {'complete': len(chosen_positive) == positive_quota and len(chosen_near) == near_quota,
            'target_size': target_size, 'screened': screened, 'max_candidates': max_candidates,
            'positive_quota': positive_quota, 'near_quota': near_quota,
            'positive_indices': chosen_positive, 'near_indices': chosen_near}

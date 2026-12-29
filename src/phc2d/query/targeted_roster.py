"""Freeze target bands before selecting random and near-closure structures."""
from __future__ import annotations

import numpy as np


def assign_pairs(count, pairs=(4, 7, 8, 9), *, strata=4):
    """Assign blocks of target bands before spectra are read.

    Roster generators commonly interleave material strata. Using one block
    per target avoids assigning a different band to each material stratum.
    """
    if count < 1 or strata < 1 or not pairs or any(not isinstance(p, int) or p < 1 for p in pairs) or len(set(pairs)) != len(pairs):
        raise ValueError('invalid count or target bands')
    return np.resize(np.repeat(np.asarray(pairs, dtype=int), strata), count)


def select_targeted(ids, pairs, coarse_gaps, *, target_pairs=(4, 7, 8, 9), random_per_pair=16, near_per_pair=16, threshold=0.01):
    """Select the first random cases, then first eligible remaining cases per band.

    ``coarse_gaps`` contains the MPB gap for each structure's preassigned pair.
    Random membership depends only on input order and preassigned pair. A short
    pool is returned as incomplete instead of silently changing the threshold.
    """
    ids = np.asarray(ids)
    pairs = np.asarray(pairs)
    gaps = np.asarray(coarse_gaps, dtype=float)
    if (ids.ndim != 1 or len(ids) == 0 or pairs.shape != ids.shape or gaps.shape != ids.shape
            or len(set(ids.tolist())) != len(ids) or not np.isfinite(gaps).all()
            or not target_pairs or len(set(target_pairs)) != len(target_pairs)
            or not set(pairs.tolist()).issubset(set(target_pairs))
            or random_per_pair < 1 or near_per_pair < 1 or not np.isfinite(threshold) or threshold <= 0):
        raise ValueError('invalid targeted roster inputs')
    selected, counts = [], {}
    for pair in target_pairs:
        indices = np.flatnonzero(pairs == pair)
        random = indices[:random_per_pair]
        pool = indices[random_per_pair:]
        near = pool[np.abs(gaps[pool]) <= threshold][:near_per_pair]
        counts[str(pair)] = {'random': len(random), 'near': len(near)}
        selected.extend({'id': ids[i].item(), 'pair': int(pair), 'group': group,
                         'coarse_gap': float(gaps[i]), 'candidate_index': int(i)}
                        for group, subset in (('random', random), ('near', near)) for i in subset)
    complete = all(c['random'] == random_per_pair and c['near'] == near_per_pair for c in counts.values())
    return {'complete': complete, 'counts': counts, 'rows': selected}

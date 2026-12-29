"""Merge neural predictions with shared-wavevector F-Eigen review."""
from __future__ import annotations

import numpy as np

from phc2d.query.adaptive_search import review_candidates


def select_nine_pair_review(k_points, predicted_bands, *, budget=32):
    """Allocate one physical-wavevector budget across all nine band pairs."""
    bands = np.asarray(predicted_bands, dtype=float)
    if bands.ndim != 2 or bands.shape[1] != 10:
        raise ValueError('expected ten predicted bands')
    return review_candidates(k_points, bands, budget=budget)


def merge_nine_pair_review(selection, reviewed_bands):
    """Apply dual-side review or a physical overlap veto to all nine pairs.

    A positive sampled gap is an estimate, not a certificate of a true gap.
    Pairs without both nominated edges remain model predictions unless the
    shared physical points already demonstrate an overlap.
    """
    w = np.asarray(reviewed_bands, dtype=float)
    model_gap = np.asarray(selection['predicted_gaps'], dtype=float)
    indices = selection['point_indices']
    if (w.ndim != 2 or w.shape != (len(indices), 10) or len(w) == 0
            or model_gap.shape != (9,) or not np.isfinite(w).all() or not np.isfinite(model_gap).all()
            or len(set(indices)) != len(indices)):
        raise ValueError('invalid shared physical review')
    selected = set(indices)
    coverage = [set() for _ in range(9)]
    for item in selection['assignments']:
        pair = int(item['pair'])
        if not 1 <= pair <= 9 or item['side'] not in ('lower', 'upper') or item['index'] not in selected:
            raise ValueError('invalid review assignment')
        coverage[pair-1].add(item['side'])
    physical_gap = w[:, 1:].min(axis=0) - w[:, :-1].max(axis=0)
    result = []
    for pair in range(9):
        both = coverage[pair] == {'lower', 'upper'}
        if physical_gap[pair] <= 0:
            gap, source = physical_gap[pair], 'physical_overlap_veto'
        elif both:
            gap, source = physical_gap[pair], 'physical_dual_edge_estimate'
        else:
            gap, source = model_gap[pair], 'model_only'
        result.append({'pair': pair+1, 'gap': float(gap), 'predicted_open': bool(gap > 0),
                       'model_gap': float(model_gap[pair]), 'sampled_physical_gap': float(physical_gap[pair]),
                       'covered_sides': sorted(coverage[pair]), 'source': source})
    return result

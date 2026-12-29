"""Shared-grid band-edge summaries for independently solved MPB spectra."""
from __future__ import annotations

import numpy as np


def all_pair_edges(spectrum):
    """Return maximum lower and minimum upper frequency for every pair."""
    w = np.asarray(spectrum, dtype=float)
    if w.ndim != 2 or len(w) == 0 or w.shape[1] < 2 or not np.isfinite(w).all():
        raise ValueError('spectrum must be a nonempty finite points by bands matrix')
    return np.stack((w[:, :-1].max(axis=0), w[:, 1:].min(axis=0)), axis=-1)


def summarize_convergence(edge_traces, *, floor=5e-5):
    """Assess each pair using resolution and final-refinement changes.

    The input shape is (resolutions, refinement levels, adjacent pairs, 2).
    Categories are open, closed or uncertain relative to twice the empirical
    edge-change scale. The scale is an empirical convergence proxy.
    """
    e = np.asarray(edge_traces, dtype=float)
    if (e.ndim != 4 or min(e.shape[:3]) < 1 or e.shape[0] < 2 or e.shape[1] < 2
            or e.shape[3] != 2 or not np.isfinite(e).all() or not np.isfinite(floor) or floor <= 0):
        raise ValueError('invalid band-edge convergence traces')
    resolution_change = np.abs(np.diff(e[:, -1], axis=0)).max(axis=(0, 2))
    refinement_change = np.abs(e[:, -1] - e[:, -2]).max(axis=(0, 2))
    uncertainty = np.maximum(floor, np.maximum(resolution_change, refinement_change))
    gap = e[-1, -1, :, 1] - e[-1, -1, :, 0]
    category = np.where(gap > 2 * uncertainty, 'open', np.where(gap < -2 * uncertainty, 'closed', 'unknown'))
    return {'gap': gap, 'uncertainty': uncertainty, 'category': category,
            'resolution_change': resolution_change, 'refinement_change': refinement_change}

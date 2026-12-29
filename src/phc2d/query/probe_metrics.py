"""Frequency error metrics for independent MPB probe categories."""
from __future__ import annotations

import numpy as np


def frequency_probe_metrics(prediction, reference, categories, *, zero_floor=1e-8):
    """Report B2--B10 MRE and absolute error per probe category."""
    p, t = (np.asarray(v, dtype=float) for v in (prediction, reference))
    labels = np.asarray(categories)
    if (p.ndim != 2 or p.shape[1] != 10 or t.shape != p.shape or labels.shape != (len(p),)
            or not np.isfinite(p).all() or not np.isfinite(t).all() or zero_floor <= 0):
        raise ValueError('invalid frequency probe inputs')
    result = {}
    for name in ('grid', 'offgrid', 'boundary', 'extrema'):
        selected = labels == name
        if not selected.any():
            raise ValueError(f'missing {name} probes')
        pred, truth = p[selected, 1:], t[selected, 1:]
        valid = np.abs(truth) > zero_floor
        errors = np.abs(pred-truth)
        result[name] = {'points': int(selected.sum()), 'valid_relative_entries': int(valid.sum()),
                        'excluded_near_zero_entries': int((~valid).sum()),
                        'mae': float(errors.mean()),
                        'mre_pct': float(100*np.mean(errors[valid]/np.abs(truth[valid]))) if valid.any() else None}
    boundary = np.flatnonzero(labels == 'boundary')
    if len(boundary) != 4:
        raise ValueError('expected two equivalent boundary pairs')
    delta_pred = np.abs(p[boundary[[0, 2]]] - p[boundary[[1, 3]]])
    delta_truth = np.abs(t[boundary[[0, 2]]] - t[boundary[[1, 3]]])
    result['equivalent_boundary'] = {'prediction_max_abs': float(delta_pred.max()),
                                     'reference_max_abs': float(delta_truth.max())}
    return result

"""Periodic, budgeted candidate search for continuous band dispersion."""
from __future__ import annotations

import numpy as np


def wrap_k(points):
    """Map reduced wavevectors onto the centered unit-periodic torus."""
    values = np.asarray(points, dtype=float)
    if values.shape[-1:] != (2,) or not np.isfinite(values).all():
        raise ValueError('wavevectors must be finite with last dimension two')
    return (values + 0.5) % 1.0 - 0.5


def separated_extrema(points, values, *, maximize, count, min_distance):
    """Choose strong extrema with deterministic periodic-distance separation."""
    k = wrap_k(points)
    y = np.asarray(values, dtype=float)
    if k.ndim != 2 or y.shape != (len(k),) or not np.isfinite(y).all() or count < 1 or min_distance < 0:
        raise ValueError('invalid extrema inputs')
    order = np.lexsort((k[:, 1], k[:, 0], -y if maximize else y))
    selected = []
    for i in order:
        if all(np.linalg.norm(wrap_k(k[i] - k[j])) >= min_distance for j in selected):
            selected.append(int(i))
        if len(selected) == count:
            break
    return np.asarray(selected, dtype=np.int64)


def refine_extrema(value_and_gradient, starts, *, maximize, budget, initial_step=1/18,
                   min_step=1/2304, max_rounds=8):
    """Refine independent candidates with backtracking and gradient-free fallback.

    The callback takes one wavevector and returns its scalar frequency and a
    two-component gradient. Nonfinite gradients trigger four-direction local
    sampling. Every callback invocation counts against ``budget``.
    """
    initial = wrap_k(starts)
    if initial.ndim != 2 or len(initial) == 0 or budget < len(initial) or min_step <= 0 or initial_step <= 0 or max_rounds < 1:
        raise ValueError('invalid search controls')
    sign = 1 if maximize else -1
    evaluations = []

    def evaluate(point):
        point = wrap_k(point)
        value, gradient = value_and_gradient(point)
        gradient = np.asarray(gradient, dtype=float)
        if not np.isfinite(value) or gradient.shape != (2,):
            raise ValueError('callback returned invalid frequency or gradient shape')
        evaluations.append({'k': point.tolist(), 'value': float(value)})
        return float(value), gradient

    state = []
    for point in initial:
        value, gradient = evaluate(point)
        state.append({'k': point, 'value': value, 'gradient': gradient,
                      'step': float(initial_step), 'rounds': 0, 'fallbacks': 0})
    while len(evaluations) < budget:
        active = [s for s in state if s['rounds'] < max_rounds and s['step'] >= min_step]
        if not active:
            break
        for s in active:
            if len(evaluations) >= budget:
                break
            grad = s['gradient']; norm = np.linalg.norm(grad)
            if np.isfinite(norm) and norm > 1e-12:
                directions = [sign * grad / norm]
            else:
                directions = [np.array([dx, dy]) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
                s['fallbacks'] += 1
            best = None
            for direction in directions:
                if len(evaluations) >= budget:
                    break
                candidate = wrap_k(s['k'] + s['step'] * direction)
                value, grad_new = evaluate(candidate)
                if sign * (value - s['value']) > 0 and (best is None or sign * (value - best[0]) > 0):
                    best = (value, grad_new, candidate)
            if best is None:
                s['step'] *= 0.5
            else:
                s['value'], s['gradient'], s['k'] = best
            s['rounds'] += 1
    ranked = sorted(state, key=lambda s: (-sign * s['value'], *s['k']))
    candidates = [{'k': s['k'].tolist(), 'value': s['value'], 'rounds': s['rounds'],
                   'fallbacks': s['fallbacks']} for s in ranked]
    return {'candidates': candidates, 'evaluations': evaluations, 'query_count': len(evaluations)}


def refine_grid_extrema(value, starts, *, maximize, budget, initial_step=1/18, levels=4):
    """Refine fixed initial sites with successive 3-by-3 periodic stencils."""
    initial = wrap_k(starts)
    if initial.ndim != 2 or len(initial) == 0 or budget < len(initial) or initial_step <= 0 or levels < 1:
        raise ValueError('invalid grid refinement controls')
    sign = 1 if maximize else -1
    evaluations, state = [], []

    def evaluate(point):
        point = wrap_k(point)
        y = float(value(point))
        if not np.isfinite(y):
            raise ValueError('nonfinite grid-search frequency')
        evaluations.append({'k': point.tolist(), 'value': y})
        return y

    for point in initial:
        state.append({'k': point, 'value': evaluate(point), 'rounds': 0, 'fallbacks': 0})
    for level in range(levels):
        step = initial_step / 2**level
        for item in state:
            if len(evaluations) >= budget:
                break
            center = item['k'].copy()
            best = (item['value'], center)
            for dx in (-step, 0., step):
                for dy in (-step, 0., step):
                    if (dx == 0 and dy == 0) or len(evaluations) >= budget:
                        continue
                    candidate = wrap_k(center + [dx, dy])
                    y = evaluate(candidate)
                    if sign * (y - best[0]) > 0:
                        best = (y, candidate)
            item['value'], item['k'] = best
            item['rounds'] += 1
    ranked = sorted(state, key=lambda s: (-sign * s['value'], *s['k']))
    return {'candidates': [{'k': s['k'].tolist(), 'value': s['value'], 'rounds': s['rounds'],
                            'fallbacks': s['fallbacks']} for s in ranked],
            'evaluations': evaluations, 'query_count': len(evaluations)}


def review_candidates(points, frequencies, *, budget, exploration_fraction=0.25,
                      near_gap=0.01, candidates_per_edge=4, min_distance=1/18):
    """Allocate a shared physical-k budget across all adjacent band pairs.

    Input frequencies are model predictions only. Selected points are shared
    across bands, and the final reserved fraction covers unexplored regions.
    """
    k = wrap_k(points)
    values = np.asarray(frequencies, dtype=float)
    if (k.ndim != 2 or values.ndim != 2 or len(k) != len(values) or values.shape[1] < 2
            or not np.isfinite(values).all() or budget < 1 or not 0 <= exploration_fraction < 1
            or candidates_per_edge < 1 or near_gap < 0):
        raise ValueError('invalid candidate allocation inputs')
    gaps = values[:, 1:].min(axis=0) - values[:, :-1].max(axis=0)
    order = sorted(range(len(gaps)), key=lambda i: (not (gaps[i] > 0 or abs(gaps[i]) <= near_gap), abs(gaps[i]), i))
    pools = {}
    for pair in order:
        pools[pair, 'lower'] = separated_extrema(k, values[:, pair], maximize=True, count=candidates_per_edge, min_distance=min_distance)
        pools[pair, 'upper'] = separated_extrema(k, values[:, pair + 1], maximize=False, count=candidates_per_edge, min_distance=min_distance)
    chosen, seen, assignments = [], set(), []
    exploitation_limit = budget - int(np.ceil(budget * exploration_fraction))
    for rank in range(candidates_per_edge):
        for pair in order:
            for side in ('lower', 'upper'):
                indices = pools[pair, side]
                if rank >= len(indices):
                    continue
                i = int(indices[rank]); key = tuple(np.round(k[i], 12))
                if key not in seen and len(chosen) < exploitation_limit:
                    seen.add(key); chosen.append(i)
                if key in seen:
                    assignments.append({'pair': pair + 1, 'side': side, 'index': i})
    # Maximin coverage uses the model's own point set, not any reference data.
    while len(chosen) < min(budget, len(k)):
        remaining = [i for i in range(len(k)) if tuple(np.round(k[i], 12)) not in seen]
        if not remaining:
            break
        if chosen:
            # Compute the same periodic distances in a vectorized batch. The
            # order of ``remaining`` and argmax's first-tie rule stay intact.
            delta = wrap_k(k[np.asarray(remaining), None, :] - k[np.asarray(chosen)][None, :, :])
            distance = np.linalg.norm(delta, axis=2).min(axis=1)
            pick = remaining[int(np.argmax(distance))]
        else:
            pick = remaining[0]
        chosen.append(pick); seen.add(tuple(np.round(k[pick], 12)))
    return {'k_points': k[chosen].tolist(), 'point_indices': chosen, 'assignments': assignments,
            'predicted_gaps': gaps.tolist(), 'pair_priority': [i + 1 for i in order],
            'query_count': len(chosen), 'exploration_reserved': int(np.ceil(budget * exploration_fraction))}

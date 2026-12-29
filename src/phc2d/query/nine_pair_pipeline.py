"""Evaluate and time shared-review nine-pair screening."""
from __future__ import annotations

import time

import numpy as np

from phc2d.query.nine_pair_screening import merge_nine_pair_review, select_nine_pair_review
from phc2d.query.adaptive_search import separated_extrema, wrap_k
from phc2d.query.degeneracy import near_degenerate_mask


def evaluate_nine_pairs(predict, physical_predict, points, *, review_budget=32, synchronize=lambda: None):
    """Predict all bands, share physical points, and return all pair decisions."""
    synchronize(); start = time.perf_counter()
    values = np.asarray(predict(points), dtype=float)
    selection = select_nine_pair_review(points, values, budget=review_budget)
    synchronize(); selected = time.perf_counter()
    physical = np.asarray(physical_predict(selection['k_points']), dtype=float)
    decisions = merge_nine_pair_review(selection, physical)
    synchronize(); finished = time.perf_counter()
    return {'selection': selection, 'reviewed_bands': physical.tolist(), 'pairs': decisions,
            'timing_seconds': {'prediction_and_selection': selected-start, 'physical_review': finished-selected}}


def nine_pair_candidate_pool(predict, coarse_k, *, strategy='coarse', batch_value_and_gradient=None,
                             search_budget_per_edge=132):
    """Construct a common pool with batched updates across all nine pairs."""
    if (strategy not in ('coarse', 'grid', 'gradient') or
            (strategy == 'gradient' and batch_value_and_gradient is None) or
            (strategy != 'coarse' and search_budget_per_edge < 132)):
        raise ValueError('invalid pre-locked nine-pair search strategy')
    k = wrap_k(coarse_k)
    points = [*k.tolist()]
    searches = []
    degeneracy_fallbacks = 0
    if strategy != 'coarse':
        bands = np.asarray(predict(k), dtype=float)
        if bands.shape != (len(k), 10) or not np.isfinite(bands).all():
            raise ValueError('invalid model bands on coarse grid')
        states = []
        for pair in range(9):
            for band, sign in ((pair, 1), (pair+1, -1)):
                indices = separated_extrema(k, bands[:, band], maximize=sign == 1, count=4, min_distance=1/18)
                for index in indices:
                    states.append({'point': k[index].copy(), 'band': band, 'sign': sign,
                                   'value': float(bands[index, band]), 'step': 1/18})
        if not states:
            raise ValueError('empty nine-pair candidate starts')
        for level in range(4):
            candidates, owners = [], []
            if strategy == 'gradient':
                state_points = np.asarray([s['point'] for s in states])
                state_bands = np.asarray([s['band']+1 for s in states])
                values, gradients = batch_value_and_gradient(state_points, state_bands)
                values, gradients = np.asarray(values), np.asarray(gradients)
                if values.shape != (len(states),) or gradients.shape != (len(states), 2) or not np.isfinite(values).all():
                    raise ValueError('invalid batched gradient predictions')
                all_bands = np.asarray(predict(state_points), dtype=float)
                flagged = near_degenerate_mask(all_bands, state_bands)
                degeneracy_fallbacks += int(flagged.sum())
                gradients[flagged] = np.nan
            for index, state in enumerate(states):
                if strategy == 'grid':
                    step = (1/18)/2**level
                    directions = [(dx, dy) for dx in (-step, 0., step) for dy in (-step, 0., step) if dx or dy]
                else:
                    state['value'] = float(values[index])
                    grad = gradients[index]; norm = np.linalg.norm(grad)
                    if np.isfinite(norm) and norm > 1e-12:
                        directions = [state['sign']*state['step']*grad/norm]
                    else:
                        step = state['step']
                        directions = [(dx*step, dy*step) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
                for direction in directions:
                    candidates.append(state['point']+np.asarray(direction)); owners.append(index)
            candidate_k = wrap_k(candidates)
            candidate_bands = np.asarray(predict(candidate_k), dtype=float)
            if candidate_bands.shape != (len(candidate_k), 10) or not np.isfinite(candidate_bands).all():
                raise ValueError('invalid batched candidate predictions')
            best = [None]*len(states)
            for j, owner in enumerate(owners):
                state = states[owner]; value = float(candidate_bands[j, state['band']])
                if state['sign']*(value-state['value']) > 0 and (best[owner] is None or
                        state['sign']*(value-best[owner][0]) > 0):
                    best[owner] = (value, candidate_k[j])
            for index, state in enumerate(states):
                if best[index] is not None:
                    state['value'], state['point'] = best[index]
                elif strategy == 'gradient':
                    state['step'] *= .5
            points.extend(state['point'].tolist() for state in states)
        searches = [{'states': len(states), 'levels': 4, 'strategy': strategy,
                     'near_degenerate_fallbacks': degeneracy_fallbacks}]
    unique = {}
    for point in points:
        q = (np.asarray(point, dtype=float)+.5) % 1.-.5
        unique.setdefault(tuple(np.round(q, 12)), q)
    return {'points': np.stack(list(unique.values())), 'searches': searches, 'strategy': strategy}


def full_nine_pair_eigen(physical_predict, coarse_k, *, levels=4):
    """Refine nine adjacent gaps together while sharing every eigensolve."""
    from phc2d.physics.bz_gap_refinement import propose_gap_extrema_refinement_points

    points = np.asarray(coarse_k, dtype=float)
    values = np.asarray(physical_predict(points), dtype=float)
    if values.shape != (len(points), 10) or not np.isfinite(values).all():
        raise ValueError('invalid full eigen prediction')
    for level in range(1, levels+1):
        new = propose_gap_extrema_refinement_points(points, values, step=1/(9*2**level),
                                                   lower_band_min_one_based=1, lower_band_max_one_based=9)
        if len(new):
            bands = np.asarray(physical_predict(new), dtype=float)
            if bands.shape != (len(new), 10) or not np.isfinite(bands).all():
                raise ValueError('invalid refined full eigen prediction')
            points, values = np.vstack((points, new)), np.vstack((values, bands))
    gaps = values[:, 1:].min(axis=0)-values[:, :-1].max(axis=0)
    return {'gaps': gaps.tolist(), 'query_count': len(points)}


def benchmark_interleaved(methods, *, warmups=20, repeats=5, batch_size=1, synchronize=lambda: None):
    """Time complete caller-provided pipelines in rotating order after warmup.

    Each callable must include transfers and structure encoding when those
    costs are part of the benchmark protocol. Results are not accuracy scores.
    """
    if not methods or warmups < 0 or repeats < 1 or batch_size < 1 or not all(callable(v) for v in methods.values()):
        raise ValueError('invalid timing controls')
    names = list(methods)
    for i in range(warmups):
        for name in names[i % len(names):] + names[:i % len(names)]:
            methods[name]()
    synchronize()
    times = {name: [] for name in names}
    for i in range(repeats):
        for name in names[i % len(names):] + names[:i % len(names)]:
            synchronize(); started = time.perf_counter()
            methods[name]()
            synchronize(); times[name].append(time.perf_counter()-started)
    return {name: {'seconds': values, 'median_seconds': float(np.median(values)),
                   'p95_seconds': float(np.quantile(values, .95)),
                   'median_structures_per_second': float(batch_size / np.median(values))}
            for name, values in times.items()}


def benchmark_many(methods, cells, *, warmups=20, repeats=5, synchronize=lambda: None):
    """Warm once, then interleave all full pipelines on every frozen cell."""
    cells = list(cells)
    if not cells or not methods or warmups < 0 or repeats < 1 or not all(callable(v) for v in methods.values()):
        raise ValueError('invalid multi-cell timing controls')
    names = list(methods)
    for i in range(warmups):
        for name in names[i % len(names):] + names[:i % len(names)]:
            methods[name](cells[0])
    synchronize()
    rows = []
    for cell in cells:
        samples = {name: [] for name in names}
        for i in range(repeats):
            for name in names[i % len(names):] + names[:i % len(names)]:
                synchronize(); start = time.perf_counter()
                methods[name](cell)
                synchronize(); samples[name].append(time.perf_counter()-start)
        rows.append({'cell': cell, 'seconds': samples})
    return {'warmups': warmups, 'repeats': repeats, 'rows': rows}

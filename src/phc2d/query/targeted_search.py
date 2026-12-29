"""Nominate physical review points for one preassigned adjacent-band pair."""
from __future__ import annotations

import numpy as np

from phc2d.query.adaptive_search import refine_extrema, refine_grid_extrema, review_candidates, separated_extrema, wrap_k
from phc2d.query.degeneracy import near_degenerate_mask


def nominate_targeted(predict, coarse_k, lower_band, *, review_budget=16, search_budget_per_edge=132,
                      value_and_gradient=None, candidates_per_edge=4):
    """Search only model outputs, then reserve a fixed unique physical-k budget.

    ``predict`` takes (N,2) k and returns (N,bands). When supplied,
    ``value_and_gradient(point, band_one_based)`` supplies physical-frequency
    derivatives. Without it, four levels of local 3-by-3 grid search are used.
    The function never consumes physical reference frequencies.
    """
    k = wrap_k(coarse_k)
    values = np.asarray(predict(k), dtype=float)
    if (k.ndim != 2 or values.ndim != 2 or len(values) != len(k) or not np.isfinite(values).all()
            or not 1 <= lower_band < values.shape[1] or review_budget < 1
            or candidates_per_edge < 1 or search_budget_per_edge < candidates_per_edge):
        raise ValueError('invalid targeted search inputs')
    model_points = len(k)
    searches = []
    for band, maximize in ((lower_band, True), (lower_band + 1, False)):
        indices = separated_extrema(k, values[:, band - 1], maximize=maximize,
                                    count=candidates_per_edge, min_distance=1/18)
        if len(indices) == 0:
            raise ValueError('no initial extrema')

        def evaluate(point):
            if value_and_gradient is not None:
                value, gradient = value_and_gradient(point, band)
                all_bands = np.asarray(predict(np.asarray(point).reshape(1, 2)), dtype=float)
                if near_degenerate_mask(all_bands, [band])[0]:
                    gradient = np.array([np.nan, np.nan])
                return value, gradient
            y = np.asarray(predict(np.asarray(point).reshape(1, 2)), dtype=float)
            if y.shape != (1, values.shape[1]):
                raise ValueError('prediction shape changed during search')
            return float(y[0, band - 1]), np.array([np.nan, np.nan])

        if value_and_gradient is None:
            search = refine_grid_extrema(lambda point: evaluate(point)[0], k[indices], maximize=maximize,
                                         budget=search_budget_per_edge, levels=4)
        else:
            search = refine_extrema(evaluate, k[indices], maximize=maximize,
                                    budget=search_budget_per_edge, max_rounds=4)
        searches.append(search)
        model_points += search['query_count']
    # The evaluation histories contain every point considered, not only the
    # final optimum, so multiple plausible edge sites remain available.
    combined = [*k.tolist(), *(entry['k'] for s in searches for entry in s['evaluations'])]
    unique = {}
    for point in wrap_k(combined):
        unique.setdefault(tuple(np.round(point, 12)), point)
    points = np.stack(list(unique.values()))
    pair_values = np.asarray(predict(points), dtype=float)
    if pair_values.shape != (len(points), values.shape[1]) or not np.isfinite(pair_values).all():
        raise ValueError('invalid predictions on candidate pool')
    model_points += len(points)
    review = review_candidates(points, pair_values[:, lower_band-1:lower_band+1],
                               budget=review_budget, candidates_per_edge=candidates_per_edge)
    lower_i = int(pair_values[:, lower_band-1].argmax())
    upper_i = int(pair_values[:, lower_band].argmin())
    return {'review_k': review['k_points'], 'review_query_count': review['query_count'],
            'predicted_gap': review['predicted_gaps'][0], 'candidate_pool_size': len(points),
            'predicted_lower': float(pair_values[lower_i, lower_band-1]),
            'predicted_upper': float(pair_values[upper_i, lower_band]),
            'predicted_lower_k': points[lower_i].tolist(), 'predicted_upper_k': points[upper_i].tolist(),
            'model_query_points': model_points, 'searches': searches,
            'derivatives_used': value_and_gradient is not None}


def review_targeted(hybrid_predict, nomination, lower_band):
    """Evaluate a frozen nomination using the shared physical reviewer."""
    k = wrap_k(nomination['review_k'])
    if (k.ndim != 2 or len(k) != nomination['review_query_count'] or len(k) == 0
            or len({tuple(np.round(p, 12)) for p in k}) != len(k)):
        raise ValueError('invalid or duplicated frozen review points')
    values = np.asarray(hybrid_predict(k), dtype=float)
    if (values.ndim != 2 or len(values) != len(k) or not 1 <= lower_band < values.shape[1]
            or not np.isfinite(values).all()):
        raise ValueError('invalid reviewer frequencies')
    lower_i = int(values[:, lower_band-1].argmax())
    upper_i = int(values[:, lower_band].argmin())
    lower, upper = float(values[lower_i, lower_band-1]), float(values[upper_i, lower_band])
    return {'lower': lower, 'upper': upper, 'gap': upper-lower,
            'lower_k': k[lower_i].tolist(), 'upper_k': k[upper_i].tolist(),
            'review_query_count': len(k), 'review_k': k.tolist(), 'review_frequencies': values.tolist()}

import numpy as np

from phc2d.query.adaptive_search import refine_grid_extrema
from phc2d.query.targeted_search import nominate_targeted, review_targeted
from phc2d.workflows.physics.query_coarse import coarse_grid


def test_target_search_uses_model_only_and_honors_unique_review_budget():
    def predict(k):
        k = np.asarray(k)
        a = np.cos(2*np.pi*k[:, 0]) + np.cos(2*np.pi*k[:, 1])
        return np.stack((a, 4+a), axis=1)

    def derivative(point, band):
        k = np.asarray(point)
        return predict(k[None])[0, band-1], -2*np.pi*np.sin(2*np.pi*k)

    for gradient in (None, derivative):
        result = nominate_targeted(predict, coarse_grid(), 1, review_budget=16,
                                   search_budget_per_edge=12, value_and_gradient=gradient)
        points = np.asarray(result['review_k'])
        assert points.shape == (16, 2)
        assert len({tuple(k) for k in points}) == 16
        assert result['derivatives_used'] == (gradient is not None)
        assert result['model_query_points'] >= 81 + 2*12
        reviewed = review_targeted(predict, result, 1)
        assert reviewed['review_query_count'] == 16
        assert len(reviewed['review_frequencies']) == 16


def test_full_grid_search_executes_four_levels_with_sufficient_budget():
    starts = np.array([[0., 0.], [.25, 0.], [0., .25], [.25, .25]])
    result = refine_grid_extrema(lambda k: float(np.cos(2*np.pi*k).sum()), starts,
                                 maximize=True, budget=132, levels=4)
    assert result['query_count'] == 132
    assert [r['rounds'] for r in result['candidates']] == [4] * 4


def test_near_degenerate_gradient_uses_grid_fallback():
    def predict(k):
        k = np.asarray(k)
        value = np.cos(2*np.pi*k).sum(axis=1)
        return np.stack((value, value+1e-6), axis=1)

    def gradient(point, band):
        return predict(np.asarray(point)[None])[0, band-1], np.array([1., 1.])

    result = nominate_targeted(predict, coarse_grid(), 1, review_budget=8,
                               search_budget_per_edge=12, value_and_gradient=gradient)
    assert sum(candidate['fallbacks'] for search in result['searches'] for candidate in search['candidates']) > 0

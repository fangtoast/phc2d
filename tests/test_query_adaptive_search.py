import numpy as np
import pytest

from phc2d.query.adaptive_search import refine_extrema, review_candidates, separated_extrema, wrap_k


def test_extrema_separation_uses_periodic_distance():
    k = np.array([[0.49, 0], [-0.49, 0], [0.0, 0]])
    selected = separated_extrema(k, [3, 2.9, 1], maximize=True, count=2, min_distance=0.05)
    assert selected.tolist() == [0, 2]
    np.testing.assert_allclose(wrap_k([0.51, -0.6]), [-0.49, 0.4])


def test_gradient_search_wraps_and_respects_budget():
    def callback(k):
        delta = 2 * np.pi * (k - np.array([-0.49, 0.2]))
        return np.cos(delta).sum(), -2 * np.pi * np.sin(delta)
    result = refine_extrema(callback, [[0.46, 0.18], [0.2, 0.2]], maximize=True, budget=18)
    assert result['query_count'] <= 18
    assert result['candidates'][0]['value'] > callback(np.array([0.46, 0.18]))[0]
    assert all(-0.5 <= x < 0.5 for row in result['evaluations'] for x in row['k'])


def test_fallback_for_invalid_gradient_and_budget_validation():
    result = refine_extrema(lambda k: (-np.linalg.norm(k), [float('nan'), 0]), [[0.2, 0]],
                            maximize=True, budget=5)
    assert result['query_count'] == 5 and result['candidates'][0]['fallbacks'] == 1
    with pytest.raises(ValueError):
        refine_extrema(lambda k: (0, [0, 0]), [[0, 0], [0.1, 0]], maximize=True, budget=1)


def test_shared_review_budget_deduplicates_and_covers_all_bands():
    axis = np.arange(-2, 3) / 5
    points = np.array([(x, y) for x in axis for y in axis])
    spectra = np.stack([i + 0.1 * np.cos(2*np.pi*points[:, 0] + i) for i in range(10)], axis=-1)
    out = review_candidates(points, spectra, budget=16, candidates_per_edge=2)
    assert out['query_count'] == 16 and len(set(out['point_indices'])) == 16
    assert sorted(out['pair_priority']) == list(range(1, 10))
    assert out['exploration_reserved'] == 4
    assert all(row['index'] in out['point_indices'] for row in out['assignments'])


def test_vectorized_exploration_matches_scalar_periodic_maximin():
    rng = np.random.default_rng(34)
    points = np.vstack((rng.uniform(-.5, .5, size=(200, 2)), [[.5, 0], [-.5, 0]]))
    spectra = rng.normal(size=(len(points), 10)) + np.arange(10)
    k = wrap_k(points)
    for budget in (16, 32, 64):
        result = review_candidates(points, spectra, budget=budget)
        exploitation = budget - int(np.ceil(budget * .25))
        chosen = result['point_indices'][:exploitation]
        seen = {tuple(np.round(k[i], 12)) for i in chosen}
        while len(chosen) < budget:
            remaining = [i for i in range(len(k)) if tuple(np.round(k[i], 12)) not in seen]
            distances = [min(np.linalg.norm(wrap_k(k[i]-k[j])) for j in chosen) for i in remaining]
            pick = remaining[int(np.argmax(distances))]
            chosen.append(pick)
            seen.add(tuple(np.round(k[pick], 12)))
        assert chosen == result['point_indices']

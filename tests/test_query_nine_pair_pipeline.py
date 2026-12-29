import numpy as np

from phc2d.query.nine_pair_pipeline import benchmark_interleaved, benchmark_many, evaluate_nine_pairs, full_nine_pair_eigen, nine_pair_candidate_pool
from phc2d.workflows.physics.query_coarse import coarse_grid


def test_nine_pair_pipeline_retains_all_decisions_and_timing_counts():
    def predict(points):
        return np.tile(np.arange(10, dtype=float), (len(points), 1))

    result = evaluate_nine_pairs(predict, predict, coarse_grid(), review_budget=16)
    assert len(result['pairs']) == 9 and result['selection']['query_count'] == 16
    calls = []
    timed = benchmark_interleaved({'a': lambda: calls.append('a'), 'b': lambda: calls.append('b')},
                                  warmups=2, repeats=3)
    assert calls[:4] == ['a', 'b', 'b', 'a']
    assert all(len(item['seconds']) == 3 for item in timed.values())
    calls.clear()
    many = benchmark_many({'a': lambda cell: calls.append(('a', cell)),
                           'b': lambda cell: calls.append(('b', cell))}, [1, 2], warmups=2, repeats=3)
    assert len(many['rows']) == 2 and len(many['rows'][1]['seconds']['a']) == 3
    assert len(calls) == 2*2 + 2*2*3
    pool = nine_pair_candidate_pool(predict, coarse_grid(), strategy='coarse')
    assert pool['points'].shape == (81, 2)
    assert len(full_nine_pair_eigen(predict, coarse_grid(), levels=1)['gaps']) == 9


def test_nine_pair_search_batches_four_levels_for_grid_and_gradient():
    calls = []
    def predict(points):
        points = np.asarray(points); calls.append(len(points))
        value = np.cos(2*np.pi*points).sum(axis=1)
        return value[:, None]+np.arange(10)[None, :]

    def gradients(points, bands):
        points, bands = np.asarray(points), np.asarray(bands)
        value = np.cos(2*np.pi*points).sum(axis=1)+bands-1
        return value, -2*np.pi*np.sin(2*np.pi*points)

    for strategy in ('grid', 'gradient'):
        calls.clear()
        pool = nine_pair_candidate_pool(predict, coarse_grid(), strategy=strategy,
                                        batch_value_and_gradient=gradients)
        assert len(pool['points']) >= 81 and len(calls) == (5 if strategy == 'grid' else 9)
        assert pool['searches'][0]['levels'] == 4
        if strategy == 'gradient':
            assert pool['searches'][0]['near_degenerate_fallbacks'] > 0

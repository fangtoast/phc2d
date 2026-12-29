import numpy as np

from phc2d.query.targeted_pipeline import CountingPredictor, evaluate_case
from phc2d.workflows.physics.query_coarse import coarse_grid


def test_review_results_preserve_model_only_prediction():
    def model(points):
        k = np.asarray(points)
        z = np.cos(2*np.pi*k[:, 0]) + np.cos(2*np.pi*k[:, 1])
        return np.stack((z, z+4), axis=1)

    def reviewer(points):
        return model(points) + np.array([0., .25])

    result = evaluate_case(model, reviewer, coarse_grid(), 1, review_budget=8)
    assert result['nomination']['review_query_count'] == 8
    assert result['physical_review']['review_query_count'] == 8
    assert result['physical_review']['upper'] >= result['nomination']['predicted_upper']
    assert all(value >= 0 for value in result['timing_seconds'].values())


def test_predictor_counts_frequency_and_derivative_work_separately():
    counter = CountingPredictor(lambda points: points, lambda point, band: (0, point), gradient_frequency_points=5)
    counter.frequencies([[0, 0], [1, 1]])
    counter.gradient([0, 0], 1)
    assert counter.snapshot() == {'frequency_points': 2, 'gradient_calls': 1, 'gradient_batches': 1,
                                  'gradient_internal_frequency_points': 5}

import numpy as np

from phc2d.query.probe_metrics import frequency_probe_metrics
from phc2d.workflows.physics.query_probe_reference import probe_points


def test_probe_metrics_separate_categories_and_zero_denominators():
    points, category = probe_points(1, [0, 0], [.1, .2])
    truth = np.ones((len(points), 10))
    truth[0, 1] = 0
    prediction = truth + .1
    result = frequency_probe_metrics(prediction, truth, category)
    assert result['grid']['excluded_near_zero_entries'] == 1
    assert result['offgrid']['points'] == 8
    assert result['equivalent_boundary']['prediction_max_abs'] == 0

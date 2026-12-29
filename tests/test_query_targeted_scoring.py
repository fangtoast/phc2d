import numpy as np

from phc2d.query.targeted_scoring import score_full_eigen, score_method


def test_same_k_scoring_separates_position_model_and_reviewer_error():
    nomination = {'review_query_count': 2, 'predicted_gap': .3, 'predicted_lower': 1.1,
                  'predicted_upper': 1.4, 'predicted_lower_k': [0, 0], 'predicted_upper_k': [.2, 0]}
    physical = {'gap': .25, 'review_frequencies': [[1., 1.3], [1.05, 1.4]]}
    record = {'cell': 1, 'band': 1, 'group': 'random',
              'methods': {'grid_16': {'nomination': nomination, 'physical_review': physical}}}
    reference = {'gap': .1, 'u': .001, 'category': 'A'}
    k = [[0, 0], [.2, 0]]
    w = np.array([[1., 1.2], [1.1, 1.3]])
    mapping = {'m__grid_16__review': [0, 1], 'm__grid_16__model_edges': [0, 1]}
    result = score_method('m', 'grid_16', record, reference, k, w, mapping, w)
    assert np.isclose(result['model_lower_same_k_error'], .1)
    assert np.isclose(result['model_upper_same_k_error'], .1)
    assert np.isclose(result['omission_overestimate'], 0.)
    assert result['reviewer_same_k_mae'] > 0
    record['full_eigen'] = {'lower': 1.1, 'upper': 1.2, 'gap': .1, 'query_count': 90}
    mapping['m__full_eigen_edges'] = [1, 0]
    full = score_full_eigen('m', record, reference, mapping, w)
    assert full['model'] == 'full_eigen' and full['review_points'] == 90

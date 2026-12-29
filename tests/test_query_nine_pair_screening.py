import numpy as np

from phc2d.query.nine_pair_screening import merge_nine_pair_review, select_nine_pair_review
from phc2d.workflows.physics.query_coarse import coarse_grid


def test_unreviewed_pairs_stay_in_results_and_overlap_veto_is_applied():
    k = coarse_grid()
    bands = np.tile(np.arange(10, dtype=float), (len(k), 1))
    selection = select_nine_pair_review(k, bands, budget=4)
    selection['assignments'] = [item for item in selection['assignments'] if item['pair'] == 1]
    physical = np.tile(np.arange(10, dtype=float), (4, 1))
    physical[0, 1] = -.5
    result = merge_nine_pair_review(selection, physical)
    assert len(result) == 9
    assert result[0]['source'] == 'physical_overlap_veto' and not result[0]['predicted_open']
    assert any(row['source'] == 'model_only' for row in result)

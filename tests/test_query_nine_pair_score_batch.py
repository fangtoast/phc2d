import numpy as np

from phc2d.query.nine_pair_score_batch import absolute_counts


def test_nine_pair_counts_keep_unknown_out_of_all_correct_denominator():
    gaps = np.full((2, 9), -.01)
    gaps[0, 0] = .004
    gaps[1, 0] = 0.
    uncertainty = np.full_like(gaps, .0001)
    pred = np.full((3, 2, 9), -.01)
    pred[:, 0, 0] = .003
    result = absolute_counts(pred, gaps, uncertainty)
    assert result['narrow_mothers'] == 1 and result['closed_mothers'] == 2
    assert result['by_seed'][0]['all_nine_determinate_mothers'] == 1
    assert result['by_seed'][0]['all_nine_correct_mothers'] == 1

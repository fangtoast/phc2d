import numpy as np

from phc2d.query.degeneracy import near_degenerate_mask


def test_near_degeneracy_and_missing_highest_guard_are_flagged():
    w = np.array([[1., 1.00001, 2.], [1., 2., 3.], [1., 2., 3.]])
    assert near_degenerate_mask(w, [1, 2, 3]).tolist() == [True, False, True]

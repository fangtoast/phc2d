import numpy as np

from phc2d.query.f_eigen_supervision import relative_slope_mask


def test_slope_mask_excludes_zero_degenerate_and_unguarded_top_band():
    frequency = np.array([[0, 1, 2, 2, 4, 5]], dtype=float)
    slopes = np.ones((1, 6, 2))
    mask = relative_slope_mask(frequency, slopes)
    assert mask.shape == slopes.shape
    assert not mask[0, 0].any() and mask[0, 1].all()
    assert not mask[0, 2].any() and not mask[0, 3].any() and not mask[0, 5].any()

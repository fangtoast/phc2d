import numpy as np
import pytest
from phc2d.workflows.inverse.active_learning.pwe_calibration import evaluate


def test_pwe_calibration_keeps_candidate_order_across_batches():
    pytest.importorskip('torch')
    masks = np.random.default_rng(4).integers(0, 2, (3, 16, 16), dtype=np.uint8)
    a, ia = evaluate(masks, lower_band=1, cutoff=1, k_grid_side=3, batch_size=1, device='cpu')
    b, ib = evaluate(masks, lower_band=1, cutoff=1, k_grid_side=3, batch_size=3, device='cpu')
    np.testing.assert_allclose(a, b, atol=1e-6)
    assert ia.shape == ib.shape == (3, 2)
    assert np.all((ia >= 0) & (ia < 9)) and np.all((ib >= 0) & (ib < 9))
    assert a.shape == (3, 2) and np.isfinite(a).all()

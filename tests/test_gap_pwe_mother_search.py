import numpy as np
import pytest
from phc2d.inverse.gap_pwe_mother_search import optimize


def test_pwe_search_returns_finite_binary_proposals():
    pytest.importorskip('torch')
    masks = np.random.default_rng(3).integers(0, 2, (2, 16, 16), dtype=np.uint8)
    out, metrics = optimize(masks, lower_band=1, target_frequency=.3, target_gap=.01,
        cutoff=1, k_grid_side=3, steps=2, learning_rate=.05, binary_penalty=.05, tv_penalty=.002, device='cpu')
    assert out.shape == masks.shape and np.isin(out, (0, 1)).all()
    assert np.isfinite(metrics['initial_edges']).all() and np.isfinite(metrics['binary_edges']).all()

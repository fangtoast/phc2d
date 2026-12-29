import numpy as np
import pytest

torch = pytest.importorskip('torch')
from phc2d.models.band.factorized_operator import build_global_local_band_operator_v1
from phc2d.models.registry import build_model
from phc2d.query.cached_oracles import ContinuousBandOracle, HybridBandOracle


def test_continuous_cache_and_gradient_match_direct_model():
    torch.manual_seed(1)
    model = build_global_local_band_operator_v1(input_shape=(8, 8), output_shape=(3, 3), width=4,
                                                depth=1, modes=(2, 2), norm_groups=2,
                                                head_kind='k_conditioned', dropout=0).eval()
    x = torch.rand((8, 8))
    points = np.array([[0.1, 0.2], [-0.2, 0.3]], dtype=np.float32)
    oracle = ContinuousBandOracle(model, x, [1, 2, 3], [0.5, 0.6, 0.7])
    with torch.no_grad():
        expected = (model(x[None], k_points=torch.as_tensor(points))[0] * torch.tensor([0.5, 0.6, 0.7]) + torch.tensor([1, 2, 3])).numpy()
    np.testing.assert_allclose(oracle.frequencies(points), expected, atol=1e-7)
    value, gradient = oracle.frequency_and_gradient(points[0], 2)
    h = 1e-3
    shifted = points[0].copy(); shifted[0] += h
    shifted2 = points[0].copy(); shifted2[0] -= h
    difference = (oracle.frequencies(shifted[None])[0, 1] - oracle.frequencies(shifted2[None])[0, 1]) / (2*h)
    assert np.isclose(value, expected[0, 1]) and np.isclose(gradient[0], difference, atol=2e-4)
    batched_values, batched_gradients = oracle.frequencies_and_gradients(points, [2, 3])
    for i, band in enumerate((2, 3)):
        single_value, single_gradient = oracle.frequency_and_gradient(points[i], band)
        np.testing.assert_allclose(batched_values[i], single_value, atol=1e-7)
        np.testing.assert_allclose(batched_gradients[i], single_gradient, atol=1e-6)


def test_hybrid_cache_matches_uncached_query():
    torch.manual_seed(3)
    model = build_model('hybrid_bloch_pwe_gl_v1', input_shape=(16, 16), output_shape=(9, 3),
                        max_g2=4, width=4, depth=1, modes=(2, 2), norm_groups=2).eval()
    x = torch.rand((16, 16))
    points = np.array([[0.1, 0.2], [-0.2, 0.3]], dtype=np.float64)
    oracle = HybridBandOracle(model, x)
    with torch.no_grad():
        expected = model.dispersion(x[None], k_points=torch.as_tensor(points))[0].numpy()
    np.testing.assert_allclose(oracle.frequencies(points), expected, atol=1e-8, rtol=0)

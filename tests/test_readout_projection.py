"""Readout projection contracts independent of the photonic training size."""

import numpy as np
import pytest

from phc2d.forward.evaluation.readout_projection import affine_space, reconstruct, training_pca


def test_affine_identifies_centered_rank_and_recovers_reachable_outputs():
    r = np.random.default_rng(42)
    w, b, a, c = r.normal(size=(6, 4)), r.normal(size=6), r.normal(size=4), r.normal(size=4)
    space = affine_space(w, b, a, c)
    assert space[1].shape == (6, 3)
    x = r.normal(size=(9, 4))
    norm = ((x - x.mean(axis=1, keepdims=True)) * a + c) @ w.T + b
    mu, sd = r.normal(size=(2, 3)), r.uniform(0.1, 1, (2, 3))
    y = norm.reshape(-1, 2, 3) * sd + mu
    np.testing.assert_allclose(reconstruct(y, mu, sd, *space), y, atol=1e-12)
    with pytest.raises(ValueError):
        affine_space(w, b, a, c[:-1])


def test_pca_fitted_without_validation_recovers_only_training_span():
    train = np.array([[1., 10], [2., 10], [3., 10]])
    center, basis = training_pca(train)
    y = np.array([[[4., 2.]]])
    recon = reconstruct(y, np.zeros((1, 2)), np.ones((1, 2)), center, basis[:, :1])
    np.testing.assert_allclose(recon, [[[4., 10.]]])
    with pytest.raises(ValueError):
        reconstruct(y, np.zeros((1, 2)), np.zeros((1, 2)), center, basis)

"""Synthetic contracts for a training-only standardized spectral basis."""

import numpy as np
import pytest

from phc2d.forward.training.spectral_basis import (
    fit_spectral_basis,
    install_frozen_basis,
    load_training_basis,
    spectral_basis_sha256,
)


def test_training_basis_uses_normalizer_and_canonical_sign():
    train = np.array([[[1., 3.]], [[2., 5.]], [[3., 7.]], [[4., 9.]]])
    mean, std = train.mean(axis=0), train.std(axis=0)
    center, basis = fit_spectral_basis(train, mean, std, 1)
    np.testing.assert_allclose(center, 0, atol=1e-7)
    np.testing.assert_allclose(basis.T @ basis, [[1]], atol=1e-6)
    assert basis[np.argmax(abs(basis[:, 0])), 0] > 0
    z = ((train - mean) / std).reshape(4, 2)
    np.testing.assert_allclose(center + (z - center) @ basis @ basis.T, z, atol=1e-6)
    assert spectral_basis_sha256(center, basis) == spectral_basis_sha256(center.copy(), basis.copy())
    assert spectral_basis_sha256(center, basis) != spectral_basis_sha256(center, -basis)


@pytest.mark.parametrize("rank", [0, -1, 4, True, 1.5])
def test_training_basis_rejects_invalid_rank(rank):
    with pytest.raises(ValueError):
        fit_spectral_basis(np.ones((4, 2)), np.zeros(2), np.ones(2), rank)


def test_training_basis_rejects_invalid_normalization():
    with pytest.raises(ValueError):
        fit_spectral_basis(np.ones((4, 2)), np.zeros(2), np.array([1., 0.]), 1)


def test_frozen_basis_rejects_wrong_provenance_and_hash(tmp_path):
    center = np.array([0., 1.], dtype=np.float32)
    basis = np.array([[1.], [0.]], dtype=np.float32)
    path = tmp_path / "basis.npz"
    fields = dict(center=center, basis=basis, dataset_sha256="dataset",
                  train_subset_hash="train", basis_sha256=spectral_basis_sha256(center, basis))
    np.savez(path, **fields)
    center2, basis2, digest = load_training_basis(
        path, dataset_sha256="dataset", train_subset_hash="train", rank=1, target_shape=(1, 2)
    )
    np.testing.assert_array_equal(center, center2)
    np.testing.assert_array_equal(basis, basis2)
    assert digest == fields["basis_sha256"]
    with pytest.raises(ValueError, match="split"):
        load_training_basis(path, dataset_sha256="dataset", train_subset_hash="val",
                            rank=1, target_shape=(1, 2))
    fields["basis_sha256"] = "wrong"
    np.savez(path, **fields)
    with pytest.raises(ValueError, match="hash"):
        load_training_basis(path, dataset_sha256="dataset", train_subset_hash="train",
                            rank=1, target_shape=(1, 2))


def test_install_requires_digest_from_configuration(tmp_path):
    center = np.array([0., 1.], dtype=np.float32)
    basis = np.array([[1.], [0.]], dtype=np.float32)
    path = tmp_path / "basis.npz"
    digest = spectral_basis_sha256(center, basis)
    np.savez(path, center=center, basis=basis, dataset_sha256="dataset",
             train_subset_hash="train", basis_sha256=digest)

    class Head:
        def install_basis(self, center, basis):
            self.center, self.basis = center, basis

    class Model:
        head = Head()

    contract = dict(dataset_sha256="dataset", train_subset_hash="train", target_shape=(1, 2))
    model = Model()
    assert install_frozen_basis(model, dict(path=path, sha256=digest), contract, 1) == digest
    np.testing.assert_array_equal(model.head.basis, basis)
    with pytest.raises(ValueError, match="frozen configuration"):
        install_frozen_basis(model, dict(path=path, sha256="f" * 64), contract, 1)

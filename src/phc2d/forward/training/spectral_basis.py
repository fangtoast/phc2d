"""Fit a reproducible spectral subspace from the selected training spectra."""

from __future__ import annotations

import hashlib

import numpy as np

from phc2d.forward.spectral_projection import training_pca


def fit_spectral_basis(train, mean, std, rank):
    """Return a standardized center and sign-canonicalized training-only PCA basis.

    The caller supplies only its authorized training rows and fitted normalizer.
    Degenerate eigenspaces may rotate across numerical backends, so the returned
    arrays must be frozen once and reused by every paired arm.
    """
    train = np.asarray(train)
    mean = np.asarray(mean)
    std = np.asarray(std)
    if train.ndim < 2 or train.shape[1:] != mean.shape or mean.shape != std.shape:
        raise ValueError("training spectra and normalizer shapes differ")
    if not np.isfinite(train).all() or not np.isfinite(mean).all():
        raise ValueError("training spectra and mean must be finite")
    if not np.isfinite(std).all() or not (std > 0).all():
        raise ValueError("normalizer scale must be finite and positive")
    count = int(np.prod(mean.shape))
    if type(rank) is not int or not 0 < rank <= min(len(train) - 1, count):
        raise ValueError("rank exceeds available training dimensions")
    z = ((train.astype(np.float64) - mean) / std).reshape(len(train), count)
    center, basis = training_pca(z)
    basis = basis[:, :rank].copy()
    anchors = np.argmax(np.abs(basis), axis=0)
    signs = np.sign(basis[anchors, np.arange(rank)])
    basis *= signs
    return center.astype(np.float32), basis.astype(np.float32)


def spectral_basis_sha256(center, basis):
    """Hash both shapes and canonical little-endian float32 contents."""
    h = hashlib.sha256()
    for value in (center, basis):
        a = np.asarray(value, dtype="<f4", order="C")
        h.update(np.asarray(a.shape, dtype="<i8").tobytes())
        h.update(a.tobytes())
    return h.hexdigest()


def load_training_basis(path, *, dataset_sha256, train_subset_hash, rank, target_shape):
    """Load a frozen basis only when its provenance matches the training contract."""
    with np.load(path, allow_pickle=False) as data:
        if str(data["dataset_sha256"].item()) != dataset_sha256:
            raise ValueError("spectral basis dataset differs from training")
        if str(data["train_subset_hash"].item()) != train_subset_hash:
            raise ValueError("spectral basis training split differs from training")
        center = np.asarray(data["center"], dtype=np.float32)
        basis = np.asarray(data["basis"], dtype=np.float32)
        declared = str(data["basis_sha256"].item())
    if center.shape != (int(np.prod(target_shape)),) or basis.shape != (center.size, rank):
        raise ValueError("spectral basis dimensions differ from target")
    if not np.isfinite(center).all() or not np.isfinite(basis).all():
        raise ValueError("spectral basis must be finite")
    if spectral_basis_sha256(center, basis) != declared:
        raise ValueError("spectral basis hash mismatch")
    return center, basis, declared


def install_frozen_basis(model, spec, contract, rank):
    """Install the externally frozen basis only after independent identity checks."""
    if not isinstance(spec, dict) or set(spec) != {"path", "sha256"}:
        raise ValueError("spectral basis requires a path and frozen sha256")
    expected = spec["sha256"]
    if not isinstance(expected, str) or len(expected) != 64:
        raise ValueError("invalid frozen spectral basis sha256")
    center, basis, digest = load_training_basis(
        spec["path"], dataset_sha256=contract["dataset_sha256"],
        train_subset_hash=contract["train_subset_hash"], rank=rank,
        target_shape=contract["target_shape"],
    )
    if digest != expected:
        raise ValueError("spectral basis does not match frozen configuration")
    model.head.install_basis(center, basis)
    return digest

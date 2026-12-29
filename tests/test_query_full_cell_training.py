"""Full-cell physical-k input and held-out split contracts."""
import hashlib

import h5py
import numpy as np
import pytest

from phc2d.query.full_cell_training import read_training_data


def _dataset(path, *, overlap=False):
    with h5py.File(path, 'w') as f:
        f['idx_train'] = [0, 1]
        f['idx_val'] = [2]
        f['idx_test'] = [1 if overlap else 3]
        f['grid'] = np.arange(4 * 4 * 4, dtype=np.float32).reshape(4, 4, 4)
        labels = np.ones((4, 3, 2), dtype=np.float32)
        labels[3] = np.nan  # Evaluation labels must not be inspected while training.
        f['Wh'] = labels
        f['k_points'] = [[0., 0.], [.2, 0.], [0., .2]]
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_full_cell_loader_preserves_grid_and_never_reads_test(tmp_path):
    path = tmp_path / 'cells.h5'
    digest = _dataset(path)
    x, y, vx, vy, k = read_training_data(path, 'grid', digest)
    assert x.shape == (2, 4, 4)
    assert (x[1] == np.arange(16, 32).reshape(4, 4)).all()
    assert y.shape == (2, 3, 2) and vx.shape == (1, 4, 4)
    assert vy.shape == (1, 3, 2) and k.shape == (3, 2)
    with pytest.raises(ValueError, match='sha256'):
        read_training_data(path, 'grid', 'incorrect')


def test_full_cell_loader_rejects_overlapping_structure_splits(tmp_path):
    path = tmp_path / 'cells.h5'
    digest = _dataset(path, overlap=True)
    with pytest.raises(ValueError, match='overlap'):
        read_training_data(path, 'grid', digest)


def test_two_dimensional_query_model_has_finite_gradients():
    torch = pytest.importorskip('torch')
    from phc2d.models.query.fourier import build_fno2d_query

    model = build_fno2d_query(input_shape=(8, 8), output_shape=(3,), k_dim=2,
                              width=4, depth=1, modes=(2, 2), query_hidden_dim=4)
    result = model(torch.rand(2, 8, 8), torch.tensor([[0., 0.], [.2, -.1]]))
    result.square().mean().backward()
    assert result.shape == (2, 3) and torch.isfinite(result).all()
    assert all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters())

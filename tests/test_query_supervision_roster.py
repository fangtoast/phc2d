import numpy as np
import pytest
import hashlib

from phc2d.query.supervision_roster import make_roster, select_query_points


def test_sampling_is_reproducible_and_off_grid():
    grid = np.array([[0, 0], [0.1, 0], [0, 0.1]], dtype=float)
    bands = np.array([[0, 1, 3], [0.1, 2, 2], [0.2, 3, 1]], dtype=float)
    points = select_query_points(bands, grid, np.random.default_rng(7))
    np.testing.assert_allclose(points, select_query_points(bands, grid, np.random.default_rng(7)))
    assert points.shape == (8, 2)
    assert np.all(points >= -0.5) and np.all(points < 0.5)
    assert all(np.min(np.max(np.abs(grid - p), axis=1)) > 1e-7 for p in points)


def test_sampling_rejects_inconsistent_shapes():
    with pytest.raises(ValueError):
        select_query_points(np.ones((3, 2)), np.ones((2, 2)), np.random.default_rng(1))


def test_roster_uses_training_indices_only(tmp_path):
    h5py = pytest.importorskip('h5py')
    data = tmp_path / 'data.h5'
    with h5py.File(data, 'w') as f:
        x = np.stack([np.full((4, 4), value) for value in (0.55, 0.65, 0.75, 0.85, 0.65)])
        f['material_area_fraction_grid_64'] = x
        f['idx_train'] = [0, 1, 2, 3]
        f['idx_val'] = [4]
        f['k_points'] = [[0, 0], [0.1, 0], [0, 0.1]]
        f['Wh'] = np.tile(np.array([[0, 1, 3], [0.1, 2, 2], [0.2, 3, 1]]), (5, 1, 1))
    result = make_roster(data, tmp_path / 'roster.json',
                         expected_sha256=hashlib.sha256(data.read_bytes()).hexdigest(), seed=1, per_stratum=1)
    import json
    roster = json.loads((tmp_path / 'roster.json').read_text())
    assert result['structures'] == 4
    assert {row['cell'] for row in roster['rows']} == {0, 1, 2, 3}

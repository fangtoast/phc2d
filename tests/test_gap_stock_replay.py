import json

import h5py
import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_stock_replay
from phc2d.workflows.data.gap_replay.selection import prepare_stock_replay as prepare


def test_stock_selection_excludes_validation_and_preserves_identity(tmp_path):
    assert gap_stock_replay.prepare is prepare
    inventory = tmp_path / 'inventory.h5'
    masks = np.zeros((3, 4, 4), dtype=np.uint8)
    masks[0, 0, 0] = 1
    masks[1, 0, :2] = 1
    masks[2, 0, :3] = 1
    with h5py.File(inventory, 'w') as h:
        g = h.create_group('sources/F50')
        g['lower'] = np.zeros((3, 2))
        g['upper'] = np.ones((3, 2))
        g['source_row'] = [0, 1, 2]
        g['sample_id'] = np.array(['a', 'b', 'c'], dtype=h5py.string_dtype())
        g['material_grid'] = masks
    pool = tmp_path / 'pool'
    pool.mkdir()
    np.savez(pool / 'pool.npz', source=np.array(['other']), source_row=np.array([99]),
             split=np.array(['validation']), binary_mask=np.array([np.rot90(masks[0])]))
    (pool / 'manifest.json').write_text(json.dumps({'pool_sha256': file_sha256(pool / 'pool.npz')}))
    out = tmp_path / 'out'
    result = prepare(inventory, pool, out, targets=[(1, .5)], per_target=2, seed=1)
    records = json.loads((out / result['groups'][0]['directory'] / 'manifest.json').read_text())['candidates']
    assert {x['source_row'] for x in records} == {1, 2}
    assert all(x['split'] == 'development' for x in records)
    with pytest.raises(ValueError, match='insufficient'):
        prepare(inventory, pool, tmp_path / 'excluded', targets=[(1, .5)], per_target=1, seed=1,
                excluded_manifests=[out / result['groups'][0]['directory'] / 'manifest.json'])
    verified = tmp_path / 'verified.h5'
    with h5py.File(verified, 'w') as h:
        h.create_group('sample')['binary_mask'] = np.rot90(masks[1])
    second = prepare(inventory, pool, tmp_path / 'more', targets=[(1, .5)], per_target=1,
                     seed=1, excluded_verified=verified)
    row = json.loads((tmp_path / 'more' / second['groups'][0]['directory'] / 'manifest.json').read_text())['candidates'][0]
    assert row['source_row'] == 2
    with pytest.raises(ValueError, match='insufficient'):
        prepare(inventory, pool, tmp_path / 'too_many', targets=[(1, .5)], per_target=3, seed=1)


def test_near_target_tolerance_includes_open_gap_but_not_closed(tmp_path):
    inventory = tmp_path / 'inventory.h5'
    masks = np.zeros((2, 8, 8), dtype=np.uint8)
    masks[0, 0, :2] = 1
    masks[1, 0, :3] = 1
    with h5py.File(inventory, 'w') as h:
        g = h.create_group('sources/F50')
        g['lower'] = np.array([[.51], [.5]])
        g['upper'] = np.array([[.52], [.5]])
        g['source_row'] = [0, 1]
        g['sample_id'] = np.array(['near', 'closed'], dtype=h5py.string_dtype())
        g['material_grid'] = masks
    pool = tmp_path / 'pool'
    pool.mkdir()
    np.savez(pool / 'pool.npz', source=['other'], source_row=[99], split=['pool'], binary_mask=masks[[1]])
    (pool / 'manifest.json').write_text(json.dumps({'pool_sha256': file_sha256(pool / 'pool.npz')}))
    result = prepare(inventory, pool, tmp_path / 'out', targets=[(1, .5)], per_target=1, seed=1, tolerance=.02)
    row = json.loads((tmp_path / 'out' / result['groups'][0]['directory'] / 'manifest.json').read_text())['candidates'][0]
    assert row['sample_id'] == 'near' and result['frequency_tolerance'] == .02
    with pytest.raises(ValueError, match='insufficient'):
        prepare(inventory, pool, tmp_path / 'strict', targets=[(1, .5)], per_target=1, seed=1)

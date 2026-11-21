import json

import h5py
import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_verified_merge import merge


def make_batch(path, masks, groups):
    path.mkdir()
    records = []
    with h5py.File(path / 'positive.h5', 'w') as h:
        for i, (mask, lineage) in enumerate(zip(masks, groups)):
            bands = np.tile(np.arange(10, dtype=np.float32), (3, 1))
            record = {'index': i, 'sample_id': f'{path.name}:{i}', 'group': lineage,
                      'mask_key': hash_raster_content(mask, material_kind='binary'),
                      'split': 'development', 'lower_band': 3, 'valid_pairs': [3],
                      'lower': 2., 'upper': 3.}
            group = h.create_group(f'candidate_{i:04d}')
            group['binary_mask'] = mask
            group['k_points'] = np.zeros((3, 2))
            group['bands'] = bands
            group.attrs['record_json'] = json.dumps(record)
            records.append(record)
    (path / 'manifest.json').write_text(json.dumps({'candidates': records,
        'positive_h5_sha256': file_sha256(path / 'positive.h5')}))


def test_merge_deduplicates_symmetry_and_unions_parent_groups(tmp_path):
    mask = np.array([[1, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=np.uint8)
    other = np.array([[1, 0, 0], [0, 0, 0], [0, 0, 0]], dtype=np.uint8)
    first, second = tmp_path / 'first', tmp_path / 'second'
    make_batch(first, [mask, other], ['a', 'b'])
    make_batch(second, [np.rot90(mask)], ['b'])
    report = merge([first, second], tmp_path / 'merged')
    assert report['structures'] == 2
    assert report['positive_by_band'][2] == 2
    assert len(report['aliases']) == 1
    assert report['records'][0]['group'] == report['records'][1]['group']
    with h5py.File(tmp_path / 'merged/positive.h5') as h:
        assert len(h) == 2


def test_merge_rejects_altered_input(tmp_path):
    batch = tmp_path / 'batch'
    make_batch(batch, [np.eye(3, dtype=np.uint8)], ['a'])
    with h5py.File(batch / 'positive.h5', 'a') as h:
        h.attrs['altered'] = True
    with pytest.raises(ValueError, match='hash mismatch'):
        merge([batch], tmp_path / 'merged')

import json

import h5py
import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_verified_merge
from phc2d.workflows.data.gap_dataset.verified_batches import merge, merge_main


def test_legacy_merge_exports_canonical_entrypoints():
    assert gap_verified_merge.merge is merge
    assert gap_verified_merge.main is merge_main


def make_batch(path, masks, groups, *, split="development", frozen=False, band=3):
    path.mkdir()
    records = []
    with h5py.File(path / 'positive.h5', 'w') as h:
        for i, (mask, lineage) in enumerate(zip(masks, groups)):
            bands = np.tile(np.arange(10, dtype=np.float32), (3, 1))
            record = {'index': i, 'sample_id': f'{path.name}:{i}', 'group': lineage,
                      'mask_key': hash_raster_content(mask, material_kind='binary'),
                      'split': split, 'lower_band': band, 'valid_pairs': [band],
                      'lower': float(band - 1), 'upper': float(band)}
            group = h.create_group(f'candidate_{i:04d}')
            group['binary_mask'] = mask
            group['k_points'] = np.zeros((3, 2))
            group['bands'] = bands
            group.attrs['record_json'] = json.dumps(record)
            records.append(record)
    (path / 'manifest.json').write_text(json.dumps({'candidates': records,
        'positive_h5_sha256': file_sha256(path / 'positive.h5'),
        'frozen_manifest_sha256': 'frozen-hash' if frozen else None}))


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


def test_frozen_merge_requires_provenance_and_prevents_cross_split_leakage(tmp_path):
    mask = np.array([[1, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=np.uint8)
    other = np.array([[1, 0, 0], [0, 0, 0], [0, 0, 0]], dtype=np.uint8)
    train, test = tmp_path / 'train', tmp_path / 'test'
    make_batch(train, [mask], ['a'])
    make_batch(test, [other], ['b'], split='test', frozen=True)
    with pytest.raises(ValueError, match='unauthorized frozen'):
        merge([train, test], tmp_path / 'not_enabled')
    result = merge([train, test], tmp_path / 'enabled', allow_frozen=True)
    assert result['schema'] == 'phc2d.verified_gap_dataset.v1'
    assert {r['split'] for r in result['records']} == {'development', 'test'}
    collision = tmp_path / 'collision'
    make_batch(collision, [np.rot90(mask)], ['c'], split='test', frozen=True)
    with pytest.raises(ValueError, match='geometry crosses'):
        merge([train, collision], tmp_path / 'bad_geometry', allow_frozen=True)
    same_lineage = tmp_path / 'same_lineage'
    make_batch(same_lineage, [other], ['a'], split='test', frozen=True)
    with pytest.raises(ValueError, match='lineage group crosses'):
        merge([train, same_lineage], tmp_path / 'bad_lineage', allow_frozen=True)
    unknown = tmp_path / 'unknown'
    make_batch(unknown, [other], ['d'], split='validation')
    with pytest.raises(ValueError, match='unverified or unauthorized'):
        merge([train, unknown], tmp_path / 'bad_provenance', allow_frozen=True)


def test_merge_never_silently_discards_another_verified_band(tmp_path):
    mask = np.array([[1, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=np.uint8)
    first, second = tmp_path / 'first', tmp_path / 'second'
    make_batch(first, [mask], ['a'], band=3)
    make_batch(second, [np.rot90(mask)], ['a'], band=4)
    with pytest.raises(ValueError, match='another verified band'):
        merge([first, second], tmp_path / 'merged')

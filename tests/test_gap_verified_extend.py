import json

import h5py
import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_verified_extend
from phc2d.workflows.data.gap_dataset.materialization import extend


def _write_cell(h, name, mask, row, *, wrong_spectrum=False):
    group = h.create_group(name)
    group['binary_mask'] = mask
    group['k_points'] = np.zeros((2, 2))
    group['bands'] = np.tile([.1, .31 if wrong_spectrum else .3, .6, .8], (2, 1))
    group.attrs['record_json'] = json.dumps(row)


def _fixture(tmp_path, *, variant=None):
    source, batch = tmp_path / 'source', tmp_path / 'batch'
    source.mkdir()
    batch.mkdir()
    old = np.array([[1, 0, 0], [0, 0, 0], [0, 0, 0]], dtype=np.uint8)
    new = np.array([[1, 1, 0], [0, 0, 0], [0, 0, 0]], dtype=np.uint8)
    if variant == 'equivalent':
        new = np.roll(old, 1, axis=0)
    old_row = {'index': 0, 'sample_id': 'old', 'mask_key': hash_raster_content(old, material_kind='binary'),
               'group': 'field_seed:123', 'split': 'test' if variant == 'leakage' else 'development',
               'lower_band': 1, 'valid_pairs': [1], 'lower': .1, 'upper': .3, 'uncertainty': .01}
    new_row = {'index': 0, 'sample_id': 'new', 'mask_key': hash_raster_content(new, material_kind='binary'),
               'group': 'field:123' if variant == 'leakage' else 'field:456', 'split': 'development',
               'lower_band': 1, 'valid_pairs': [1], 'lower': .1, 'upper': .3, 'uncertainty': .01,
               'numerical_gate': True, 'refinement_sha256': 'verified'}
    with h5py.File(source / 'positive.h5', 'w') as h:
        _write_cell(h, 'sample_000000', old, old_row)
    (source / 'manifest.json').write_text(json.dumps({'structures': 1, 'records': [old_row],
        'positive_by_band': [1, 0, 0], 'positive_h5_sha256': file_sha256(source / 'positive.h5')}))
    with h5py.File(batch / 'positive.h5', 'w') as h:
        _write_cell(h, 'candidate_0000', new, new_row, wrong_spectrum=variant == 'spectrum')
    (batch / 'manifest.json').write_text(json.dumps({'candidates': [new_row],
        'positive_h5_sha256': file_sha256(batch / 'positive.h5')}))
    return source, batch


def test_extend_retains_source_and_adds_traceable_verified_cell(tmp_path):
    assert gap_verified_extend.extend is extend
    source, batch = _fixture(tmp_path)
    original = file_sha256(source / 'positive.h5')
    result = extend(source, [batch], tmp_path / 'out')
    assert result['structures'] == 2 and result['added_structures'] == 1
    assert result['positive_by_band'] == [2, 0, 0]
    assert result['source_positive_h5_sha256'] == original == file_sha256(source / 'positive.h5')
    assert result['appended_batches'][0]['manifest_sha256'] == file_sha256(batch / 'manifest.json')
    with h5py.File(tmp_path / 'out' / 'positive.h5') as h:
        assert len(h) == 2
        assert json.loads(h['sample_000001'].attrs['record_json']) == result['records'][1]
        np.testing.assert_array_equal(h['sample_000001/binary_mask'][:], [[1, 1, 0], [0, 0, 0], [0, 0, 0]])


@pytest.mark.parametrize('variant, message', [
    ('equivalent', 'periodically equivalent'),
    ('leakage', 'lineage crosses splits'),
    ('spectrum', 'primary spectrum differs'),
])
def test_extend_rejects_incompatible_new_samples_before_writing(tmp_path, variant, message):
    source, batch = _fixture(tmp_path, variant=variant)
    with pytest.raises(ValueError, match=message):
        extend(source, [batch], tmp_path / 'out')
    assert not (tmp_path / 'out').exists()


def test_extend_rejects_changed_batch_hash(tmp_path):
    source, batch = _fixture(tmp_path)
    with h5py.File(batch / 'positive.h5', 'a') as h:
        h.attrs['changed'] = True
    with pytest.raises(ValueError, match='batch hash mismatch'):
        extend(source, [batch], tmp_path / 'out')
    assert not (tmp_path / 'out').exists()


@pytest.mark.parametrize('variant', ['missing_manifest', 'wrong_hash', 'wrong_split'])
def test_extend_rejects_frozen_samples_without_explicit_verified_identity(tmp_path, variant):
    source, batch = _fixture(tmp_path)
    manifest = json.loads((batch / 'manifest.json').read_text())
    row = manifest['candidates'][0]
    row['split'] = 'validation'
    frozen = tmp_path / 'frozen.json'
    frozen_row = dict(row)
    if variant == 'wrong_split':
        frozen_row['split'] = 'test'
    frozen.write_text(json.dumps({'candidates': [frozen_row]}))
    manifest['frozen_manifest_sha256'] = ('a' * 64 if variant == 'wrong_hash' else file_sha256(frozen))
    with h5py.File(batch / 'positive.h5', 'a') as h:
        h['candidate_0000'].attrs['record_json'] = json.dumps(row)
    manifest['positive_h5_sha256'] = file_sha256(batch / 'positive.h5')
    (batch / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='unverified or unauthorized frozen split'):
        extend(source, [batch], tmp_path / 'out',
               frozen_manifests=() if variant == 'missing_manifest' else (frozen,))
    assert not (tmp_path / 'out').exists()


def test_extend_retains_verified_frozen_split_when_explicitly_enabled(tmp_path):
    source, batch = _fixture(tmp_path)
    manifest = json.loads((batch / 'manifest.json').read_text())
    row = manifest['candidates'][0]
    row['split'] = 'validation'
    frozen = tmp_path / 'frozen.json'
    frozen.write_text(json.dumps({'candidates': [row]}))
    manifest['frozen_manifest_sha256'] = file_sha256(frozen)
    with h5py.File(batch / 'positive.h5', 'a') as h:
        h['candidate_0000'].attrs['record_json'] = json.dumps(row)
    manifest['positive_h5_sha256'] = file_sha256(batch / 'positive.h5')
    (batch / 'manifest.json').write_text(json.dumps(manifest))
    result = extend(source, [batch], tmp_path / 'out', frozen_manifests=(frozen,))
    assert result['records'][1]['split'] == 'validation'
    with h5py.File(tmp_path / 'out' / 'positive.h5') as h:
        assert json.loads(h['sample_000001'].attrs['record_json'])['split'] == 'validation'


def test_extend_rejects_frozen_lineage_from_development(tmp_path):
    source, batch = _fixture(tmp_path)
    manifest = json.loads((batch / 'manifest.json').read_text())
    row = manifest['candidates'][0]
    row.update(split='test', group='field:123')
    frozen = tmp_path / 'frozen.json'
    frozen.write_text(json.dumps({'candidates': [row]}))
    manifest['frozen_manifest_sha256'] = file_sha256(frozen)
    with h5py.File(batch / 'positive.h5', 'a') as h:
        h['candidate_0000'].attrs['record_json'] = json.dumps(row)
    manifest['positive_h5_sha256'] = file_sha256(batch / 'positive.h5')
    (batch / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='lineage crosses splits'):
        extend(source, [batch], tmp_path / 'out', frozen_manifests=(frozen,))
    assert not (tmp_path / 'out').exists()

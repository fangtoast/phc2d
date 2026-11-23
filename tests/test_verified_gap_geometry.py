import json

import h5py
import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.verified_gap_geometry import export


def _source(path, *, shared_lineage=False):
    path.mkdir()
    masks = [np.array([[1, 0], [0, 0]], dtype=np.uint8),
             np.array([[1, 1], [0, 0]], dtype=np.uint8)]
    rows = []
    with h5py.File(path / 'positive.h5', 'w') as h:
        for i, mask in enumerate(masks):
            row = {'mask_key': hash_raster_content(mask, material_kind='binary'),
                   'split': ('development', 'validation')[i],
                   'group': 'field:1' if shared_lineage else f'field:{i}'}
            group = h.create_group(f'sample_{i:06d}')
            group['binary_mask'] = mask
            group.attrs['record_json'] = json.dumps(row)
            rows.append(row)
    manifest = {'structures': len(rows), 'records': rows,
                'positive_h5_sha256': file_sha256(path / 'positive.h5')}
    (path / 'manifest.json').write_text(json.dumps(manifest))
    return masks


def test_export_preserves_verified_geometry_and_records(tmp_path):
    source, output = tmp_path / 'source', tmp_path / 'output'
    masks = _source(source)
    result = export(source, output)
    assert result['structures'] == 2 and result['shape'] == [2, 2]
    assert result['source_manifest_sha256'] == result['certified_manifest_sha256']
    assert result['geometry_sha256'] == file_sha256(output / 'geometry.npz')
    with np.load(output / 'geometry.npz') as data:
        np.testing.assert_array_equal(data['binary_mask'], np.stack(masks))
    assert json.loads((output / 'certified_manifest.json').read_text()) == json.loads(
        (source / 'manifest.json').read_text())


def test_export_rejects_cross_split_lineage(tmp_path):
    source = tmp_path / 'source'
    _source(source, shared_lineage=True)
    with pytest.raises(ValueError, match='cross-split lineage'):
        export(source, tmp_path / 'output')
    assert not (tmp_path / 'output').exists()


def test_export_rejects_changed_source(tmp_path):
    source = tmp_path / 'source'
    _source(source)
    with h5py.File(source / 'positive.h5', 'a') as h:
        h['sample_000000/binary_mask'][0, 0] = 0
    with pytest.raises(ValueError, match='HDF5 hash mismatch'):
        export(source, tmp_path / 'output')
    assert not (tmp_path / 'output').exists()

import json

import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.verified_gap_geometry_extend import extend
from phc2d.inverse.verified_conditional_diffusion import load_geometry


def _geometry(folder, masks, splits):
    folder.mkdir()
    records = [{'mask_key': hash_raster_content(a, material_kind='binary'), 'split': split,
                'group': f'field:{i}'} for i, (a, split) in enumerate(zip(masks, splits))]
    np.savez_compressed(folder / 'geometry.npz', binary_mask=np.stack(masks))
    (folder / 'certified_manifest.json').write_text(json.dumps({'records': records}))
    digest = file_sha256(folder / 'certified_manifest.json')
    (folder / 'manifest.json').write_text(json.dumps({'geometry_sha256': file_sha256(folder / 'geometry.npz'),
        'certified_manifest_sha256': digest, 'source_manifest_sha256': digest, 'structures': len(records),
        'shape': list(masks[0].shape)}))
    return records


def test_extension_preserves_base_excludes_near_and_rejects_missing_audit(tmp_path):
    a = np.array([[0, 0], [0, 1]], dtype=np.uint8)
    b = np.array([[0, 0], [1, 1]], dtype=np.uint8)
    c = np.array([[0, 1], [1, 1]], dtype=np.uint8)
    d = np.array([[1, 1], [1, 1]], dtype=np.uint8)
    base, candidate = tmp_path / 'base', tmp_path / 'candidate'
    original = _geometry(base, [a, b], ['development', 'validation'])
    candidate_rows = _geometry(candidate, [a, b, c, d], ['development', 'validation', 'development', 'development'])
    inputs = tmp_path / 'inputs'
    pool = inputs / 'pool'
    pool.mkdir(parents=True)
    np.savez_compressed(inputs / 'evaluation_reference.npz', binary_mask=np.stack([b]))
    np.savez_compressed(pool / 'candidates.npz', binary_mask=np.stack([c, d]))
    pool_meta = {'candidate_sha256': file_sha256(pool / 'candidates.npz'),
                 'reference_sha256': file_sha256(inputs / 'evaluation_reference.npz'),
                 'candidate_geometry_sha256': file_sha256(candidate / 'geometry.npz'),
                 'reference_geometry_sha256': file_sha256(base / 'geometry.npz'),
                 'extra_source_indices': [2, 3], 'reference_indices': [1]}
    (pool / 'manifest.json').write_text(json.dumps(pool_meta))
    audits = tmp_path / 'audits'
    audits.mkdir()
    audit = {'excluded_sha256': pool_meta['reference_sha256'], 'pool_sha256': pool_meta['candidate_sha256'],
             'frozen_manifest_sha256': file_sha256(pool / 'manifest.json'), 'prior_reference_count': 1,
             'max_pixels': 0, 'max_fraction': .01, 'start': 0, 'stop': 2,
             'candidates': [{'index': 0, 'matches': []}, {'index': 1, 'matches': [{'reference_index': 0}]}]}
    (audits / 'shard_00.json').write_text(json.dumps(audit))
    output = tmp_path / 'output'
    result = extend(base, candidate, inputs, audits, output)
    assert result['added_development'] == 1 and result['excluded_near_evaluation'] == 1
    assert result['split_counts'] == {'development': 2, 'validation': 1}
    masks, records = load_geometry(output, source_manifest_sha256=result['source_manifest_sha256'])
    assert records == original + [candidate_rows[2]]
    np.testing.assert_array_equal(masks, np.stack([a, b, c]))
    audit['stop'] = 1
    audit['candidates'] = audit['candidates'][:1]
    (audits / 'shard_00.json').write_text(json.dumps(audit))
    with pytest.raises(ValueError, match='do not cover'):
        extend(base, candidate, inputs, audits, tmp_path / 'bad')

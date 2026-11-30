import json
import numpy as np
import pytest
from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_frozen_target_replay
from phc2d.workflows.data.gap_replay.selection import prepare_frozen_target_replay as prepare


def test_target_replay_preserves_frozen_groups_and_limit(tmp_path):
    assert gap_frozen_target_replay.prepare is prepare
    pool = tmp_path / 'pool'
    pool.mkdir()
    masks = np.random.default_rng(3).integers(0, 2, (4, 8, 8), dtype=np.uint8)
    np.savez(pool / 'candidates.npz', binary_mask=masks)
    rows = [{'index': i, 'sample_id': str(i), 'group': str(i), 'seed': i,
             'split': 'validation' if i < 2 else 'test', 'focus_frequency': .4 if i % 2 == 0 else .6,
             'mask_key': hash_raster_content(m, material_kind='binary')} for i, m in enumerate(masks)]
    (pool / 'manifest.json').write_text(json.dumps({'schema': 'phc2d.frozen_guided_candidates.v1',
        'candidate_sha256': file_sha256(pool / 'candidates.npz'), 'candidates': rows}))
    coarse = tmp_path / 'coarse.json'
    coarse.write_text(json.dumps({'candidate_pool_sha256': file_sha256(pool / 'candidates.npz'),
        'pool_manifest_sha256': file_sha256(pool / 'manifest.json'), 'computed': 4, 'physical_unique': 4,
        'candidate_results': {str(i): {'status': 'computed', 'lower': [.3], 'upper': [.7]} for i in range(4)}}))
    result = prepare(pool, coarse, tmp_path / 'out', lower_band=1, frequencies=(.4, .6), quota=1)
    assert all(g['coarse_hits'] == g['selected'] == 1 for g in result['groups'])
    assert len({i for g in result['groups'] for i in g['pool_indices']}) == 4
    for g in result['groups']:
        name = f"{g['split']}_{g['frequency']:.3f}".replace('.', '_')
        row = json.loads((tmp_path / 'out' / name / 'manifest.json').read_text())['candidates'][0]
        assert row['split'] == g['split'] and row['focus_frequency'] == g['frequency']

    (pool / 'manifest.json').write_text((pool / 'manifest.json').read_text() + ' ')
    with pytest.raises(ValueError, match='coarse result pool mismatch'):
        prepare(pool, coarse, tmp_path / 'mismatch', lower_band=1, frequencies=(.4, .6), quota=1)

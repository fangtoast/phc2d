import json
import numpy as np
from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_development_replay
from phc2d.workflows.data.gap_replay.selection import prepare_development_replay as prepare


def test_replay_uses_bound_complete_labels_and_never_reuses_masks(tmp_path):
    assert gap_development_replay.prepare is prepare
    pool = tmp_path / 'pool'
    pool.mkdir()
    masks = np.random.default_rng(1).integers(0, 2, (4, 8, 8), dtype=np.uint8)
    np.savez(pool / 'candidates.npz', binary_mask=masks)
    rows = [{'index': i, 'sample_id': str(i), 'seed': i, 'split': 'development',
             'mask_key': hash_raster_content(m, material_kind='binary')} for i, m in enumerate(masks)]
    (pool / 'manifest.json').write_text(json.dumps({'candidate_sha256': file_sha256(pool / 'candidates.npz'), 'candidates': rows}))
    coarse = tmp_path / 'coarse.json'
    coarse.write_text(json.dumps({'candidate_pool_sha256': file_sha256(pool / 'candidates.npz'),
        'pool_manifest_sha256': file_sha256(pool / 'manifest.json'), 'candidate_results': {
            str(i): {'status': 'computed', 'lower': [.2, .4], 'upper': [.3, .5]} for i in range(4)}}))
    result = prepare(pool, (coarse,), tmp_path / 'out', targets=((1, 2, (.25,)), (2, 2, (.45,))), seed=3)
    assert [len(x['pool_indices']) for x in result['groups']] == [2, 2]
    assert len(set(sum((x['pool_indices'] for x in result['groups']), []))) == 4
    assert all(x['coarse_target_hits'] == 2 for x in result['groups'])

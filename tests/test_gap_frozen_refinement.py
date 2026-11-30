import json
import numpy as np
from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_frozen_refinement
from phc2d.workflows.data.gap_replay.selection import prepare_frozen_refinement as prepare


def test_frozen_selection_avoids_cross_band_reuse_and_preserves_splits(tmp_path):
    assert gap_frozen_refinement.prepare is prepare
    pool = tmp_path / 'pool'
    pool.mkdir()
    masks = np.random.default_rng(5).integers(0, 2, (4, 8, 8), dtype=np.uint8)
    np.savez(pool / 'candidates.npz', binary_mask=masks)
    rows = [{'index': i, 'sample_id': str(i), 'group': str(i), 'seed': i,
             'split': 'validation' if i < 2 else 'test',
             'mask_key': hash_raster_content(m, material_kind='binary')} for i, m in enumerate(masks)]
    (pool / 'manifest.json').write_text(json.dumps({'candidate_sha256': file_sha256(pool / 'candidates.npz'), 'candidates': rows}))
    coarse = tmp_path / 'coarse.json'
    coarse.write_text(json.dumps({'computed': 4, 'physical_unique': 4,
        'candidate_pool_sha256': file_sha256(pool / 'candidates.npz'),
        'pool_manifest_sha256': file_sha256(pool / 'manifest.json'), 'candidate_results': {
        str(i): {'status': 'computed', 'lower': [.2, .4], 'upper': [.3, .5]} for i in range(4)}}))
    r = prepare(pool, coarse, tmp_path / 'out', frequencies=(.25, .45), quota=1)
    assert r['splits']['validation']['counts'] == [1, 1]
    assert r['splits']['test']['counts'] == [1, 1]
    selected = []
    for entry in r['groups']:
        m = json.loads((tmp_path / 'out' / f"{entry['split']}_b{entry['band']:02d}" / 'manifest.json').read_text())
        assert m['candidates'][0]['split'] == entry['split']
        selected.append(m['candidates'][0]['coarse_index'])
    assert sorted(selected) == list(range(4))

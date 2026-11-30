import json

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_target_label_pool
from phc2d.workflows.data.gap_acquisition.pools import build_target_label_pool as build


def test_target_pool_keeps_validation_mother_out_of_training(tmp_path):
    assert gap_target_label_pool.build is build
    base = tmp_path / 'base'
    base.mkdir()
    np.savez(base / 'pool.npz', binary_mask=np.zeros((2, 2, 2), dtype=np.uint8),
             lower=np.zeros((2, 2)), upper=np.ones((2, 2)), split=np.array(['initial', 'pool']),
             group=np.array(['F:1', 'F:2']), source=np.array(['F', 'F']), source_row=np.array([1, 2]))
    (base / 'manifest.json').write_text(json.dumps({'pool_sha256': file_sha256(base / 'pool.npz')}))
    parents = tmp_path / 'parents.json'
    parents.write_text(json.dumps({'candidates': [{'source': 'F', 'source_row': 1},
                                                  {'source': 'F', 'source_row': 2}]}))
    proposals = tmp_path / 'proposals'
    proposals.mkdir()
    rows = [{'parent_index': i // 3} for i in range(6)]
    np.savez(proposals / 'candidates.npz', binary_mask=np.zeros((6, 2, 2), dtype=np.uint8))
    (proposals / 'manifest.json').write_text(json.dumps({'candidates': rows,
        'candidate_sha256': file_sha256(proposals / 'candidates.npz'),
        'input_manifest_sha256': file_sha256(parents)}))
    physics = tmp_path / 'physics.json'
    physics.write_text(json.dumps({'computed': 6, 'physical_unique': 6,
        'candidate_results': {str(i): {'status': 'computed', 'lower': [0., 0.], 'upper': [1., 1.]}
                              for i in range(6)}}))
    build(base, proposals, physics, parents, tmp_path / 'out', validation_group='F:1',
          initial_per_parent=1, seed=4)
    with np.load(tmp_path / 'out/pool.npz') as data:
        assert set(data['split'][data['group'] == 'F:1']) == {'validation'}
        assert set(data['split'][data['group'] == 'F:2']) == {'initial', 'pool'}

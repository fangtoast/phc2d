import json

import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_predictor_replay import compare
from phc2d.workflows.data.gap_acquisition.analysis import compare_predictor_replay


def test_compare_requires_complete_unique_physics_and_counts_parents(tmp_path):
    pool = tmp_path / 'pool'
    pool.mkdir()
    (pool / 'candidates.npz').write_bytes(b'frozen pool')
    (pool / 'manifest.json').write_text(json.dumps({'candidate_sha256': file_sha256(pool / 'candidates.npz'),
        'candidates': [{'proposal': 'periodic_warp', 'source': 'F', 'source_row': 1},
                       {'proposal': 'periodic_warp', 'source': 'F', 'source_row': 1},
                       {'proposal': 'independent', 'seed': 3}]}))
    selection = tmp_path / 'selection.json'
    selection.write_text(json.dumps({'pool_sha256': file_sha256(pool / 'candidates.npz'),
        'random': [0, 2], 'target': [0, 1], 'checkpoint_sha256': ['model']}))
    physics = tmp_path / 'physics.json'
    physics.write_text(json.dumps({'computed': 3, 'physical_unique': 3, 'candidate_results': {
        str(i): {'status': 'computed', 'lower': [0.], 'upper': [1. if i < 2 else .1]} for i in range(3)}}))
    result = compare(pool, {'seed': selection}, [physics], tmp_path / 'out.json',
                     lower_band=1, frequencies=[.5], queries_per_arm=2)
    hit = result['models']['seed']['arms']['target']['hits']['0.5']
    assert (hit['count'], hit['independent_parents']) == (2, 1)
    with pytest.raises(ValueError, match='duplicate'):
        compare(pool, {'seed': selection}, [physics, physics], tmp_path / 'bad.json',
                lower_band=1, frequencies=[.5], queries_per_arm=2)


def test_legacy_exports_use_canonical_owners():
    assert compare is compare_predictor_replay

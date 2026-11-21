import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_hard_replay_analysis import analyze


def test_analysis_requires_refinement_and_counts_groups(tmp_path):
    pool = tmp_path / 'pool'
    pool.mkdir()
    np.savez(pool / 'pool.npz', lower=np.array([[.4], [.4], [.6]]),
             upper=np.array([[.6], [.6], [.7]]), split=np.array(['pool', 'pool', 'validation']),
             group=np.array(['mother', 'mother', 'heldout']))
    digest = file_sha256(pool / 'pool.npz')
    (pool / 'manifest.json').write_text(json.dumps({'pool_sha256': digest, 'candidate_pool_sha256': 'source'}))
    inputs = tmp_path / 'inputs.json'
    inputs.write_text(json.dumps({'parent_candidate_sha256': 'source', 'candidates': [{'index': i, 'coarse_index': i, 'sample_id': str(i)}
                                                   for i in range(2)]}))
    summary = tmp_path / 'summary.json'
    summary.write_text(json.dumps({'input_manifest_sha256': file_sha256(inputs), 'frequency': .5,
        'expected': 2, 'completed': 2, 'candidates': [{'index': i, 'sample_id': str(i), 'target_hit': True}
                                                        for i in range(2)]}))
    run = tmp_path / 'run.json'
    run.write_text(json.dumps({'pool_sha256': digest, 'rounds': 1, 'batch_size': 2,
        'history': [{'selected_pool_indices': [0, 1], 'validation_edge_mae': [[.1, .2]]}]}))
    result = analyze(pool, {'test': run}, [(inputs, summary)], band=1, frequency=.5)
    assert result['runs']['test']['refined_hits'] == 2
    assert result['runs']['test']['refined_hit_groups'] == 1
    with pytest.raises(ValueError, match='lack refinement'):
        analyze(pool, {'test': run}, [], band=1, frequency=.5)

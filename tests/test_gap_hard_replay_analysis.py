import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_hard_replay_analysis import analyze, heldout_diagnostic
from phc2d.workflows.data.gap_acquisition.analysis import analyze as canonical_analyze
from phc2d.workflows.data.gap_acquisition.analysis import (
    heldout_diagnostic as canonical_heldout_diagnostic,
)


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
    run.write_text(json.dumps({'pool_sha256': digest, 'rounds': 1, 'batch_size': 2,
        'history': [{'selected_pool_indices': [0, 1]}]}))
    classified = analyze(pool, {'test': run}, [(inputs, summary)], band=1, frequency=.5)
    assert classified['runs']['test']['refined_hits'] == 2
    assert classified['runs']['test']['validation_edge_mae'] is None
    with pytest.raises(ValueError, match='lack refinement'):
        analyze(pool, {'test': run}, [], band=1, frequency=.5)
    inputs.write_text(json.dumps({'parent_candidate_sha256': 'source', 'candidates': [
        {'index': 0, 'coarse_index': 0, 'sample_id': '0'}]}))
    summary.write_text(json.dumps({'input_manifest_sha256': file_sha256(inputs), 'frequency': .5,
        'expected': 1, 'completed': 1, 'candidates': [{'index': 0, 'sample_id': '0', 'target_hit': True}]}))
    with np.load(pool / 'pool.npz') as d:
        lower, upper, split, group = d['lower'].copy(), d['upper'].copy(), d['split'].copy(), d['group'].copy()
    split[0] = 'initial'
    np.savez(pool / 'pool.npz', lower=lower, upper=upper, split=split, group=group)
    digest = file_sha256(pool / 'pool.npz')
    (pool / 'manifest.json').write_text(json.dumps({'pool_sha256': digest, 'proposal_sha256': 'source'}))
    run.write_text(json.dumps({'pool_sha256': digest, 'rounds': 1, 'batch_size': 1,
        'history': [{'selected_pool_indices': [1], 'validation_edge_mae': [[.1, .2]]}]}))
    shifted = analyze(pool, {'test': run}, [(inputs, summary)], band=1, frequency=.5,
                      index_offset=1, candidate_hash_key='proposal_sha256')
    assert shifted['runs']['test']['refined_hits'] == 1


def test_single_mother_diagnostic_counts_prediction_failure(tmp_path):
    pool = tmp_path / 'pool'
    pool.mkdir()
    np.savez(pool / 'pool.npz', lower=np.array([[.4], [.2]]), upper=np.array([[.6], [.3]]),
             split=np.array(['validation', 'initial']), group=np.array(['a', 'b']))
    (pool / 'manifest.json').write_text(json.dumps({'pool_sha256': file_sha256(pool / 'pool.npz')}))
    pred = tmp_path / 'pred.npz'
    np.savez(pred, predictions=np.array([[[[.6, .7]], [[.2, .3]]]]))
    result = heldout_diagnostic(pool, {'model': pred}, group='a', band=1, frequency=.5)
    assert result['runs']['model']['actual_hits'] == 1
    assert result['runs']['model']['predicted_hits'] == 0

def test_legacy_exports_use_canonical_workflow():
    assert analyze is canonical_analyze
    assert heldout_diagnostic is canonical_heldout_diagnostic

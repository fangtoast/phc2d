"""Reuse exact-mask spectra without dropping new or failed candidates."""

from dataclasses import asdict
import json
from pathlib import Path

import numpy as np
import pytest

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.replay.generated_masks import solver_config
from phc2d.replay.protocol_identity import solver_protocol_identity
from phc2d.solvers.mpb_parallel import hash_array
from phc2d.workflows.inverse.conditional_generation.coarse_cache import combine, plan


def _pool(path, masks):
    path.mkdir()
    np.savez_compressed(path / 'candidates.npz', binary_mask=masks)
    meta = {'candidate_sha256': file_sha256(path / 'candidates.npz'),
            'candidates': [{'mask_hash': hash_array(mask)} for mask in masks]}
    (path / 'manifest.json').write_text(json.dumps(meta))
    return meta


def test_cache_reuses_only_verified_exact_spectrum(tmp_path):
    a, b, c = (np.full((4, 4), value, dtype=np.uint8) for value in (0, 1, 0))
    c = c.copy()
    c[0, 0] = 1
    prior, current = tmp_path / 'prior', tmp_path / 'current'
    prior_meta = _pool(prior, np.stack([a, b]))
    current_meta = _pool(current, np.stack([a, b, c]))
    root = Path(__file__).resolve().parents[1]
    environment_hash = 'a' * 64
    protocol = solver_protocol_identity(root, environment_hash)
    previous = tmp_path / 'previous.json'
    previous.write_text(json.dumps({'candidate_pool_sha256': prior_meta['candidate_sha256'],
        'pool_manifest_sha256': file_sha256(prior / 'manifest.json'), 'selection_sha256': 'selection', 'solver_protocol': protocol,
        'candidate_results': {'0': {'status': 'computed', 'lower': [.1], 'upper': [.2]},
                              '1': {'status': 'failed', 'error': 'failed'}}}))
    inputs, results = tmp_path / 'inputs', tmp_path / 'results'
    inputs.mkdir()
    np.savez_compressed(inputs / 'shard_00.npz', binary_mask=np.stack([a, b]))
    digest = file_sha256(inputs / 'shard_00.npz')
    (inputs / 'manifest.json').write_text(json.dumps({'selection_sha256': 'selection',
        'shards': [{'index': 0, 'file': 'shard_00.npz', 'sha256': digest}]}))
    (results / 'shard_00').mkdir(parents=True)
    points, _ = build_full_bz_grid(9)
    identity = {'source_sha256': digest, 'solver': asdict(solver_config(64)), 'k_points': points.tolist()}
    (results / 'shard_00/identity.json').write_text(json.dumps(identity))
    cache = tmp_path / 'cache'
    with pytest.raises(ValueError, match='implementation or environment'):
        plan(prior, previous, inputs, results, current, tmp_path / 'wrong_env', shards=1, code_root=root,
             environment_sha256='b' * 64)
    assert plan(prior, previous, inputs, results, current, cache, shards=1, code_root=root,
                environment_sha256=environment_hash) == {'reused': 1, 'pending': 2, 'shards': 1}
    new = tmp_path / 'new.json'
    new.write_text(json.dumps({'candidate_pool_sha256': current_meta['candidate_sha256'],
        'pool_manifest_sha256': file_sha256(current / 'manifest.json'), 'solver_protocol': protocol,
        'candidate_results': {'1': {'status': 'computed'}, '2': {'status': 'failed'}}}))
    combined = combine(cache / 'cache.json', prior, previous, current, new, tmp_path / 'combined.json')
    assert combined['reused_count'] == 1 and combined['physical_unique'] == 2
    assert combined['candidate_results']['0']['reused_from']['pool_index'] == 0
    assert combined['candidate_results']['0']['solve_time_s'] == 0
    assert combined['candidate_results']['2']['status'] == 'failed'
    identity['solver']['resolution'] = 32
    (results / 'shard_00/identity.json').write_text(json.dumps(identity))
    with pytest.raises(ValueError, match='solver protocol'):
        plan(prior, previous, inputs, results, current, tmp_path / 'wrong', shards=1, code_root=root,
             environment_sha256=environment_hash)
    (current / 'candidates.npz').write_bytes(b'tampered')
    with pytest.raises(ValueError, match='candidate pool changed'):
        combine(cache / 'cache.json', prior, previous, current, new, tmp_path / 'tampered.json')

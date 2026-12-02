"""Reuse dense outputs only for matching geometry, band and solver protocol."""

import hashlib
import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.solvers.mpb_parallel import hash_array
from phc2d.workflows.inverse.conditional_generation.dense_cache import materialize, merge_scores


def _inputs(path, mask, band):
    path.mkdir()
    target = path / 'candidate_0000.npy'
    np.save(target, mask)
    row = {'index': 0, 'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest(),
           'file_sha256': file_sha256(target), 'lower_band': band, 'frequencies': [.44, .49]}
    (path / 'manifest.json').write_text(json.dumps({'candidates': [row], 'solver_protocol': {'identity': 'test'}}))
    return row


def test_dense_cache_preserves_exact_protocol_and_identity(tmp_path):
    mask = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    old, new = tmp_path / 'old', tmp_path / 'new'
    row = _inputs(old, mask, 3)
    _inputs(new, mask, 3)
    folder = tmp_path / 'results/candidate_0000'
    folder.mkdir(parents=True)
    identity = {'mask_sha256': row['mask_sha256'], 'lower_band': 3, 'frequency': .44,
                'base_resolution': 128, 'resolution_levels': [160, 192], 'grid_sides': [9, 17, 25, 33],
                'fine_sampling_gate': True, 'tolerance': .0005}
    (folder / 'identity.json').write_text(json.dumps(identity))
    (folder / 'refinement.json').write_text(json.dumps({'lower_band': 3}))
    result = materialize(old, tmp_path / 'results', new, tmp_path / 'cached')
    assert len(result['reused']) == 1 and result['pending'] == 0
    assert (tmp_path / 'cached/candidate_0000/refinement.json').is_file()
    identity['base_resolution'] = 64
    (folder / 'identity.json').write_text(json.dumps(identity))
    with pytest.raises(ValueError, match='solver identity'):
        materialize(old, tmp_path / 'results', new, tmp_path / 'wrong')


def test_merge_scores_reuses_matching_masks_and_rejects_conflicting_evidence(tmp_path):
    masks = [np.array([[0, 1], [1, 0]], dtype=np.uint8), np.ones((2, 2), dtype=np.uint8)]
    pools, inputs, scores = [], [], []
    for name, order in (('old', [0, 1]), ('new', [1, 0])):
        pool = tmp_path / f'{name}_pool'; pool.mkdir()
        array = np.stack([masks[i] for i in order])
        np.savez_compressed(pool / 'candidates.npz', binary_mask=array)
        (pool / 'manifest.json').write_text(json.dumps({'candidate_sha256': file_sha256(pool / 'candidates.npz'),
            'candidates': [{'mask_hash': hash_array(m)} for m in array], 'targets': [{'lower_band': 3, 'frequency': .44}]}))
        folder = tmp_path / f'{name}_inputs'; folder.mkdir()
        (folder / 'manifest.json').write_text(json.dumps({'pool_manifest_sha256': file_sha256(pool / 'manifest.json'),
            'solver_protocol': {'identity': 'same'}, 'candidates': [{'pool_index': 0 if name == 'old' else 1,
                'mask_sha256': hashlib.sha256(masks[0].tobytes()).hexdigest(), 'lower_band': 3, 'frequencies': [.44]}]}))
        path = tmp_path / f'{name}_scores.json'
        row = {'pool_index': 0 if name == 'old' else 1, 'lower_band': 3, 'frequency': .44,
               'status': 'confirmed_hit' if name == 'old' else 'unresolved', 'margin': .01 if name == 'old' else None}
        path.write_text(json.dumps({'dense_manifest_sha256': file_sha256(folder / 'manifest.json'), 'rows': [row]}))
        pools.append(pool); inputs.append(folder); scores.append(path)
    output = tmp_path / 'merged.json'
    result = merge_scores(pools[0], inputs[0], scores[0], pools[1], inputs[1], scores[1], output)
    assert result['mapped_masks'] == 2 and result['replaced_unresolved_rows'] == 1
    assert json.loads(output.read_text())['rows'][0]['status'] == 'confirmed_hit'
    conflict = json.loads(scores[1].read_text())
    conflict['rows'][0].update(status='confirmed_miss', margin=-.01)
    scores[1].write_text(json.dumps(conflict))
    with pytest.raises(ValueError, match='scores disagree'):
        merge_scores(pools[0], inputs[0], scores[0], pools[1], inputs[1], scores[1], tmp_path / 'conflict.json')

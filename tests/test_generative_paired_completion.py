"""Paired supplemental replay keeps frozen identity and avoids duplicate solves."""
import hashlib
import json
import numpy as np
import pytest
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.inverse.conditional_generation.paired_completion import prepare, combine


def write(path, obj):
    path.write_text(json.dumps(obj), encoding='utf8')


def test_supplement_only_selects_unresolved_uncomputed_same_band_and_combines(tmp_path):
    pool = tmp_path / 'pool'; pool.mkdir()
    masks = np.array([np.zeros((4, 4)), np.ones((4, 4)), np.eye(4)], dtype=np.uint8)
    np.savez_compressed(pool / 'candidates.npz', binary_mask=masks)
    write(pool / 'manifest.json', {'candidate_sha256': file_sha256(pool / 'candidates.npz'),
        'targets': [{'lower_band': 3, 'frequency': .44}, {'lower_band': 3, 'frequency': .49}]})
    ph = file_sha256(pool / 'manifest.json')
    coarse = tmp_path / 'coarse.json'; write(coarse, {'pool_manifest_sha256': ph, 'candidate_pool_sha256': file_sha256(pool / 'candidates.npz')})
    initial = tmp_path / 'initial'; initial.mkdir()
    np.save(initial / 'candidate_0000.npy', masks[0], allow_pickle=False)
    row = {'index': 0, 'pool_index': 0, 'lower_band': 3, 'mask_sha256': hashlib.sha256(masks[0].tobytes()).hexdigest(),
           'file_sha256': file_sha256(initial / 'candidate_0000.npy'), 'frequencies': [.44, .49]}
    write(initial / 'manifest.json', {'pool_manifest_sha256': ph, 'coarse_summary_sha256': file_sha256(coarse),
                                      'solver_protocol': {'environment': 'frozen'}, 'candidates': [row]})
    scores = tmp_path / 'scores.json'; write(scores, {'dense_manifest_sha256': file_sha256(initial / 'manifest.json')})
    def occurrence(i, source, target, status):
        return {'pool_index': i, 'source_condition': {'lower_band': source}, 'target': {'lower_band': target}, 'status': status}
    summary = tmp_path / 'summary.json'; write(summary, {'pool_manifest_sha256': ph, 'dense_scores_sha256': file_sha256(scores),
        'occurrences': [occurrence(0, 3, 3, 'unresolved'), occurrence(1, 3, 3, 'unresolved'),
                        occurrence(1, 3, 3, 'unresolved'), occurrence(2, 4, 3, 'unresolved'), occurrence(2, 3, 3, 'confirmed_hit')]})
    extra = tmp_path / 'extra'
    assert prepare(pool, coarse, initial, scores, summary, extra) == {'candidates': 1}
    result = json.loads((extra / 'manifest.json').read_text())
    assert result['candidates'][0]['pool_index'] == 1 and result['candidates'][0]['frequencies'] == [.44, .49]
    first_results, extra_results = tmp_path / 'first_results', tmp_path / 'extra_results'
    for root in (first_results, extra_results):
        folder = root / 'candidate_0000'; folder.mkdir(parents=True)
        write(folder / 'identity.json', {}); write(folder / 'refinement.json', {})
    output = tmp_path / 'combined'
    assert combine(initial, first_results, extra, extra_results, output) == {'candidates': 2}
    assert np.array_equal(np.load(output / 'inputs/candidate_0001.npy'), masks[1])
    write(extra / 'manifest.json', dict(result, solver_protocol={'environment': 'different'}))
    with pytest.raises(ValueError, match='protocol'):
        combine(initial, first_results, extra, extra_results, tmp_path / 'bad')

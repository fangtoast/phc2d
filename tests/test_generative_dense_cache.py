"""Reuse dense outputs only for matching geometry, band and solver protocol."""

import hashlib
import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.inverse.conditional_generation.dense_cache import materialize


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

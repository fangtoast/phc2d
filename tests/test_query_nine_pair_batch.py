import hashlib
import json

import numpy as np
import pytest

from phc2d.query.nine_pair_batch import load_cells


def test_nine_pair_input_has_structure_only_and_is_hash_pinned(tmp_path):
    geometry = tmp_path/'geometry.npz'
    np.savez_compressed(geometry, area=np.zeros((1, 4, 4)))
    roster = tmp_path/'roster.json'
    row = {'cell': 1, 'image_index': 0, 'group': 'random'}
    obj = {'geometry_sha256': hashlib.sha256(geometry.read_bytes()).hexdigest(), 'rows': [row]}
    roster.write_text(json.dumps(obj))
    assert len(load_cells(roster, geometry)[0]) == 1
    row['band'] = 8
    roster.write_text(json.dumps(obj))
    with pytest.raises(ValueError, match='extra data'):
        load_cells(roster, geometry)

import hashlib
import json

import numpy as np
import pytest

from phc2d.query.targeted_batch import load_cells


def test_frozen_prediction_roster_rejects_reference_truth(tmp_path):
    geometry = tmp_path / 'geometry.npz'
    np.savez_compressed(geometry, area=np.zeros((2, 4, 4)))
    roster = tmp_path / 'roster.json'
    row = {'cell': 3, 'image_index': 0, 'band': 8, 'group': 'random'}
    obj = {'geometry_sha256': hashlib.sha256(geometry.read_bytes()).hexdigest(), 'rows': [row]}
    roster.write_text(json.dumps(obj))
    rows, images = load_cells(roster, geometry)
    assert rows == [row] and images.shape == (2, 4, 4)
    row['coarse_bands'] = [1, 2]
    roster.write_text(json.dumps(obj))
    with pytest.raises(ValueError, match='extra data'):
        load_cells(roster, geometry)

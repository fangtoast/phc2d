import json
import hashlib

import numpy as np
import pytest

from phc2d.query.targeted_batch import load_cells
from phc2d.query.targeted_inputs import prepare


def test_freeze_strips_coarse_truth_and_maps_multiple_geometry_arrays(tmp_path):
    paths = [tmp_path/'a.npz', tmp_path/'b.npz']
    np.savez_compressed(paths[0], area=np.zeros((2, 4, 4)))
    np.savez_compressed(paths[1], area=np.ones((1, 4, 4)))
    selection = tmp_path/'selection.json'
    selection.write_text(json.dumps({'complete': True, 'rows': [
        {'id': 2, 'pair': 8, 'group': 'near', 'coarse_gap': .001},
        {'id': 0, 'pair': 4, 'group': 'random', 'coarse_gap': -.02}]}))
    out = tmp_path/'frozen'
    sha = hashlib.sha256(selection.read_bytes()).hexdigest()
    prepare(selection, paths, out, grid_field='area', selection_sha256=sha)
    rows, images = load_cells(out/'roster.json', out/'geometry.npz')
    assert [r['cell'] for r in rows] == [2, 0]
    assert images[0].mean() == 1 and images[1].mean() == 0
    assert 'coarse_gap' not in rows[0]
    with pytest.raises(FileExistsError):
        prepare(selection, paths, out, grid_field='area', selection_sha256=sha)

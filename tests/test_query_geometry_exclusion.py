import json

import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.workflows.forward.band_diagnostics.blind_roster import load_exclusion_roster


def test_exclusion_roster_checks_geometry_identity(tmp_path):
    area = np.array([[[0., 1.], [1., 0.]]], dtype=np.float32)
    row = {'index': 0, 'sample_id': 'case', 'parent_seed_u64': '42',
           'area_hash': hash_raster_content(area[0], material_kind='area_fraction')}
    roster, geometry = tmp_path / 'roster.jsonl', tmp_path / 'geometry.npz'
    roster.write_text(json.dumps(row) + '\n', encoding='utf8')
    np.savez_compressed(geometry, area=area)
    ids, seeds, masks = load_exclusion_roster(roster, geometry, grid_field='area', binary_threshold=.5)
    assert ids == ['case'] and seeds == {42}
    np.testing.assert_array_equal(masks, area >= .5)
    row['area_hash'] = 'incorrect'
    roster.write_text(json.dumps(row), encoding='utf8')
    with pytest.raises(ValueError, match='identity mismatch'):
        load_exclusion_roster(roster, geometry, grid_field='area', binary_threshold=.5)

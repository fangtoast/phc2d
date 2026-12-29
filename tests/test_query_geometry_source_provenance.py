import hashlib
import json

import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.query.geometry_source_provenance import verify


def test_geometry_source_verifies_raster_and_structure_identity(tmp_path):
    geometry, identities, structures = (tmp_path/name for name in ('geometry.npz', 'identities.jsonl', 'structures.jsonl'))
    area = np.array([[[0., 1.], [1., 0.]]], dtype=np.float32)
    np.savez_compressed(geometry, material_area_fraction_grid_64=area)
    row = {'index': 0, 'sample_id': 'x', 'area_hash': hash_raster_content(area[0], material_kind='area_fraction')}
    identities.write_text(json.dumps(row)+'\n'); structures.write_text(json.dumps({'sample_id': 'x'})+'\n')
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    kwargs = {'geometry_sha256': sha(geometry), 'identity_sha256': sha(identities), 'structure_sha256': sha(structures)}
    assert verify(geometry, identities, structures, tmp_path/'ok.json', **kwargs)['cases'] == 1
    structures.write_text(json.dumps({'sample_id': 'wrong'})+'\n'); kwargs['structure_sha256'] = sha(structures)
    with pytest.raises(ValueError, match='identity mismatch'):
        verify(geometry, identities, structures, tmp_path/'bad.json', **kwargs)

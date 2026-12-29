import hashlib
import io
import json
import tarfile

import numpy as np

from phc2d.query.nine_pair_batch import load_cells
from phc2d.query.nine_pair_inputs import prepare


def test_locked_cohort_excludes_spectra_from_prediction_inputs(tmp_path):
    protocol = tmp_path/'protocol.json'
    protocol.write_text(json.dumps({'locked_before_nine_pair_test_labels': True, 'enrichment_size': 512,
                                    'power_assessable': False}))
    assignment = tmp_path/'assignment.json'
    assignment.write_text(json.dumps({'rows': [{'index': i, 'stratum': i % 4, 'random_reserved': i < 512}
                                               for i in range(1024)]}))
    geometry = tmp_path/'geometry.npz'
    np.savez_compressed(geometry, area=np.zeros((1024, 2, 2)))
    archive = tmp_path/'coarse.tar.gz'
    with tarfile.open(archive, 'w:gz') as tar:
        rows = []
        for i in range(1024):
            spectrum = [list(np.arange(10)*.005)] if i < 896 else [[0.]*10]
            rows.append(json.dumps({'candidate_index': i, 'spectrum': spectrum}))
        data = ('\n'.join(rows)+'\n').encode()
        info = tarfile.TarInfo('results/partial.jsonl'); info.size = len(data); tar.addfile(info, io.BytesIO(data))
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    out = tmp_path/'frozen'
    result = prepare(protocol, assignment, geometry, archive, out, protocol_sha256=sha(protocol),
                     assignment_sha256=sha(assignment), geometry_sha256=sha(geometry), coarse_sha256=sha(archive),
                     grid_field='area')
    assert result['status'] == 'frozen_geometry_only' and result['random'] == result['enriched'] == 512
    rows, images = load_cells(out/'roster.json', out/'geometry.npz')
    assert len(rows) == len(images) == 1024 and set(rows[0]) == {'cell', 'image_index', 'group'}

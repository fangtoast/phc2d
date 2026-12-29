import hashlib
import io
import json
import tarfile

import numpy as np

from phc2d.workflows.physics.probe_reference_inputs import prepare


def test_probe_input_uses_refined_extrema_and_pins_archive(tmp_path):
    source = tmp_path/'source.json'
    source.write_text(json.dumps({'rows': [{'cell': 1, 'band': 1, 'group': 'random', 'structure': {'sample_id': 'x'}}]}))
    archive = tmp_path/'reference.tar.gz'
    with tarfile.open(archive, 'w:gz') as tar:
        data = io.BytesIO(); np.savez_compressed(data, k=[[0, 0], [.1, .2]], w=[[1, 2], [1.5, 1.8]])
        info = tarfile.TarInfo('results/1/1_128.npz'); info.size = len(data.getvalue()); tar.addfile(info, io.BytesIO(data.getvalue()))
    out = tmp_path/'out'; sha = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert prepare(source, [archive], out, archive_sha256=[sha])['cases'] == 1
    row = json.loads((out/'roster.json').read_text())['rows'][0]
    assert row['lower_k'] == [.1, .2] and row['upper_k'] == [.1, .2]

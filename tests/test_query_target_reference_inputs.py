import hashlib
import io
import json
import tarfile

import pytest

from phc2d.workflows.physics.target_reference_inputs import prepare


def test_reference_is_built_only_after_matching_predictions_are_frozen(tmp_path):
    selection = tmp_path/'selection.json'
    selection.write_text(json.dumps({'complete': True, 'rows': [{'id': 0, 'pair': 4, 'group': 'random'}]}))
    structures = tmp_path/'structures.jsonl'
    structures.write_text(json.dumps({'sample_id': 'x'}) + '\n')
    archive = tmp_path/'coarse.tar.gz'
    with tarfile.open(archive, 'w:gz') as tar:
        data = json.dumps({'source_sha256': hashlib.sha256(structures.read_bytes()).hexdigest()}).encode()
        info = tarfile.TarInfo('results/manifest.json'); info.size = len(data); tar.addfile(info, io.BytesIO(data))
        data = (json.dumps({'candidate_index': 0, 'spectrum': [[1, 2, 3, 4, 5]]}) + '\n').encode()
        info = tarfile.TarInfo('results/partial.jsonl'); info.size = len(data); tar.addfile(info, io.BytesIO(data))
    model = tmp_path/'model'; model.mkdir()
    (model/'manifest.json').write_text(json.dumps({'stage': 'frozen_predictions', 'mpb_reference_loaded': False}))
    (model/'results.json').write_text(json.dumps({'completed': 1, 'expected': 1}))
    row = {'cell': 0, 'band': 4, 'group': 'random'}
    (model/'partial.jsonl').write_text(json.dumps(row) + '\n')
    kwargs = {'selection_sha256': hashlib.sha256(selection.read_bytes()).hexdigest(),
              'coarse_sha256': [hashlib.sha256(archive.read_bytes()).hexdigest()]}
    result = prepare(selection, [structures], [archive], [model], tmp_path/'reference', **kwargs)
    assert result['cases'] == 1 and len(result['prediction_sha256']) == 1
    row['band'] = 7
    (model/'partial.jsonl').write_text(json.dumps(row) + '\n')
    with pytest.raises(ValueError, match='identities'):
        prepare(selection, [structures], [archive], [model], tmp_path/'wrong', **kwargs)

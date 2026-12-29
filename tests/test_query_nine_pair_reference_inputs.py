import hashlib
import io
import json
import tarfile

import pytest

from phc2d.workflows.physics.nine_pair_reference_inputs import prepare


def test_nine_pair_references_wait_for_matching_frozen_predictions(tmp_path):
    roster, assignment = tmp_path/'roster.json', tmp_path/'assignment.json'
    roster.write_text(json.dumps({'rows': [{'cell': 0, 'group': 'random'}]}))
    assignment.write_text(json.dumps({'rows': [{'index': 0, 'stratum': 1}]}))
    structures = tmp_path/'structures.jsonl'; structures.write_text(json.dumps({'sample_id': 'x'})+'\n')
    archive = tmp_path/'coarse.tar.gz'
    with tarfile.open(archive, 'w:gz') as tar:
        for name, data in [('results/manifest.json', json.dumps({'source_sha256': hashlib.sha256(structures.read_bytes()).hexdigest()}).encode()),
                           ('results/partial.jsonl', (json.dumps({'candidate_index': 0, 'spectrum': [[1]*11]})+'\n').encode())]:
            info = tarfile.TarInfo(name); info.size = len(data); tar.addfile(info, io.BytesIO(data))
    prediction = tmp_path/'pred'; prediction.mkdir()
    (prediction/'manifest.json').write_text(json.dumps({'stage': 'frozen_predictions', 'mpb_reference_loaded': False}))
    (prediction/'results.json').write_text(json.dumps({'completed': 1, 'expected': 1}))
    (prediction/'partial.jsonl').write_text(json.dumps({'cell': 0, 'group': 'random'})+'\n')
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    kwargs = {'roster_sha256': sha(roster), 'assignment_sha256': sha(assignment), 'coarse_sha256': sha(archive)}
    result = prepare(roster, assignment, structures, archive, [prediction], tmp_path/'out', **kwargs)
    assert result['cases'] == 1
    (prediction/'partial.jsonl').write_text(json.dumps({'cell': 0, 'group': 'enriched'})+'\n')
    with pytest.raises(ValueError, match='incomplete frozen predictions'):
        prepare(roster, assignment, structures, archive, [prediction], tmp_path/'wrong', **kwargs)

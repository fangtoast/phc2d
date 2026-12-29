import json

import pytest

from phc2d.workflows.physics.same_k_reference_inputs import prepare


def test_same_k_inputs_keep_model_and_review_points(tmp_path):
    roster = tmp_path/'reference.json'
    roster.write_text(json.dumps({'rows': [{'cell': 1, 'band': 4, 'group': 'random', 'structure': {'sample_id': 'x'}}]}))
    model = tmp_path/'model'; model.mkdir()
    (model/'manifest.json').write_text(json.dumps({'stage': 'frozen_predictions', 'mpb_reference_loaded': False}))
    (model/'results.json').write_text(json.dumps({'completed': 1, 'expected': 1}))
    nomination = {'review_k': [[0, 0], [.1, 0]], 'predicted_lower_k': [0, 0], 'predicted_upper_k': [.2, 0]}
    row = {'cell': 1, 'band': 4, 'methods': {'grid_16': {'nomination': nomination}}}
    (model/'partial.jsonl').write_text(json.dumps(row)+'\n')
    out = tmp_path/'out'
    assert prepare(roster, [model], out)['cases'] == 1
    result = json.loads((out/'roster.json').read_text())['rows'][0]
    assert len(result['named_points']) == 2
    row['band'] = 7
    (model/'partial.jsonl').write_text(json.dumps(row)+'\n')
    with pytest.raises(ValueError, match='band differs'):
        prepare(roster, [model], tmp_path/'wrong')

import json

from phc2d.workflows.physics.frozen_roster_shards import shard_roster


def test_shards_are_disjoint_and_preflight_is_separate(tmp_path):
    path = tmp_path/'roster.json'
    rows = [{'cell': i, 'band': (i % 2)+4} for i in range(5)]
    path.write_text(json.dumps({'k_points': [[0, 0]], 'rows': rows}))
    out = tmp_path/'shards'
    result = shard_roster(path, out, shard_size=2)
    assert [s['cases'] for s in result['shards']] == [2, 2, 1]
    assert result['preflight']['cases'] == 2
    assert sum((json.loads((out/s['file']).read_text())['rows'] for s in result['shards']), []) == rows

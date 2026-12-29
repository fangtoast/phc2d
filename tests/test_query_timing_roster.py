import hashlib
import json

from phc2d.query.timing_roster import freeze


def test_timing_roster_is_paired_stratified_and_pinned(tmp_path):
    source = tmp_path/'source.json'
    rows = [{'cell': i, 'image_index': i, 'group': 'random' if i < 6 else 'enriched'} for i in range(12)]
    source.write_text(json.dumps({'geometry_sha256': 'abc', 'rows': rows}))
    out = tmp_path/'timing.json'
    manifest = freeze(source, out, source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), per_group=3)
    result = json.loads(out.read_text())
    assert [r['cell'] for r in result['rows']] == [0, 2, 5, 6, 8, 11]
    assert result['geometry_sha256'] == 'abc'
    assert manifest['before_independent_physical_scoring']

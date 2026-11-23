import json

import pytest

from phc2d.data.gap_development_coverage import coverage


def test_coverage_counts_unique_groups_and_excludes_uncertain_edges(tmp_path):
    rows = [{'mask_key': str(i), 'group': 'same', 'valid_pairs': [3],
             'lower': .4, 'upper': .5, 'uncertainty': .01} for i in range(2)]
    manifest = tmp_path / 'manifest.json'
    manifest.write_text(json.dumps({'structures': 2, 'records': rows}))
    report = coverage(manifest, [(3, .45), (3, .405)])
    assert report['targets'][0]['reliable_frequency_structures'] == 2
    assert report['targets'][0]['reliable_frequency_groups'] == 1
    assert report['targets'][1]['reliable_frequency_structures'] == 0
    rows[1]['mask_key'] = '0'
    manifest.write_text(json.dumps({'structures': 2, 'records': rows}))
    with pytest.raises(ValueError, match='duplicated'):
        coverage(manifest, [(3, .45)])

import json

import pytest

from phc2d.query.nine_pair_timing_summary import summarize


def test_summary_requires_paired_roster_and_keeps_acceptance_pending(tmp_path):
    directories = []
    for seed in range(3):
        directory = tmp_path/str(seed)
        directory.mkdir()
        (directory/'manifest.json').write_text(json.dumps({'stage': 'timing', 'seed': seed,
            'roster_sha256': 'same', 'protocol_sha256': 'locked', 'gpu': 'gpu'}))
        (directory/'results.json').write_text(json.dumps({'completed': 2, 'expected': 2}))
        (directory/'timings.json').write_text(json.dumps({'warmups': 20, 'repeats': 2, 'rows': [
            {'cell': 1, 'group': 'random', 'seconds': {'guided_review': [1, 1], 'full_eigen': [4, 4]}},
            {'cell': 2, 'group': 'enriched', 'seconds': {'guided_review': [2, 2], 'full_eigen': [4, 4]}}]}))
        directories.append(directory)
    result = summarize(directories, tmp_path/'summary.json')
    assert result['per_seed_and_stratum'][0]['ratio_to_full_eigen']['guided_review'] == .25
    assert result['paired_speed_comparisons']['random']['guided_review']['median_speedup'] == 4
    assert result['status'] == 'paired_timing_evidence_only'
    manifest = json.loads((directories[1]/'manifest.json').read_text())
    manifest['roster_sha256'] = 'different'
    (directories[1]/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        summarize(directories, tmp_path/'other.json')

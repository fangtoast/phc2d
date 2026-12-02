"""Equal candidate budgets for certified retrieval and periodic deformation."""

import json

import numpy as np
import pytest
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.inverse.generative.retrieval_baselines import freeze, retrieval_roster
from phc2d.workflows.inverse.conditional_generation.verified_replay import freeze_retrieval, merge_pools


def test_retrieval_uses_development_and_warps_each_frozen_parent(tmp_path, monkeypatch):
    data = tmp_path / 'data'
    data.mkdir()
    (data / 'geometry.npz').write_bytes(b'identity')
    masks = np.zeros((3, 8, 8), dtype=np.uint8)
    masks[0, 1:4, 1:4] = 1
    masks[1, 3:6, 3:6] = 1
    masks[2, 1:7, 1:7] = 1
    records = [dict(split='development', valid_pairs=[1], lower_band=1, lower=.1, upper=.3, uncertainty=.001),
               dict(split='development', valid_pairs=[1], lower_band=1, lower=.15, upper=.25, uncertainty=.001),
               dict(split='test', valid_pairs=[1], lower_band=1, lower=.19, upper=.21, uncertainty=.001)]
    monkeypatch.setattr('phc2d.inverse.generative.retrieval_baselines.load_geometry', lambda *_a, **_kw: (masks, records))
    kwargs = dict(source_manifest_sha256='manifest', geometry_sha256=file_sha256(data / 'geometry.npz'),
                  lower_band=1, frequency=.2, count=2, seed=7)
    result = freeze(data, tmp_path / 'first', **kwargs)
    freeze(data, tmp_path / 'second', **kwargs)
    assert [row['record_index'] for row in result['parents']] == [0, 1]
    with np.load(tmp_path / 'first/retrieval.npz') as retrieval, np.load(tmp_path / 'first/retrieval_warp.npz') as warped:
        np.testing.assert_array_equal(retrieval['binary_mask'], masks[:2])
        assert warped['binary_mask'].shape == (2, 8, 8)
    assert json.loads((tmp_path / 'first/manifest.json').read_text())['parents'] == json.loads(
        (tmp_path / 'second/manifest.json').read_text())['parents']
    config = tmp_path / 'config.yaml'
    config.write_text(yaml.safe_dump({'dataset_manifest_sha256': 'manifest', 'geometry_sha256': kwargs['geometry_sha256'],
                                    'evaluation': {'conditions': [{'lower_band': 1, 'frequency': .2}],
                                                      'main_requests': [{'lower_band': 1, 'frequency': .2}],
                                                      'reserved_requests': [{'lower_band': 1, 'frequency': .22}]}}))
    freeze_retrieval(tmp_path / 'first', config, tmp_path / 'base', method='retrieval', shards=1)
    freeze_retrieval(tmp_path / 'first', config, tmp_path / 'warp', method='retrieval_warp', shards=1)
    merged = merge_pools([tmp_path / 'base/pool', tmp_path / 'warp/pool'], tmp_path / 'merged', shards=1)
    assert merged['occurrences'] == 4 and 1 <= merged['unique_masks'] <= 4
    assert json.loads((tmp_path / 'merged/pool/manifest.json').read_text())['targets'] == [{'lower_band': 1, 'frequency': .2}]
    freeze_retrieval(tmp_path / 'first', config, tmp_path / 'all', method='retrieval', shards=1, request_set='all')
    assert len(json.loads((tmp_path / 'all/pool/manifest.json').read_text())['targets']) == 2
    freeze_retrieval(tmp_path / 'first', config, tmp_path / 'main', method='retrieval', shards=1, request_set='main')
    assert json.loads((tmp_path / 'main/pool/manifest.json').read_text())['targets'] == [{'lower_band': 1, 'frequency': .2}]
    with pytest.raises(ValueError, match='outside frozen targets'):
        freeze_retrieval(tmp_path / 'first', config, tmp_path / 'reserved', method='retrieval', shards=1, request_set='reserved')


def test_expanded_roster_preserves_first_stage_warp_seeds():
    a = {'lower_band': 3, 'frequency': .44}
    b = {'lower_band': 4, 'frequency': .54}
    c = {'lower_band': 1, 'frequency': .29}
    d = {'lower_band': 3, 'frequency': .46}
    config = {'evaluation': {'conditions': [a, b], 'main_requests': [c, a, b], 'reserved_requests': [d]}}
    first, all_rows = retrieval_roster(config, 'first'), retrieval_roster(config, 'all')
    main_rows = retrieval_roster(config, 'main')
    assert [x['condition'] for x in main_rows] == [c, a, b]
    assert [x['seed'] for x in first] == [20262451, 20262452]
    assert {(x['condition']['lower_band'], x['condition']['frequency']): x['seed'] for x in all_rows} == {
        (1, .29): 20262453, (3, .44): 20262451, (4, .54): 20262452, (3, .46): 20262454}
    config['evaluation']['reserved_requests'].append(a)
    with pytest.raises(ValueError, match='duplicate'):
        retrieval_roster(config, 'all')

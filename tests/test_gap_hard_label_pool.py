import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_hard_label_pool
from phc2d.workflows.data.gap_acquisition.pools import build_hard_label_pool as build


def test_pool_partitions_mother_groups_and_rejects_duplicate_labels(tmp_path):
    assert gap_hard_label_pool.build is build
    pool = tmp_path / 'source'
    pool.mkdir()
    rows = [{'proposal': 'periodic_warp', 'source': 'F', 'source_row': i // 2} for i in range(20)]
    np.savez(pool / 'candidates.npz', binary_mask=np.zeros((20, 4, 4), dtype=np.uint8))
    (pool / 'manifest.json').write_text(json.dumps({'candidates': rows,
        'candidate_sha256': file_sha256(pool / 'candidates.npz')}))
    results = tmp_path / 'results.json'
    results.write_text(json.dumps({'computed': 20, 'physical_unique': 20, 'candidate_results': {
        str(i): {'status': 'computed', 'lower': [.2, .3], 'upper': [.25, .35]} for i in range(20)}}))
    report = build(pool, [results], tmp_path / 'out', seed=11)
    with np.load(tmp_path / 'out/pool.npz') as data:
        for group in set(data['group']):
            assert len(set(data['split'][data['group'] == group])) == 1
    assert sum(report['counts'].values()) == 20
    with pytest.raises(ValueError, match='duplicated'):
        build(pool, [results, results], tmp_path / 'bad', seed=11)

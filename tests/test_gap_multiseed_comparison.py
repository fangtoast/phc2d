import json

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_multiseed_comparison import compare, prepare
from phc2d.workflows.data.gap_acquisition.analysis import compare_multiseed, prepare_multiseed


def test_repeated_seeds_only_query_missing_physics(tmp_path):
    pool, baseline = tmp_path / "pool", tmp_path / "baseline"
    pool.mkdir()
    (baseline / "selection").mkdir(parents=True)
    np.savez(pool / "candidates.npz", binary_mask=np.zeros((70, 2, 2), dtype=np.uint8))
    pool_hash = file_sha256(pool / "candidates.npz")
    rows = [{"proposal": "independent_periodic_field", "seed": i} for i in range(70)]
    (pool / "manifest.json").write_text(json.dumps({"candidate_sha256": pool_hash, "candidates": rows}))
    (baseline / "selection/selection.json").write_text(json.dumps({
        "pool_sha256": pool_hash, "checkpoint_sha256": ["checkpoint"]}))
    case = {"status": "computed", "lower": [0., 0., .45], "upper": [0., 0., .50]}
    (baseline / "results.json").write_text(json.dumps({"computed": 10, "physical_unique": 10,
                                                        "candidate_results": {str(i): case for i in range(10)}}))
    selection = tmp_path / "new_selection.json"
    selection.write_text(json.dumps({"pool_sha256": pool_hash, "checkpoint_sha256": ["checkpoint"],
        "selection_seed": 42, "random": list(range(64)), "target": list(range(6, 70)),
        "union_pool_indices": list(range(70))}))
    query = tmp_path / "run/query"
    result = prepare(pool, baseline, [selection], query)
    assert result["union_pool_indices"] == list(range(10, 70))
    (query.parent / "new_physics.json").write_text(json.dumps({"physical_unique": 60, "computed": 60,
        "candidate_results": {str(i): case for i in range(10, 70)}}))
    compared = compare(pool, baseline, [selection], query, tmp_path / "summary.json")
    assert compared["seeds"][0]["arms"]["random"]["hits"]["0.46"]["count"] == 64
    assert compared["seeds"][0]["arms"]["target"]["hits"]["0.49"]["count"] == 64


def test_legacy_exports_use_canonical_owners():
    assert compare is compare_multiseed
    assert prepare is prepare_multiseed

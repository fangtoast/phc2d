import json

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_search_pool import build, independent_periodic_field
from phc2d.data.periodic_geometry import independent_periodic_field as canonical_independent_periodic_field
from phc2d.workflows.data.gap_acquisition.pools import build_search_pool


def test_legacy_exports_use_canonical_workflow():
    assert build is build_search_pool
    assert independent_periodic_field is canonical_independent_periodic_field


def test_pool_tracks_parents_and_excludes_validation(tmp_path):
    rng = np.random.default_rng(4)
    previous = tmp_path / "previous/inputs"
    previous.mkdir(parents=True)
    masks = rng.integers(0, 2, (3, 32, 32), dtype=np.uint8)
    np.savez(previous / "candidates.npz", binary_mask=masks)
    rows = [{"index": i, "proposal": "periodic_offset", "source": "F50", "source_row": i,
             "parent_mask_key": str(i)} for i in range(3)]
    (previous / "manifest.json").write_text(json.dumps({
        "candidate_sha256": file_sha256(previous / "candidates.npz"), "candidates": rows}))
    validation = tmp_path / "validation"
    validation.mkdir()
    np.savez(validation / "pool.npz", source=["F50"], source_row=[1], split=["validation"])
    (validation / "manifest.json").write_text(json.dumps({"pool_sha256": file_sha256(validation / "pool.npz")}))
    result = build(previous.parent, validation, tmp_path / "pool", variants_per_parent=2, total=12)
    assert len(result["candidates"]) == 12
    assert {r["source_row"] for r in result["candidates"] if r["proposal"] == "periodic_warp"} == {0, 2}
    assert len({r["mask_key"] for r in result["candidates"]}) == 12

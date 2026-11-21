import json

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_followup_candidates import create


def test_followup_excludes_validation_parents_and_records_lineage(tmp_path):
    rng = np.random.default_rng(8)
    previous = tmp_path / "previous"
    (previous / "inputs").mkdir(parents=True)
    masks = rng.integers(0, 2, (3, 32, 32), dtype=np.uint8)
    np.savez(previous / "inputs/candidates.npz", binary_mask=masks)
    rows = [{"index": i, "proposal": "periodic_offset", "source": "F50", "source_row": i,
             "parent_mask_key": str(i)} for i in range(3)]
    (previous / "inputs/manifest.json").write_text(json.dumps({
        "candidate_sha256": file_sha256(previous / "inputs/candidates.npz"), "candidates": rows}))
    validation = tmp_path / "validation"
    validation.mkdir()
    np.savez(validation / "pool.npz", source=["F50"], source_row=[1], split=["validation"])
    (validation / "manifest.json").write_text(json.dumps({"pool_sha256": file_sha256(validation / "pool.npz")}))
    result = create(previous, validation, tmp_path / "out")
    assert len(result["candidates"]) == 4
    assert {row["source_row"] for row in result["candidates"]} == {0, 2}
    assert len({row["mask_key"] for row in result["candidates"]}) == 4

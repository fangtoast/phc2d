import json

import h5py
import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_dataset_materialize
from phc2d.workflows.data.gap_dataset.materialization import materialize


def _fixture(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    records, assignments = [], []
    with h5py.File(source / "positive.h5", "w") as h:
        for i, split in enumerate(("development", "validation")):
            mask = np.zeros((4, 4), dtype=np.uint8)
            mask[i, i] = 1
            row = {"mask_key": hash_raster_content(mask, material_kind="binary"),
                   "split": split, "group": f"parent:{i}", "lower_band": 1,
                   "valid_pairs": [1], "lower": .2, "upper": .4, "uncertainty": .01}
            group = h.create_group(f"sample_{i:06d}")
            group["binary_mask"] = mask
            group["k_points"] = np.zeros((2, 2))
            group["bands"] = np.ones((2, 2))
            group.attrs["record_json"] = json.dumps(row)
            records.append(row)
            assignments.append({"mask_key": row["mask_key"], "split": split,
                                "group": row["group"], "lower_band": 1,
                                "reserved_frequency": .3})
    manifest = {"records": records, "positive_h5_sha256": file_sha256(source / "positive.h5")}
    (source / "manifest.json").write_text(json.dumps(manifest))
    target = {"lower_band": 1, "frequency": .3, "minimum": 1, "reserved": 1, "deficit": 0}
    summary = {"quota_per_pair": 1, "counts": [1], "complete": True, "targets": [target]}
    selection = {"source_manifest_sha256": file_sha256(source / "manifest.json"),
                 "complete": True, "assignment": assignments,
                 "splits": {"development": summary, "validation": summary}}
    allocation = tmp_path / "allocation.json"
    allocation.write_text(json.dumps(selection))
    return source, allocation, selection


def test_materialize_preserves_data_and_allocation(tmp_path):
    assert gap_dataset_materialize.materialize is materialize
    source, allocation, _ = _fixture(tmp_path)
    output = tmp_path / "out"
    result = materialize(source, allocation, output)
    assert result["structures"] == 2
    assert [row["split"] for row in result["records"]] == ["development", "validation"]
    assert result["allocation_sha256"] == file_sha256(allocation)
    with h5py.File(output / "positive.h5") as h:
        assert len(h) == 2
        assert json.loads(h["sample_000001"].attrs["allocation_json"])["split"] == "validation"
        assert h["sample_000001/bands"].shape == (2, 2)


@pytest.mark.parametrize("change", ["duplicate", "split", "frequency", "count", "source_hash"])
def test_materialize_rejects_invalid_allocation(tmp_path, change):
    source, allocation, selection = _fixture(tmp_path)
    if change == "duplicate":
        selection["assignment"][1] = selection["assignment"][0]
    elif change == "split":
        selection["assignment"][0]["split"] = "validation"
    elif change == "frequency":
        selection["assignment"][0]["reserved_frequency"] = .4
    elif change == "count":
        selection["splits"]["development"]["quota_per_pair"] = 2
    else:
        selection["source_manifest_sha256"] = "wrong"
    allocation.write_text(json.dumps(selection))
    with pytest.raises(ValueError):
        materialize(source, allocation, tmp_path / "out")
    assert not (tmp_path / "out").exists()

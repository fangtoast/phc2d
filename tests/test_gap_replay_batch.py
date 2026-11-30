import json

import h5py
import numpy as np
import pytest

from phc2d.data import gap_replay_batch
from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.data.gap_replay.batch import collect, main, prepare


def test_legacy_replay_batch_exports_canonical_entrypoints():
    assert gap_replay_batch.collect is collect
    assert gap_replay_batch.main is main
    assert gap_replay_batch.prepare is prepare


def test_prepare_and_collect_check_frozen_identity(tmp_path):
    mask = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    path = tmp_path / "source.h5"
    with h5py.File(path, "w") as h:
        group = h.create_group("sources/example")
        group["source_row"] = [5]
        group["sample_id"] = [b"sample"]
        group["material_grid"] = [mask]
    shortlist = tmp_path / "shortlist.csv"
    shortlist.write_text(
        "role,lower_band,source,source_row,inventory_row,sample_id,mask_key,inventory_sha256\n"
        f"existing_mask_dense_replay_candidate,7,example,5,0,sample,"
        f"{hash_raster_content(mask, material_kind='binary')},{file_sha256(path)}\n")
    inputs = tmp_path / "inputs"
    manifest = prepare(path, shortlist, inputs, lower_band=7)
    assert len(manifest["candidates"]) == 1
    np.testing.assert_array_equal(np.load(inputs / "candidate_0000.npy"), mask)
    folder = tmp_path / "results/candidate_0000"
    folder.mkdir(parents=True)
    identity = {"mask_sha256": manifest["candidates"][0]["mask_sha256"], "lower_band": 7,
                "frequency": .57, "grid_sides": [9, 17, 25, 33], "base_resolution": 128,
                "resolution_levels": [160, 192], "fine_sampling_gate": True}
    (folder / "identity.json").write_text(json.dumps(identity))
    result = {"numerical_gate": True, "target_hit": True, "sampling_error": .0001,
              "resolution_error": .0001, "sampled_grids_and_refinement": [{"lower_edge_frequency": .56}]}
    (folder / "refinement.json").write_text(json.dumps(result))
    report = collect(inputs, tmp_path / "results", tmp_path / "summary.json", frequency=.57)
    assert (report["completed"], report["target_hits"]) == (1, 1)
    identity["mask_sha256"] = "incorrect"
    (folder / "identity.json").write_text(json.dumps(identity))
    with pytest.raises(ValueError, match="identity mismatch"):
        collect(inputs, tmp_path / "results", tmp_path / "summary.json", frequency=.57)

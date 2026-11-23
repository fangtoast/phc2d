import csv
import json

import h5py
import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_candidate_batch import make_candidates


def test_candidates_are_distinct_and_reproducible(tmp_path):
    rng = np.random.default_rng(17)
    source = tmp_path / "source.h5"
    masks = (rng.random((20, 32, 32)) > .5).astype("uint8")
    with h5py.File(source, "w") as h:
        g = h.create_group("sources/F50")
        g["material_grid"] = masks
        g["source_row"] = np.arange(len(masks))
    csv_file = tmp_path / "selection.csv"
    columns = ["role", "source", "source_row", "inventory_row", "lower_81", "upper_81",
               "inventory_sha256", "mask_key"]
    with csv_file.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for i, mask in enumerate(masks):
            writer.writerow({"role": "open_gap_parent_candidate", "source": "F50",
                             "source_row": i, "inventory_row": i, "lower_81": .44,
                             "upper_81": .51, "inventory_sha256": file_sha256(source),
                             "mask_key": hash_raster_content(mask, material_kind="binary")})
    a = make_candidates(source, csv_file, tmp_path / "a")
    b = make_candidates(source, csv_file, tmp_path / "b")
    assert len(a["candidates"]) == 32
    assert len({row["mask_key"] for row in a["candidates"]}) == 32
    assert sum(row["proposal"] == "periodic_offset" for row in a["candidates"]) == 16
    assert len({(row["source"], row["source_row"]) for row in a["candidates"][:16]}) == 16
    with np.load(tmp_path / "a/candidates.npz") as left, np.load(tmp_path / "b/candidates.npz") as right:
        np.testing.assert_array_equal(left["binary_mask"], right["binary_mask"])
    assert json.loads((tmp_path / "a/manifest.json").read_text())["seed"] == 20261121

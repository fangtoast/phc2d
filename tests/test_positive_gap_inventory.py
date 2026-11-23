"""Regression tests for positive-only extraction and condition coverage."""
import csv
import json

import numpy as np
import pytest

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.positive_gap_inventory import build_inventory

h5py = pytest.importorskip("h5py")


def _source(path):
    points, _ = build_full_bz_grid(3)
    bands = np.broadcast_to([0.25, 0.5, 0.5], (3, len(points), 3)).copy()
    bands[2, 0, 0] = 0.5
    with h5py.File(path, "w") as data:
        data.attrs["metadata_json"] = json.dumps({"solver": {"backend": "mpb"}})
        data["Wh"] = bands
        data["k_points"] = points
        data["idx_train"] = [0, 2]
        data["idx_val"] = np.array([], dtype=int)
        data["idx_test"] = [1]
        data["material_kind"] = [b"binary"] * 3
        data["sample_id"] = [b"a", b"b", b"c"]
        specs = [{"sample_id": i, "generator_family": "circles", "parameters": {"r": 0.3}}
                 for i in range(3)]
        data["structure_json"] = [json.dumps(record).encode() for record in specs]
        data["material_weight_grid_2"] = np.ones((3, 2, 2))
    return {"sources": {"old": str(path)}, "frequency_step": 0.125, "solver": {"backend": "mpb"},
            "grid_side": 3, "bands": 3, "raster_side": 2}


def test_positive_only_and_strict_continuous_coverage(tmp_path):
    spec = _source(tmp_path / "source.h5")
    archive = tmp_path / "archive"
    archive.mkdir()
    # A denser replay closes one gap. Only the other hard-pixel cell belongs
    # in the supplement, with its original archive index and tighter bounds.
    points, _ = build_full_bz_grid(3)
    bands = np.broadcast_to([0.25, 0.5, 0.5], (3, len(points), 3)).copy()
    np.savez(archive / "geometry.npz", bands=bands, original_index=[1, 2, 0],
             k_points=points, binary_mask=np.ones((3, 2, 2)), split=["val", "train", "test"],
             gap_lower=[[0.25, 0.5], [0.375, 0.5], [0.5, 0.5]],
             gap_upper=[[0.5, 0.5]] * 3)
    rows = [{"sample_id": str(i), "label_origin": origin} for i, origin in enumerate(
        ["64x64 hard pixel MPB", "analytic geometry MPB", "64x64 hard pixel MPB"])]
    (archive / "manifest.json").write_text(json.dumps({"rows": rows}))
    spec["hard_pixel_archive"] = str(archive)
    output = tmp_path / "out"
    audit = build_inventory(spec, output)
    assert audit["source_library"]["distinct_keys"] == 1
    with h5py.File(output / "positive_gaps.h5") as data:
        group = data["sources/old"]
        np.testing.assert_equal(group["source_row"][:], [0, 1])
        np.testing.assert_equal(group["source_split"][:], [b"train", b"test"])
        np.testing.assert_equal(data["hard_pixel_supplement/source_row"][:], [1])
        np.testing.assert_equal(data["hard_pixel_supplement/lower"][:], [[0.375, 0.5]])
    with (output / "coverage.csv").open() as stream:
        rows = [r for r in csv.DictReader(stream) if int(r["lower_band"]) == 1]
    with (output / "positive_intervals.csv").open() as stream:
        intervals = list(csv.DictReader(stream))
    assert len(intervals) == 3
    assert float(intervals[0]["relative_width"]) == pytest.approx(2 / 3)
    assert [(r["records"], r["distinct_keys"], r["original_train_distinct_keys"])
            for r in rows if float(r["target_frequency"]) in (.25, .375, .5)] == [
                ("0", "0", "0"), ("2", "1", "1"), ("0", "0", "0")]
    with pytest.raises(FileExistsError):
        build_inventory(spec, output)


def test_incompatible_source_aborts_without_publishing(tmp_path):
    spec = _source(tmp_path / "source.h5")
    spec["solver"]["polarization"] = "TE"
    with pytest.raises(ValueError, match="incompatible"):
        build_inventory(spec, tmp_path / "out")
    assert not (tmp_path / "out").exists()

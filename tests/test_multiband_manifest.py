"""Tests for periodic deduplication and parameter-block split isolation.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import json

import numpy as np
import pytest

from phc2d.data.multiband_manifest import audit_isolation, build_manifest, isolate_by_pixel_fraction
from phc2d.data.multiband_sparse import aligned_hamming


def test_manifest_deduplicates_periodic_images_and_isolates_blocks(tmp_path):
    h5py = pytest.importorskip("h5py")
    source = tmp_path / "source.h5"
    rng = np.random.default_rng(3)
    masks = rng.integers(0, 2, (80, 8, 8), dtype=np.uint8)
    masks[1] = np.roll(np.rot90(masks[0]), (2, 3), axis=(0, 1))
    specs = [json.dumps({"parameters": {"shape": "family" + str(i),
                                       "air_fraction": .2}}) for i in range(len(masks))]
    with h5py.File(source, "w") as f:
        f["k_points"] = np.array([[0., 0.], [.1, .1]])
        f["Wh"] = np.tile(np.array([[[.1, .3, .5], [.2, .31, .51]]]), (len(masks), 1, 1))
        f["material_area_fraction_grid_64"] = masks
        f["structure_json"] = np.asarray(specs, dtype=h5py.string_dtype())
        f["sample_id"] = np.asarray([str(i) for i in range(len(masks))], dtype=h5py.string_dtype())
    out = tmp_path / "prepared"
    result = build_manifest([source], out, seed=4)
    assert result["input"] == 80 and result["unique"] == 79
    manifest = json.loads((out / "manifest.json").read_text())
    rows = manifest["rows"]
    assert rows[1]["duplicate"] and rows[0]["split"] == rows[1]["split"]
    groups = {}
    for row in rows:
        groups.setdefault(tuple(row["parameter_block"]), set()).add(row["split"])
    assert all(len(split) == 1 for split in groups.values())
    with np.load(out / "geometry.npz") as data:
        assert len(data["binary_mask"]) == 79
        assert set(data["split"]) == {"train", "val", "test"}
    with pytest.raises(FileExistsError):
        build_manifest([source], out, seed=4)


def test_fraction_guard_prevents_cross_split_near_matches(tmp_path):
    rng = np.random.default_rng(51)
    masks = np.array([rng.random((16, 16)) < p for p in np.linspace(.1, .9, 36)],
                     dtype=np.uint8)
    rows = [{"family": "shape", "source": 0, "split": "train"} for _ in masks]
    base = tmp_path / "base"
    base.mkdir()
    np.savez(base / "geometry.npz", binary_mask=masks, bands=np.zeros((36, 2, 2)),
             split=np.array(["train"] * 36), original_index=np.arange(36),
             k_points=np.zeros((2, 2)))
    (base / "manifest.json").write_text(json.dumps({"rows": rows}))
    out = tmp_path / "isolated"
    result = isolate_by_pixel_fraction(base, out)
    assert all(result["split_counts"][s] > 0 for s in ("train", "val", "test"))
    with np.load(out / "geometry.npz") as data:
        x, split = data["binary_mask"], data["split"]
        for i in range(len(x)):
            for j in range(i):
                if split[i] != split[j]:
                    assert aligned_hamming(x[i], x[j]) >= .005
    assert audit_isolation(out, tmp_path / "audit.json")["passed"]

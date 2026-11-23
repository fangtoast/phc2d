"""Geometry pilot reconstruction and leakage tests.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import json

import numpy as np
import pytest

from phc2d.data.full_cell_spec import FullCellStructureSpec
from phc2d.data.generative_geometry import _fingerprint, generate_pilot_dataset, inspect_pilot_dataset


def test_geometry_dataset_reconstructs_and_keeps_groups_together(tmp_path):
    output = tmp_path / "geometry.npz"
    summary = generate_pilot_dataset(output, seed=5, bases_per_family=10, views_per_base=2)
    assert summary["count"] == 60
    with np.load(output, allow_pickle=False) as data:
        assert data["binary_mask"].shape == (60, 64, 64)
        for index in range(len(data["sample_id"])):
            spec = FullCellStructureSpec.from_mapping(json.loads(str(data["structure_json"][index])))
            np.testing.assert_array_equal(spec.rasterize((64, 64)), data["binary_mask"][index])
            same_base = data["base_id"] == data["base_id"][index]
            assert len(set(data["split"][same_base])) == 1
        for key in ("base_id", "base_fingerprint"):
            groups = [set(data[key][data[f"idx_{split}"]]) for split in ("train", "val", "test")]
            assert not (groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2])
    with pytest.raises(FileExistsError):
        generate_pilot_dataset(output, bases_per_family=10, views_per_base=2)


def test_geometry_dataset_is_deterministic(tmp_path):
    first = tmp_path / "first.npz"
    second = tmp_path / "second.npz"
    generate_pilot_dataset(first, seed=19, bases_per_family=10, views_per_base=1)
    generate_pilot_dataset(second, seed=19, bases_per_family=10, views_per_base=1)
    with np.load(first, allow_pickle=False) as left, np.load(second, allow_pickle=False) as right:
        for name in left.files:
            np.testing.assert_array_equal(left[name], right[name])


def test_derived_metadata_matches_source_masks(tmp_path):
    source = tmp_path / "geometry.npz"
    generate_pilot_dataset(source, seed=7, bases_per_family=10, views_per_base=1)
    report = inspect_pilot_dataset(source, tmp_path / "audit")
    with np.load(source, allow_pickle=False) as data, np.load(
        tmp_path / "audit" / "geometry_derived.npz", allow_pickle=False
    ) as derived:
        np.testing.assert_array_equal(derived["sample_id"], data["sample_id"])
        np.testing.assert_allclose(derived["epsilon_grid"], 1 + 7.9 * data["binary_mask"])
        np.testing.assert_allclose(derived["fill_fraction"], data["binary_mask"].mean(axis=(1, 2)))
        assert str(derived["source_sha256"]) == report["source_sha256"]
    assert (tmp_path / "audit" / "geometry_gallery.png").exists()


def test_fingerprint_handles_translation_and_square_symmetry():
    mask = np.random.default_rng(42).integers(0, 2, (64, 64), dtype=np.uint8)
    assert _fingerprint(mask) == _fingerprint(np.roll(mask, (3, 5), axis=(0, 1)))
    assert _fingerprint(mask) == _fingerprint(np.rot90(mask))
    assert _fingerprint(mask) == _fingerprint(np.fliplr(mask))

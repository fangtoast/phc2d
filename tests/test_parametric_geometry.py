"""Tests for the fabrication-oriented INV-GEN-001 geometry contract."""

from __future__ import annotations

import json

import numpy as np
import pytest

from phc2d.data.full_cell_spec import FullCellStructureSpec
from phc2d.data.parametric_geometry import (
    PARAMETRIC_FAMILIES,
    build_parametric_hole_spec,
    generate_parametric_dataset,
    perturb_parametric_structure,
    sample_parametric_structure,
)


@pytest.mark.parametrize("family", PARAMETRIC_FAMILIES)
def test_parametric_families_rasterize_and_roundtrip(family):
    spec = sample_parametric_structure(
        f"sample_{family}", family=family, rng=np.random.default_rng(12)
    )
    raster = spec.rasterize((64, 64))
    assert raster.shape == (64, 64)
    assert set(np.unique(raster)).issubset({0.0, 1.0})
    restored = FullCellStructureSpec.from_mapping(json.loads(json.dumps(spec.to_mapping())))
    np.testing.assert_array_equal(restored.rasterize((64, 64)), raster)
    assert restored.metadata["prior_layer"] == "D1"


def test_double_hole_clearance_is_enforced():
    with pytest.raises(ValueError, match="minimum wall"):
        build_parametric_hole_spec(
            "too_close",
            family="double_circle",
            holes=[
                {"shape": "circle", "air_fraction": 0.08, "center_x": 0.0, "center_y": 0.0},
                {"shape": "circle", "air_fraction": 0.08, "center_x": 0.05, "center_y": 0.0},
            ],
        )


def test_d2_perturbation_preserves_family_and_records_parent():
    spec = sample_parametric_structure(
        "nominal", family="ellipse_circle_double", rng=np.random.default_rng(8)
    )
    perturbed = perturb_parametric_structure(
        spec, perturbation="dilation", magnitude=0.01
    )
    assert perturbed.metadata["prior_layer"] == "D2"
    assert perturbed.metadata["parent_sample_id"] == "nominal"
    assert perturbed.metadata["perturbation"] == "dilation"
    assert perturbed.rasterize((64, 64)).shape == (64, 64)


def test_parametric_dataset_is_grouped_and_reproducible(tmp_path):
    first = tmp_path / "first.npz"
    second = tmp_path / "second.npz"
    kwargs = dict(seed=3, bases_per_family=2, views_per_base=1,
                  families=("single_circle", "double_circle"))
    generate_parametric_dataset(first, **kwargs)
    generate_parametric_dataset(second, **kwargs)
    with np.load(first, allow_pickle=False) as left, np.load(second, allow_pickle=False) as right:
        for name in left.files:
            np.testing.assert_array_equal(left[name], right[name])
        assert set(left["prior_layer"]) == {"D1", "D2"}
        assert len(set(left["base_id"])) == 4

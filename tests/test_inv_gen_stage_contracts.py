"""Contract tests for INV-GEN-001 C01 geometry and C03 MPB protocols.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import yaml

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.forward.full_cell_metrics import enumerate_adjacent_gaps


ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_CONFIG = ROOT / "configs/research/generative_inverse/geometry_pilot.yaml"
MPB_CONFIG = ROOT / "configs/research/generative_inverse/mpb_protocol.yaml"
LEGACY_KPATH = ROOT / "data/metadata/paper_like_square_lattice_gxm_kpath_v1.json"
FULL_CELL = ROOT / "data/full_cell_binary_bz9_10000_xingyi_v1.h5"


def test_geometry_pilot_has_explicit_candidate_roles() -> None:
    config = yaml.safe_load(GEOMETRY_CONFIG.read_text(encoding="utf-8"))
    families = {row["family_id"]: row for row in config["families"]}

    assert set(families) == {
        "single_circle",
        "single_ellipse",
        "mirror_double_hole",
        "periodic_sdf_reference",
    }
    assert families["periodic_sdf_reference"]["status"] == "reference_only_pending_pilot"
    assert config["experiment"]["random_fourier_primary_source"] is False


def test_mpb_protocol_distinguishes_full_bz_from_legacy_path() -> None:
    config = yaml.safe_load(MPB_CONFIG.read_text(encoding="utf-8"))
    legacy = json.loads(LEGACY_KPATH.read_text(encoding="utf-8"))

    assert config["k_protocol"]["training_candidate_count"] == 81
    assert config["k_protocol"]["legacy_path_count"] == 31
    assert legacy["Nk"] == 31
    assert legacy["metadata"]["verification_status"] == "candidate_unverified"
    assert config["k_protocol"]["legacy_merge_policy"].startswith("forbidden")


def test_existing_full_cell_data_matches_mp_b_protocol() -> None:
    h5py = pytest.importorskip("h5py")
    with h5py.File(FULL_CELL, "r") as handle:
        assert handle["Wh"].shape[1:] == (81, 10)
        assert handle["k_points"].shape == (81, 2)
        metadata = json.loads(handle.attrs["metadata_json"])

    assert metadata["k_grid"]["n_side"] == 9
    assert metadata["solver"]["polarization"] == "TE"
    assert metadata["solver"]["num_bands"] == 10
    assert metadata["solver"]["band_guard_count"] == 4
    assert metadata["solver"]["resolution"] == 64

    points, indices = build_full_bz_grid(9)
    assert points.shape == (81, 2)
    assert indices.shape == (81, 2)
    assert np.unique(points, axis=0).shape[0] == 81


def test_gap_definition_reuses_full_bz_adjacent_band_metrics() -> None:
    spectrum = np.asarray(
        [
            [0.10, 0.20, 0.40, 0.55, 0.80],
            [0.12, 0.19, 0.42, 0.54, 0.81],
            [0.11, 0.21, 0.41, 0.56, 0.79],
        ],
        dtype=np.float64,
    )
    gaps = enumerate_adjacent_gaps(
        spectrum,
        lower_band_min_one_based=4,
        lower_band_max_one_based=4,
    )

    assert len(gaps) == 1
    gap = gaps[0]
    assert gap.lower_band_one_based == 4
    assert gap.upper_band_one_based == 5
    assert gap.lower_edge_frequency == 0.56
    assert gap.upper_edge_frequency == 0.79
    assert gap.signed_width == pytest.approx(0.23)
    assert gap.status == "complete_gap"

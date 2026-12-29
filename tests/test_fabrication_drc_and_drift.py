"""Contract tests for independent hard fabrication DRC, Eikonal SDF offsets, GDSII export, and drift decomposition."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from phc2d.data.fabrication_drc import (
    FabricationDrcSpec,
    audit_fabrication_drc,
    sample_fabrication_manifold_cell,
    write_periodic_cell_gds,
)
from phc2d.data.periodic_geometry import periodic_signed_distance
from phc2d.physics.common_gap import decompose_nested_common_gap


def test_one_dimensional_stripe_fails_bivariate_spanning_drc() -> None:
    """A single-component 1D dielectric stripe has winding_rank == 1 < 2 and must fail hard DRC."""
    side = 128
    mask = np.zeros((side, side), dtype=np.uint8)
    mask[:, 32:96] = 1  # Connected vertically (1 component), disconnected horizontally!

    spec = FabricationDrcSpec.tier_ebl_100kv()
    report = audit_fabrication_drc(mask, drc_spec=spec, lattice_period_nm=800.0)

    assert not report.passed
    assert report.scenarios["nominal"].mat_components == 1
    assert report.scenarios["nominal"].winding_rank_mat == 1
    assert any("winding_rank_mat=1!=2" in v for v in report.violations)


def test_eikonal_sdf_redistancing_matches_analytic_circle_offsets_and_drc() -> None:
    """Arbitrary non-unit-gradient level sets must re-distance to ||grad(phi)|| = 1 before +-delta_r."""
    side = 256
    yy, xx = (np.indices((side, side), dtype=np.float64) + 0.5) / side - 0.5
    radius = 0.28  # Air hole of radius 0.28a -> bridge width = 0.44a, hole diameter = 0.56a
    # Multiply by arbitrary steep scale 7.5 to test Eikonal re-calibration:
    uncalibrated_level = 7.5 * (np.hypot(xx, yy) - radius)

    sdf = periodic_signed_distance(uncalibrated_level, is_levelset=True, upsample=4)
    for delta in (-0.02, 0.0, 0.02):
        # sdf + delta >= 0 shifts dielectric outward by +delta -> air hole radius becomes (radius - delta)
        r_expected = radius - delta
        expected_dielectric_area = 1.0 - math.pi * (r_expected ** 2)
        measured_area = float(np.mean((sdf + delta) >= 0.0))
        rel_err = abs(measured_area - expected_dielectric_area) / expected_dielectric_area
        assert rel_err < 0.005, f"offset {delta}: measured={measured_area:.5f}, expected={expected_dielectric_area:.5f}"

    period_nm = 800.0
    spec = FabricationDrcSpec.tier_foundry_duv(etch_offset_nm=10.0)
    report = audit_fabrication_drc(sdf, drc_spec=spec, lattice_period_nm=period_nm, is_levelset=True)
    assert report.passed, f"Unexpected DRC failure: {report.violations}"
    # Analytic bridge = 0.44 * 800 = 352 nm; hole = 0.56 * 800 = 448 nm; curvature = 0.28 * 800 = 224 nm
    assert abs(report.measured_min_bridge_nm - 352.0) < 16.0
    assert abs(report.measured_min_hole_nm - 448.0) < 16.0
    assert abs(report.measured_min_curvature_radius_nm - 224.0) < 25.0


def test_procedural_manifold_families_and_gds_export(tmp_path: Path) -> None:
    spec = FabricationDrcSpec.tier_ebl_100kv()
    for idx, family in enumerate(("gaussian_field", "voronoi_network", "harmonic_torus", "warped_holes")):
        sdf, mask, report, meta = sample_fabrication_manifold_cell(
            1000 + idx, side=96, drc_spec=spec, lattice_period_nm=850.0, family=family
        )
        assert report.passed
        assert sdf.shape == (96, 96)
        assert mask.shape == (96, 96)
        assert meta["family"] == family
        for s_name in ("erode", "nominal", "dilate"):
            assert report.scenarios[s_name].mat_components == 1
            assert report.scenarios[s_name].winding_rank_mat == 2

    gds_file = write_periodic_cell_gds(
        tmp_path / "unit_cell.gds", mask, lattice_period_nm=850.0, cell_name="TEST_CELL"
    )
    raw = gds_file.read_bytes()
    assert len(raw) > 64
    # Standard GDSII v600 HEADER record starts with 00 06 00 02 02 58, ends with ENDLIB 00 04 04 00
    assert raw[:6] == b"\x00\x06\x00\x02\x02\x58"
    assert raw[-4:] == b"\x00\x04\x04\x00"


def test_decompose_nested_common_gap_identity_and_monotonicity_audit() -> None:
    # 4 k-points, 3 bands: nested TE spectra (erode >= nominal >= dilate)
    nom = np.array(
        [[0.10, 0.32, 0.58], [0.22, 0.40, 0.56], [0.25, 0.38, 0.62], [0.18, 0.36, 0.60]],
        dtype=np.float64,
    )
    erode = nom + np.array([[0.02, 0.04, 0.05], [0.02, 0.05, 0.04], [0.02, 0.03, 0.05], [0.02, 0.04, 0.04]])
    dilate = nom - np.array([[0.02, 0.03, 0.06], [0.02, 0.04, 0.05], [0.02, 0.03, 0.04], [0.02, 0.03, 0.04]])

    dec = decompose_nested_common_gap(erode, nom, dilate, lower_band=2, target_frequency=0.48)
    assert dec.monotonicity_holds
    assert dec.nominal_lower == pytest.approx(0.40)
    assert dec.nominal_upper == pytest.approx(0.56)
    assert dec.nominal_width == pytest.approx(0.16)
    assert dec.erode_lower == pytest.approx(0.45)
    assert dec.dilate_upper == pytest.approx(0.51)
    assert dec.erode_lower_drift == pytest.approx(0.05)
    assert dec.dilate_upper_drift == pytest.approx(0.05)
    assert dec.worst_common_width == pytest.approx(
        dec.nominal_width - dec.erode_lower_drift - dec.dilate_upper_drift
    )
    assert dec.contains_target is True

    # Invert erode and dilate to violate nested Rayleigh monotonicity:
    bad = decompose_nested_common_gap(dilate, nom, erode, lower_band=2)
    assert not bad.monotonicity_holds

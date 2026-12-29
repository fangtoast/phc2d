"""Tests for 3D SOI slab light-cone filtering and two-run power-normalized Meep transmission."""
from __future__ import annotations

import math

import numpy as np
import pytest

from phc2d.solvers.meep_scattering import MeepTransmissionConfig, solve_normalized_transmission_meep
from phc2d.solvers.slab3d_mpb import (
    Slab3dMpbConfig,
    compute_cladding_light_cone_frequencies,
    solve_slab3d_guided_bands_mpb,
    summarize_guided_slab_gap,
)


def test_cladding_light_cone_and_guided_gap_summary_unit() -> None:
    k_pts = np.array([[0.0, 0.0], [0.5, 0.0], [0.5, 0.5]], dtype=np.float64)
    cone_air = compute_cladding_light_cone_frequencies(k_pts, cladding_index=1.0)
    cone_box = compute_cladding_light_cone_frequencies(k_pts, cladding_index=1.444)

    assert cone_air[0] == pytest.approx(0.0)
    assert cone_air[1] == pytest.approx(0.5)
    assert cone_air[2] == pytest.approx(math.sqrt(0.5))
    assert cone_box[2] == pytest.approx(math.sqrt(0.5) / 1.444)

    # Synthetic 3-band dispersion: B1-B2 opens below air cone (0.28..0.38), B2-B3 leaks above BOX cone
    freqs = np.array(
        [
            [0.00, 0.25, 0.42],  # Gamma: cone=0 -> all leaky
            [0.24, 0.39, 0.52],  # X: air cone=0.50, BOX cone=0.3463
            [0.28, 0.38, 0.55],  # M: air cone=0.707, BOX cone=0.4897
        ],
        dtype=np.float64,
    )
    air_b1 = summarize_guided_slab_gap(freqs, cone_air, lower_band_one_based=1)
    assert air_b1.survives_below_light_cone
    assert air_b1.lower_guided_max == pytest.approx(0.28)
    assert air_b1.upper_guided_min == pytest.approx(0.38)
    assert air_b1.guided_signed_width == pytest.approx(0.10)

    box_b2 = summarize_guided_slab_gap(freqs, cone_box, lower_band_one_based=2)
    assert not box_b2.survives_below_light_cone
    assert box_b2.failure_reason == "upper_band_entirely_above_light_cone"


def test_real_meep_fabry_perot_power_conservation_and_slab3d_mpb() -> None:
    """Validate power balance R+T=1 on a lossless slab and 3D SOI MPB guided-mode solve in meep_env."""
    pytest.importorskip("meep")

    # 1. Homogeneous dielectric slab (all ones, thickness L = 2a, eps = 4.0 -> n = 2.0):
    # Analytical normal-incidence Fabry-Perot resonances at 2 n L f = m => f = m / 8 (0.375, 0.500, 0.625)
    uniform_slab = np.ones((16, 16), dtype=np.float64)
    t_cfg = MeepTransmissionConfig(
        periods_x=2,
        y_periodic_strip=True,
        resolution=32,
        pml_thickness=1.0,
        spacer_x=1.0,
        center_frequency=0.50,
        frequency_width=0.28,
        nfreq=41,
        epsilon_background=1.0,
        epsilon_material=4.0,
        dft_decay_tolerance=1.0e-6,
    )
    cache: dict = {}
    res = solve_normalized_transmission_meep(uniform_slab, config=t_cfg, reference_cache=cache)
    assert len(cache) == 1
    assert float(np.max(res.power_balance_residual)) < 0.015
    # FDTD Yee dispersion at resolution=32 shifts the 4th FP peak slightly (~0.5%) from 0.500;
    # peak transmittance in [0.48, 0.51] must approach 1.0 and trough must match 4n^2/(n^2+1)^2 = 0.64.
    win = (res.frequencies >= 0.48) & (res.frequencies <= 0.51)
    assert float(np.max(res.transmittance[win])) > 0.99
    assert abs(float(np.min(res.transmittance)) - 0.64) < 0.02

    # 2. 3D suspended Si slab AND asymmetric SiO2-BOX SOI slab circular air hole:
    side = 24
    yy, xx = (np.indices((side, side), dtype=np.float64) + 0.5) / side - 0.5
    hole_cell = (np.hypot(xx, yy) >= 0.30).astype(np.uint8)
    s_cfg = Slab3dMpbConfig(
        slab_thickness_over_a=0.30,
        supercell_lz_over_a=3.0,
        epsilon_core=12.1,
        epsilon_hole=1.0,
        epsilon_substrate=1.0,
        epsilon_superstrate=1.0,
        resolution_xy=16,
        resolution_z=16,
        num_bands=4,
        band_guard_count=1,
    )
    slab_res = solve_slab3d_guided_bands_mpb(
        hole_cell,
        k_points=[[0.5, 0.0], [0.35, 0.35], [0.5, 0.5]],
        config=s_cfg,
        band_pairs_lower_one_based=(1, 2),
    )
    assert slab_res.frequencies.shape == (3, 4)
    assert slab_res.gap_summaries[1].guided_k_count_lower > 0

    box_cfg = Slab3dMpbConfig(
        slab_thickness_over_a=0.30,
        supercell_lz_over_a=3.0,
        epsilon_core=12.1,
        epsilon_hole=1.0,
        epsilon_substrate=1.444 ** 2,
        epsilon_superstrate=1.0,
        resolution_xy=12,
        resolution_z=12,
        num_bands=3,
        band_guard_count=1,
    )
    box_res = solve_slab3d_guided_bands_mpb(
        hole_cell,
        k_points=[[0.5, 0.0], [0.5, 0.5]],
        config=box_cfg,
        band_pairs_lower_one_based=(1,),
    )
    assert box_res.te_like_fractions is not None
    assert box_res.te_like_fractions.shape[0] == 2

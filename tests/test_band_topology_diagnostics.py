"""Unit tests for EXP-PHY-009 band-topology and multi-valley diagnostics."""
from __future__ import annotations

import math

import numpy as np
import pytest

from phc2d.physics.band_topology_diagnostics import (
    compute_bz_valley_competition,
    compute_dielectric_energy_concentration_from_hz,
    compute_wilson_loop_zak_phases,
)


def test_wilson_loop_zak_phase_quantizes_2d_ssh_trivial_vs_topological():
    """Verify exact (0, 0) vs (pi, pi) Wilson-loop Zak phase on an analytical 2D SSH Bloch bundle."""
    nk = 16
    ks = np.linspace(-0.5, 0.5, nk, endpoint=False)

    def _ssh_bundle(v_intra: float, w_inter: float) -> np.ndarray:
        # Factorized 2D SSH lower-band state: |u(kx, ky)> = |u_1d(kx)> (x) |u_1d(ky)> in 4-site cell basis
        states = np.zeros((nk, nk, 4), dtype=np.complex128)
        for i, kx in enumerate(ks):
            hx = v_intra + w_inter * np.exp(-1j * 2.0 * math.pi * kx)
            ux = np.array([1.0, -np.conj(hx) / abs(hx)], dtype=np.complex128) / math.sqrt(2.0)
            for j, ky in enumerate(ks):
                hy = v_intra + w_inter * np.exp(-1j * 2.0 * math.pi * ky)
                uy = np.array([1.0, -np.conj(hy) / abs(hy)], dtype=np.complex128) / math.sqrt(2.0)
                # Inject arbitrary random U(1) gauge phase at every k-point to verify gauge invariance!
                gauge = np.exp(1j * (1.7 * i - 0.9 * j + 0.3 * i * j))
                states[i, j] = gauge * np.kron(ux, uy)
        return states

    triv = compute_wilson_loop_zak_phases(_ssh_bundle(v_intra=1.5, w_inter=0.5))
    topo = compute_wilson_loop_zak_phases(_ssh_bundle(v_intra=0.5, w_inter=1.5))

    assert abs(triv["mean_zak_x"]) == pytest.approx(0.0, abs=1e-10)
    assert abs(triv["mean_zak_y"]) == pytest.approx(0.0, abs=1e-10)
    assert abs(topo["mean_zak_x"]) == pytest.approx(math.pi, abs=1e-10)
    assert abs(topo["mean_zak_y"]) == pytest.approx(math.pi, abs=1e-10)


def test_dielectric_energy_concentration_contrasts_dielectric_vs_air_localization():
    side = 32
    yy, xx = (np.indices((side, side)) + 0.5) / float(side)
    # Vertical dielectric slab where cos(2 pi x) has max slope (max |D|^2) vs sin(2 pi x)
    mask = (np.cos(2.0 * math.pi * xx) > 0.0).astype(np.uint8)
    # Mode A: H_z = sin(2 pi x) -> |grad H_z|^2 = cos^2(2 pi x), concentrated inside dielectric (cos > 0 & < 0? wait: cos(4 pi x) > 0!)
    mask_2 = (np.cos(4.0 * math.pi * xx) > 0.0).astype(np.uint8)
    # If H_z = sin(2 pi x), |D|^2 ~ cos^2(2 pi x) = 0.5*(1 + cos(4 pi x)), peaking where mask_2 == 1!
    hz_diel = np.sin(2.0 * math.pi * xx)
    # If H_z = cos(2 pi x), |D|^2 ~ sin^2(2 pi x) = 0.5*(1 - cos(4 pi x)), peaking in air (mask_2 == 0)!
    hz_air = np.cos(2.0 * math.pi * xx)

    f_diel = compute_dielectric_energy_concentration_from_hz(hz_diel, mask_2, (0.0, 0.0))
    f_air = compute_dielectric_energy_concentration_from_hz(hz_air, mask_2, (0.0, 0.0))
    assert f_diel > f_air + 0.15


def test_bz_valley_competition_distinguishes_single_vs_multi_valley_dispersion():
    nk = 12
    ks = np.linspace(-0.5, 0.5, nk, endpoint=False)
    kx, ky = np.meshgrid(ks, ks, indexing="ij")
    single_valley = -((kx - 0.0) ** 2 + (ky - 0.0) ** 2)
    multi_valley = 0.01 * (np.cos(4.0 * math.pi * kx) + np.cos(4.0 * math.pi * ky))

    s_res = compute_bz_valley_competition(single_valley, mode="max", near_tol=0.003)
    m_res = compute_bz_valley_competition(multi_valley, mode="max", near_tol=0.003)
    assert s_res["competing_valley_count"] == 1
    assert s_res["extremum_on_trim"] is True
    assert m_res["competing_valley_count"] >= 4
    assert m_res["valley_entropy"] > s_res["valley_entropy"]

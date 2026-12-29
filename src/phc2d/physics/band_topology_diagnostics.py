"""Band-inversion, dielectric-energy localization, Wilson-loop Zak phase, and multi-valley diagnostics.

Supports EXP-PHY-009 theoretical validation connecting 3-wave bispectrum sign flips
to band-edge electric-energy inversion, symmetry-protected Zak-phase transitions, and
high-order (B7-B10) Brillouin-zone multi-valley breakdown.

Heavy solver stacks (``mpb``, ``meep``) remain strictly excluded from core functions so
all operators can be unit-tested on pure NumPy arrays.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np


def compute_dielectric_energy_concentration_from_hz(
    hz_envelope: np.ndarray,
    mask: np.ndarray,
    k_reduced: tuple[float, float],
    *,
    eps_air: float = 1.0,
    eps_material: float = 8.9,
) -> float:
    """Compute dielectric electric-energy share ``f_eps`` from periodic TE ``H_z`` Bloch envelope.

    For TE modes ``H_z(r) = exp(i 2 pi k . r) u_k(r)`` on the unit square cell,
    Maxwell's ``curl(H_z z_hat) = -i omega D`` implies ``|D(r)|^2`` is proportional
    to ``|(grad + i 2 pi k) u_k(r)|^2``, and electric energy density is
    ``w_E(r) = eps(r)^(-1) |D(r)|^2``.
    """
    u = np.asarray(hz_envelope, dtype=np.complex128)
    m = np.asarray(mask, dtype=np.uint8)
    if u.ndim != 2 or u.shape != m.shape or not np.isin(m, (0, 1)).all():
        raise ValueError("hz_envelope and binary mask must have matching 2D shapes")
    h, w = u.shape
    fx = np.fft.fftfreq(h) * float(h)
    fy = np.fft.fftfreq(w) * float(w)
    gx, gy = np.meshgrid(fx, fy, indexing="ij")

    u_hat = np.fft.fft2(u)
    kx, ky = float(k_reduced[0]), float(k_reduced[1])
    dx_u = np.fft.ifft2(1j * 2.0 * math.pi * (gx + kx) * u_hat)
    dy_u = np.fft.ifft2(1j * 2.0 * math.pi * (gy + ky) * u_hat)
    d_sq = np.abs(dx_u) ** 2 + np.abs(dy_u) ** 2
    inv_eps = np.where(m == 1, 1.0 / float(eps_material), 1.0 / float(eps_air))
    w_elec = inv_eps * d_sq
    total = float(np.sum(w_elec))
    if total <= 1e-18:
        return float(np.mean(m == 1))
    return float(np.sum(w_elec[m == 1]) / total)


def compute_wilson_loop_zak_phases(
    periodic_envelopes: np.ndarray,
    *,
    inner_weights: np.ndarray | None = None,
) -> dict[str, Any]:
    """Compute gauge-invariant 1D Wilson-loop Berry/Zak phases on a periodic 2D BZ grid.

    Parameters
    ----------
    periodic_envelopes:
        Complex periodic cell-periodic Bloch states ``u_{kx, ky}(r)`` with shape
        ``(N_kx, N_ky, ...)`` over ``k in [-0.5, 0.5)^2`` (``endpoint=False``), where
        under periodic gauge ``u_{k + G}(r) = exp(-i 2 pi G . r) u_k(r)``.
        Wait: when states are supplied in the periodic Bloch gauge ``H_z(r) = exp(i 2 pi k . r) u_k(r)``
        on ``r_n = (n + 0.5) / N``, shifting ``k -> k + e_x`` multiplies ``u_k(r)`` by
        ``exp(-i 2 pi x)``! Applying this exact boundary twist closes the Brillouin-zone
        torus loop without requiring redundant boundary solves.
    """
    arr = np.asarray(periodic_envelopes, dtype=np.complex128)
    if arr.ndim < 3:
        raise ValueError("expected shape (N_kx, N_ky, ...) with spatial dimensions >= 1")
    nkx, nky = arr.shape[0], arr.shape[1]
    if nkx < 2 or nky < 2:
        raise ValueError("Brillouin-zone grid dimensions must be >= 2")
    spatial_shape = arr.shape[2:]

    if len(spatial_shape) == 2:
        h, w = spatial_shape
        xs = (np.arange(h, dtype=np.float64)[:, None] + 0.5) / float(h)
        ys = (np.arange(w, dtype=np.float64)[None, :] + 0.5) / float(w)
        twist_x = np.exp(-1j * 2.0 * math.pi * xs) * np.ones((1, w), dtype=np.complex128)
        twist_y = np.exp(-1j * 2.0 * math.pi * ys) * np.ones((h, 1), dtype=np.complex128)
    else:
        # Abstract discrete orbital / tight-binding basis where cell-periodic states u_{k+G} == u_k
        twist_x = np.ones(spatial_shape, dtype=np.complex128)
        twist_y = np.ones(spatial_shape, dtype=np.complex128)

    w_arr = (
        np.ones(spatial_shape, dtype=np.float64)
        if inner_weights is None
        else np.asarray(inner_weights, dtype=np.float64)
    )
    if w_arr.shape != spatial_shape:
        raise ValueError("inner_weights shape must match spatial dimensions")

    # Normalize every Bloch state under <u | W | u> = 1
    flat_w = w_arr.reshape(-1)
    flat_u = arr.reshape(nkx, nky, -1)
    norms = np.sqrt(np.maximum(np.sum(np.abs(flat_u) ** 2 * flat_w[None, None, :], axis=-1), 1e-24))
    norm_u = flat_u / norms[..., None]
    flat_tx = twist_x.reshape(-1)
    flat_ty = twist_y.reshape(-1)

    zak_x = np.empty(nky, dtype=np.float64)
    for j in range(nky):
        prod = 1.0 + 0.0j
        for i in range(nkx):
            u_curr = norm_u[i, j]
            u_next = norm_u[0, j] * flat_tx if i == nkx - 1 else norm_u[i + 1, j]
            overlap = np.sum(np.conj(u_curr) * flat_w * u_next)
            mag = abs(overlap)
            prod *= (overlap / mag) if mag > 1e-15 else 1.0
        zak_x[j] = float(-np.angle(prod))

    zak_y = np.empty(nkx, dtype=np.float64)
    for i in range(nkx):
        prod = 1.0 + 0.0j
        for j in range(nky):
            u_curr = norm_u[i, j]
            u_next = norm_u[i, 0] * flat_ty if j == nky - 1 else norm_u[i, j + 1]
            overlap = np.sum(np.conj(u_curr) * flat_w * u_next)
            mag = abs(overlap)
            prod *= (overlap / mag) if mag > 1e-15 else 1.0
        zak_y[i] = float(-np.angle(prod))

    mean_x = float(np.angle(np.mean(np.exp(1j * zak_x))))
    mean_y = float(np.angle(np.mean(np.exp(1j * zak_y))))
    return {
        "zak_x_by_ky": zak_x.tolist(),
        "zak_y_by_kx": zak_y.tolist(),
        "mean_zak_x": mean_x,
        "mean_zak_y": mean_y,
        "abs_cos_zak_x": float(np.mean(np.cos(zak_x))),
        "abs_cos_zak_y": float(np.mean(np.cos(zak_y))),
        "nontrivial_pi_fraction_x": float(np.mean(np.abs(np.abs(zak_x) - math.pi) < 0.25 * math.pi)),
        "nontrivial_pi_fraction_y": float(np.mean(np.abs(np.abs(zak_y) - math.pi) < 0.25 * math.pi)),
    }


def compute_bz_valley_competition(
    band_sheet: np.ndarray,
    *,
    mode: str = "max",
    near_tol: float = 0.003,
    temperature: float = 0.002,
) -> dict[str, Any]:
    """Quantify multi-valley band-edge competition and k-space entropy across the 2D BZ torus."""
    sheet = np.asarray(band_sheet, dtype=np.float64)
    if sheet.ndim != 2 or min(sheet.shape) < 3:
        raise ValueError("expected 2D BZ dispersion grid with side >= 3")
    if mode not in {"max", "min"}:
        raise ValueError("mode must be 'max' (lower band edge) or 'min' (upper band edge)")

    signed = sheet if mode == "max" else -sheet
    nkx, nky = signed.shape
    global_opt = float(np.max(signed))

    # Strict or plateau local maxima over 8-neighbor periodic Moore neighborhood
    is_peak = np.ones_like(signed, dtype=bool)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            is_peak &= signed >= (np.roll(signed, shift=(dx, dy), axis=(0, 1)) - 1e-12)

    peak_coords = list(zip(*np.nonzero(is_peak)))
    near_peaks = [
        (int(i), int(j))
        for i, j in peak_coords
        if (global_opt - float(signed[i, j])) <= float(near_tol)
    ]

    # Boltzmann entropy over the entire BZ sheet weighted toward the band-edge extremum
    logits = (signed - global_opt) / max(float(temperature), 1e-6)
    weights = np.exp(np.clip(logits, -60.0, 0.0))
    probs = weights / np.sum(weights)
    entropy = float(-np.sum(probs * np.log(np.maximum(probs, 1e-30))))

    max_torus_dist = 0.0
    if len(near_peaks) >= 2:
        for idx_a, (ia, ja) in enumerate(near_peaks):
            for ib, jb in near_peaks[idx_a + 1:]:
                dkx = abs(ia - ib) / float(nkx)
                dky = abs(ja - jb) / float(nky)
                dkx = min(dkx, 1.0 - dkx)
                dky = min(dky, 1.0 - dky)
                max_torus_dist = max(max_torus_dist, math.hypot(dkx, dky))

    gi, gj = np.unravel_index(int(np.argmax(signed)), signed.shape)
    kx_val = -0.5 + float(gi) / float(nkx)
    ky_val = -0.5 + float(gj) / float(nky)
    # Check if extremum sits on one of the 4 standard TRIM points Gamma(0,0), X(0.5,0), Y(0,0.5), M(0.5,0.5)
    on_trim = (
        min(abs(kx_val), abs(abs(kx_val) - 0.5)) < 1e-6
        and min(abs(ky_val), abs(abs(ky_val) - 0.5)) < 1e-6
    )
    return {
        "local_peak_count": int(len(peak_coords)),
        "competing_valley_count": int(len(near_peaks)),
        "valley_entropy": entropy,
        "effective_valley_number": float(math.exp(entropy)),
        "max_competing_k_distance": float(max_torus_dist),
        "extremum_k": [float(kx_val), float(ky_val)],
        "extremum_on_trim": bool(on_trim),
    }

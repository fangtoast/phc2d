"""Sampled common band gaps across manufacturing perturbations.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class CommonGap:
    """Sampled common interval; negative width indicates no common gap."""

    lower_edge: float
    upper_edge: float
    signed_width: float
    target_margin: float
    contains_target: bool


def common_gap(bands: np.ndarray, *, lower_band: int, target_frequency: float) -> CommonGap:
    """Evaluate [perturbation, k, band] spectra in physical frequency units.

    ``lower_band`` is one-based. The result describes only the supplied
    perturbations and k points, with no continuous-domain certification.
    """
    values = np.asarray(bands, dtype=np.float64)
    if values.ndim != 3 or any(size == 0 for size in values.shape):
        raise ValueError("bands must have nonempty [perturbation, k, band] axes")
    if not np.isfinite(values).all() or np.any(values < 0):
        raise ValueError("bands must contain finite nonnegative physical frequencies")
    if isinstance(lower_band, bool) or not isinstance(lower_band, (int, np.integer)):
        raise ValueError("lower_band must be a one-based integer")
    index = int(lower_band) - 1
    if index < 0 or index + 1 >= values.shape[2]:
        raise ValueError("lower_band must select an adjacent band pair")
    if np.any(values[..., 1:] < values[..., :-1]):
        raise ValueError("bands must be in ascending order at each k point")
    target = float(target_frequency)
    if not np.isfinite(target) or target <= 0:
        raise ValueError("target_frequency must be finite and positive")
    lower = float(np.max(values[..., index]))
    upper = float(np.min(values[..., index + 1]))
    margin = 2.0 * min(target - lower, upper - target) / target
    return CommonGap(lower, upper, upper - lower, margin, bool(margin > 0.0))


@dataclass(frozen=True)
class CommonGapDriftDecomposition:
    """Exact decomposition of three-scenario common band gap into nominal gap minus etch drift.

    For lossless 2D TE dielectric domains strictly nested as
    ``Omega_erode <= Omega_nominal <= Omega_dilate``, Rayleigh monotonicity gives
    ``L_erode >= L_0 >= L_dilate`` and ``U_erode >= U_0 >= U_dilate``, so
    ``G_common = U_dilate - L_erode = (U_0 - L_0) - (L_erode - L_0) - (U_0 - U_dilate)``.
    """

    nominal_lower: float
    nominal_upper: float
    nominal_width: float
    nominal_relative_gap: float
    erode_lower: float
    erode_upper: float
    erode_relative_gap: float
    dilate_lower: float
    dilate_upper: float
    dilate_relative_gap: float
    erode_lower_drift: float
    dilate_upper_drift: float
    total_edge_drift: float
    endpoint_common_width: float
    worst_common_lower: float
    worst_common_upper: float
    worst_common_width: float
    common_relative_gap: float
    monotonicity_holds: bool
    target_margin: float | None = None
    contains_target: bool | None = None


def _relative_gap(lower: float, upper: float) -> float:
    denom = upper + lower
    if denom <= 0.0 or upper <= lower:
        return 0.0
    return float(2.0 * (upper - lower) / denom)


def decompose_nested_common_gap(
    erode_bands: np.ndarray,
    nominal_bands: np.ndarray,
    dilate_bands: np.ndarray,
    *,
    lower_band: int,
    target_frequency: float | None = None,
    monotonicity_atol: float = 1.0e-5,
) -> CommonGapDriftDecomposition:
    """Decompose ``[k, band]`` three-scenario spectra into nominal bandwidth and etch drift."""
    if isinstance(lower_band, bool) or not isinstance(lower_band, (int, np.integer)):
        raise ValueError("lower_band must be a one-based integer")
    idx = int(lower_band) - 1

    parsed: list[tuple[float, float]] = []
    for label, arr in (("erode", erode_bands), ("nominal", nominal_bands), ("dilate", dilate_bands)):
        v = np.asarray(arr, dtype=np.float64)
        if v.ndim != 2 or any(s == 0 for s in v.shape):
            raise ValueError(f"{label}_bands must have nonempty [k, band] shape")
        if not np.isfinite(v).all() or np.any(v < 0.0):
            raise ValueError(f"{label}_bands must contain finite nonnegative frequencies")
        if idx < 0 or idx + 1 >= v.shape[1]:
            raise ValueError("lower_band must select an adjacent band pair")
        if np.any(v[:, 1:] < v[:, :-1]):
            raise ValueError(f"{label}_bands must be in ascending order at each k point")
        parsed.append((float(np.max(v[:, idx])), float(np.min(v[:, idx + 1]))))

    (l_er, u_er), (l_0, u_0), (l_di, u_di) = parsed
    g_nom = u_0 - l_0
    dl_erode = l_er - l_0
    du_dilate = u_0 - u_di
    endpoint_w = u_di - l_er
    worst_l = max(l_er, l_0, l_di)
    worst_u = min(u_er, u_0, u_di)
    worst_w = worst_u - worst_l

    tol = float(monotonicity_atol)
    mono = bool(
        (l_er + tol >= l_0)
        and (l_0 + tol >= l_di)
        and (u_er + tol >= u_0)
        and (u_0 + tol >= u_di)
        and (abs(worst_w - endpoint_w) <= 2.0 * tol)
    )

    margin: float | None = None
    contains: bool | None = None
    if target_frequency is not None:
        tf = float(target_frequency)
        if not np.isfinite(tf) or tf <= 0.0:
            raise ValueError("target_frequency must be finite and positive")
        margin = float(2.0 * min(tf - worst_l, worst_u - tf) / tf)
        contains = bool(margin > 0.0)

    return CommonGapDriftDecomposition(
        nominal_lower=l_0,
        nominal_upper=u_0,
        nominal_width=g_nom,
        nominal_relative_gap=_relative_gap(l_0, u_0),
        erode_lower=l_er,
        erode_upper=u_er,
        erode_relative_gap=_relative_gap(l_er, u_er),
        dilate_lower=l_di,
        dilate_upper=u_di,
        dilate_relative_gap=_relative_gap(l_di, u_di),
        erode_lower_drift=dl_erode,
        dilate_upper_drift=du_dilate,
        total_edge_drift=dl_erode + du_dilate,
        endpoint_common_width=endpoint_w,
        worst_common_lower=worst_l,
        worst_common_upper=worst_u,
        worst_common_width=worst_w,
        common_relative_gap=_relative_gap(worst_l, worst_u),
        monotonicity_holds=mono,
        target_margin=margin,
        contains_target=contains,
    )

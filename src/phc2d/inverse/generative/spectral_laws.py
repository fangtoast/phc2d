"""Differentiable spectral and damped-bispectrum physical law descriptors.

Provides numerically matched NumPy (for offline P0/P1 discovery) and PyTorch
(for P3/P4 autograd diffusion guidance) operators for periodic 2D binary/soft
photonic crystal unit cells.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

# Symmetric reciprocal-lattice shell offsets (hx, hy) under square D4.
# Each shell is evaluated using all distinct positive/diagonal representatives
# so that both magnitudes and anisotropies are torus-translation invariant.
DEFAULT_SHELLS: tuple[tuple[int, int], ...] = (
    (1, 0),
    (1, 1),
    (2, 0),
    (2, 1),
    (2, 2),
    (3, 0),
)

# Default three-wave bispectrum triads: (G1, G2) with G3 = G1 + G2.
# First two triads match EXP-INV-160 exactly:
#   t1: (1,0) + (0,1) -> (1,1) and (1,0) + (0,-1) -> (1,-1)
#   t2: (1,1) + (1,-1) -> (2,0) and (1,1) + (-1,1) -> (0,2)
# Additional higher-order triads support cross-band-pair discovery (B1-B10).
DEFAULT_TRIAD_GROUPS: dict[str, tuple[tuple[tuple[int, int], tuple[int, int]], ...]] = {
    "t1": (((1, 0), (0, 1)), ((1, 0), (0, -1))),
    "t2": (((1, 1), (1, -1)), ((1, 1), (-1, 1))),
    "t3": (((2, 0), (0, 1)), ((0, 2), (1, 0)), ((2, 0), (0, -1)), ((0, 2), (-1, 0))),
    "t4": (((2, 0), (0, 2)), ((2, 0), (0, -2))),
}

# Optional higher-order shells (order 4-6) and triads for Track B exploration (B7-B9).
# Kept separate from DEFAULT_SHELLS/DEFAULT_TRIAD_GROUPS to preserve frozen EXP-INV-888 laws.
HIGH_ORDER_SHELLS: tuple[tuple[int, int], ...] = (
    (3, 1),
    (3, 2),
    (4, 0),
    (4, 1),
    (4, 2),
)

HIGH_ORDER_TRIAD_GROUPS: dict[str, tuple[tuple[tuple[int, int], tuple[int, int]], ...]] = {
    "h1": (((2, 0), (1, 1)), ((0, 2), (1, 1)), ((2, 0), (1, -1)), ((0, 2), (-1, 1))),
    "h2": (((2, 1), (1, 0)), ((1, 2), (0, 1)), ((2, -1), (1, 0)), ((-1, 2), (0, 1))),
    "h3": (((2, 2), (1, 0)), ((2, 2), (0, 1)), ((2, -2), (1, 0)), ((-2, 2), (0, 1))),
    "h4": (((2, 0), (2, 0)), ((0, 2), (0, 2))),
}

# Four-wave trispectrum canonical representatives: (G1, G2, G3) with G4 = G1 + G2 + G3.
# Automatically averaged over the full square D4 orbit inside compute_trispectrum_features_numpy.
DEFAULT_QUAD_GROUPS: dict[str, tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...]] = {
    "q1": (((1, 0), (0, 1), (1, -1)),),
    "q2": (((1, 0), (1, 0), (0, 1)),),
    "q3": (((1, 1), (1, -1), (1, 0)),),
    "q4": (((2, 0), (0, 1), (0, -1)),),
}

SOFT_TOPOLOGY_FEATURES: tuple[str, ...] = (
    "soft_euler",
    "soft_perim",
    "soft_erode1",
    "soft_air_erode1",
    "soft_erode2",
    "soft_open_loss1",
)

_CROSS_OFFSETS: tuple[tuple[int, int], ...] = (
    (0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
)
_DISK2_OFFSETS: tuple[tuple[int, int], ...] = tuple(
    (dx, dy)
    for dx in range(-2, 3)
    for dy in range(-2, 3)
    if dx * dx + dy * dy <= 4
)


def _d4_apply(g: tuple[int, int], rot: int, flip: bool) -> tuple[int, int]:
    x, y = g
    if flip:
        x = -x
    for _ in range(rot):
        x, y = -y, x
    return (x, y)


def compute_trispectrum_features_numpy(
    masks: np.ndarray,
    *,
    quad_groups: Mapping[str, Sequence[tuple[tuple[int, int], tuple[int, int], tuple[int, int]]]] | None = None,
    damping: float = 1e-6,
) -> dict[str, np.ndarray]:
    """Extract D4-invariant damped four-wave trispectrum invariants for periodic cells.

    Computes ``Re[F(G1) F(G2) F(G3) F*(G1+G2+G3)]`` and its damped normalized
    phase counterpart ``Re[...] / (|F1||F2||F3||F4| + tau)``, averaged over the
    full square D4 symmetry orbit of every quadruple.
    """
    if not math.isfinite(damping) or damping <= 0.0:
        raise ValueError("damping must be a strictly positive finite float")
    groups = DEFAULT_QUAD_GROUPS if quad_groups is None else quad_groups
    arr = np.asarray(masks, dtype=np.float64)
    squeeze = arr.ndim == 2
    if squeeze:
        arr = arr[None, :, :]
    if arr.ndim != 3:
        raise ValueError(f"expected shape (H, W) or (N, H, W), got {arr.shape}")
    _, height, width = arr.shape
    spectrum = np.fft.fft2(arr, axes=(-2, -1)) / float(height * width)
    out: dict[str, np.ndarray] = {}
    for gname, quads in groups.items():
        q_reals = []
        q_phases = []
        for g1, g2, g3 in quads:
            for flip in (False, True):
                for rot in range(4):
                    a1 = _d4_apply(g1, rot, flip)
                    a2 = _d4_apply(g2, rot, flip)
                    a3 = _d4_apply(g3, rot, flip)
                    a4 = (a1[0] + a2[0] + a3[0], a1[1] + a2[1] + a3[1])
                    f1 = spectrum[:, a1[0] % height, a1[1] % width]
                    f2 = spectrum[:, a2[0] % height, a2[1] % width]
                    f3 = spectrum[:, a3[0] % height, a3[1] % width]
                    f4 = spectrum[:, a4[0] % height, a4[1] % width]
                    quad = f1 * f2 * f3 * np.conj(f4)
                    q_abs = np.abs(f1) * np.abs(f2) * np.abs(f3) * np.abs(f4)
                    q_reals.append(quad.real)
                    q_phases.append(quad.real / (q_abs + damping))
        out[f"qreal_{gname}"] = np.stack(q_reals, axis=1).mean(axis=1)
        out[f"qphase_{gname}"] = np.stack(q_phases, axis=1).mean(axis=1)
    if squeeze:
        return {k: np.asarray(v[0], dtype=np.float64) for k, v in out.items()}
    return out


def compute_trispectrum_features_torch(
    fraction: Any,
    *,
    quad_groups: Mapping[str, Sequence[tuple[tuple[int, int], tuple[int, int], tuple[int, int]]]] | None = None,
    damping: float = 1e-6,
) -> dict[str, Any]:
    """Differentiable PyTorch counterpart of :func:`compute_trispectrum_features_numpy`."""
    import torch

    if not math.isfinite(damping) or damping <= 0.0:
        raise ValueError("damping must be a strictly positive finite float")
    groups = DEFAULT_QUAD_GROUPS if quad_groups is None else quad_groups
    grid = fraction[:, 0] if (fraction.ndim == 4 and fraction.shape[1] == 1) else fraction
    if grid.ndim != 3:
        raise ValueError(f"expected shape (B, H, W) or (B, 1, H, W), got {tuple(fraction.shape)}")
    _, height, width = grid.shape
    work_dtype = torch.float64 if grid.dtype == torch.float64 else torch.float32
    work = grid.to(dtype=work_dtype)
    spectrum = torch.fft.fft2(work, dim=(-2, -1)) / float(height * width)
    eps_mag = 1e-18 if work_dtype == torch.float64 else 1e-12
    mag = torch.sqrt(spectrum.real * spectrum.real + spectrum.imag * spectrum.imag + eps_mag)

    out: dict[str, Any] = {}
    for gname, quads in groups.items():
        q_reals = []
        q_phases = []
        for g1, g2, g3 in quads:
            for flip in (False, True):
                for rot in range(4):
                    a1 = _d4_apply(g1, rot, flip)
                    a2 = _d4_apply(g2, rot, flip)
                    a3 = _d4_apply(g3, rot, flip)
                    a4 = (a1[0] + a2[0] + a3[0], a1[1] + a2[1] + a3[1])
                    i1x, i1y = a1[0] % height, a1[1] % width
                    i2x, i2y = a2[0] % height, a2[1] % width
                    i3x, i3y = a3[0] % height, a3[1] % width
                    i4x, i4y = a4[0] % height, a4[1] % width
                    f1 = spectrum[:, i1x, i1y]
                    f2 = spectrum[:, i2x, i2y]
                    f3 = spectrum[:, i3x, i3y]
                    f4 = spectrum[:, i4x, i4y]
                    quad_real = (f1 * f2 * f3 * torch.conj(f4)).real
                    q_abs = mag[:, i1x, i1y] * mag[:, i2x, i2y] * mag[:, i3x, i3y] * mag[:, i4x, i4y]
                    q_reals.append(quad_real)
                    q_phases.append(quad_real / (q_abs + float(damping)))
        out[f"qreal_{gname}"] = torch.stack(q_reals, dim=1).mean(dim=1)
        out[f"qphase_{gname}"] = torch.stack(q_phases, dim=1).mean(dim=1)
    return out


def _soft_erode_numpy(arr: np.ndarray, offsets: Sequence[tuple[int, int]], sharpness: float) -> np.ndarray:
    shifted = np.stack([np.roll(arr, shift=(dx, dy), axis=(1, 2)) for dx, dy in offsets], axis=0)
    scaled = -float(sharpness) * shifted
    m = scaled.max(axis=0)
    lse = m + np.log(np.exp(scaled - m[None, ...]).mean(axis=0))
    return -lse / float(sharpness)


def compute_soft_minkowski_features_numpy(
    masks: np.ndarray,
    *,
    sharpness: float = 12.0,
    eps: float = 1e-8,
) -> dict[str, np.ndarray]:
    """Extract D4- and translation-invariant differentiable Minkowski & neck descriptors."""
    if not math.isfinite(sharpness) or sharpness <= 0.0:
        raise ValueError("sharpness must be positive and finite")
    arr = np.asarray(masks, dtype=np.float64)
    squeeze = arr.ndim == 2
    if squeeze:
        arr = arr[None, :, :]
    if arr.ndim != 3:
        raise ValueError(f"expected shape (H, W) or (N, H, W), got {arr.shape}")

    ux = np.roll(arr, shift=-1, axis=1)
    uy = np.roll(arr, shift=-1, axis=2)
    uxy = np.roll(ux, shift=-1, axis=2)
    soft_euler = (arr - arr * ux - arr * uy + arr * ux * uy * uxy).mean(axis=(1, 2))
    soft_perim = 0.5 * (
        np.sqrt((ux - arr) ** 2 + eps).mean(axis=(1, 2))
        + np.sqrt((uy - arr) ** 2 + eps).mean(axis=(1, 2))
    )
    erode1 = _soft_erode_numpy(arr, _CROSS_OFFSETS, sharpness)
    air_erode1 = _soft_erode_numpy(1.0 - arr, _CROSS_OFFSETS, sharpness)
    erode2 = _soft_erode_numpy(arr, _DISK2_OFFSETS, sharpness)
    open1 = 1.0 - _soft_erode_numpy(1.0 - erode1, _CROSS_OFFSETS, sharpness)
    out = {
        "soft_euler": soft_euler,
        "soft_perim": soft_perim,
        "soft_erode1": erode1.mean(axis=(1, 2)),
        "soft_air_erode1": air_erode1.mean(axis=(1, 2)),
        "soft_erode2": erode2.mean(axis=(1, 2)),
        "soft_open_loss1": (arr - open1).mean(axis=(1, 2)),
    }
    if squeeze:
        return {k: np.asarray(v[0], dtype=np.float64) for k, v in out.items()}
    return out


def _soft_erode_torch(grid: Any, offsets: Sequence[tuple[int, int]], sharpness: float) -> Any:
    import torch

    shifted = torch.stack([torch.roll(grid, shifts=(dx, dy), dims=(1, 2)) for dx, dy in offsets], dim=0)
    lse = torch.logsumexp(-float(sharpness) * shifted, dim=0) - math.log(float(len(offsets)))
    return -lse / float(sharpness)


def compute_soft_minkowski_features_torch(
    fraction: Any,
    *,
    sharpness: float = 12.0,
    eps: float = 1e-8,
) -> dict[str, Any]:
    """Differentiable PyTorch counterpart of :func:`compute_soft_minkowski_features_numpy`."""
    import torch

    if not math.isfinite(sharpness) or sharpness <= 0.0:
        raise ValueError("sharpness must be positive and finite")
    grid = fraction[:, 0] if (fraction.ndim == 4 and fraction.shape[1] == 1) else fraction
    if grid.ndim != 3:
        raise ValueError(f"expected shape (B, H, W) or (B, 1, H, W), got {tuple(fraction.shape)}")
    work_dtype = torch.float64 if grid.dtype == torch.float64 else torch.float32
    u = grid.to(dtype=work_dtype)

    ux = torch.roll(u, shifts=-1, dims=1)
    uy = torch.roll(u, shifts=-1, dims=2)
    uxy = torch.roll(ux, shifts=-1, dims=2)
    soft_euler = (u - u * ux - u * uy + u * ux * uy * uxy).mean(dim=(1, 2))
    soft_perim = 0.5 * (
        torch.sqrt((ux - u).square() + float(eps)).mean(dim=(1, 2))
        + torch.sqrt((uy - u).square() + float(eps)).mean(dim=(1, 2))
    )
    erode1 = _soft_erode_torch(u, _CROSS_OFFSETS, sharpness)
    air_erode1 = _soft_erode_torch(1.0 - u, _CROSS_OFFSETS, sharpness)
    erode2 = _soft_erode_torch(u, _DISK2_OFFSETS, sharpness)
    open1 = 1.0 - _soft_erode_torch(1.0 - erode1, _CROSS_OFFSETS, sharpness)
    return {
        "soft_euler": soft_euler,
        "soft_perim": soft_perim,
        "soft_erode1": erode1.mean(dim=(1, 2)),
        "soft_air_erode1": air_erode1.mean(dim=(1, 2)),
        "soft_erode2": erode2.mean(dim=(1, 2)),
        "soft_open_loss1": (u - open1).mean(dim=(1, 2)),
    }


def _d4_shell_orbit(hx: int, hy: int) -> tuple[tuple[int, int], ...]:
    """Return unique D4-equivalent wavevectors (modulo negation for real fields)."""
    raw = {
        (hx, hy),
        (hy, hx),
        (hx, -hy),
        (-hy, hx),
        (-hx, hy),
        (hy, -hx),
        (-hx, -hy),
        (-hy, -hx),
    }
    # For a real grid, |F(-G)| == |F(G)|; keep one canonical representative per pair.
    canonical: set[tuple[int, int]] = set()
    for gx, gy in raw:
        neg = (-gx, -gy)
        if neg not in canonical:
            canonical.add((gx, gy))
    return tuple(sorted(canonical))


def _resolve_feature_names(
    shells: Sequence[tuple[int, int]] = DEFAULT_SHELLS,
    triad_groups: Mapping[str, Sequence[tuple[tuple[int, int], tuple[int, int]]]] | None = None,
) -> tuple[str, ...]:
    groups = DEFAULT_TRIAD_GROUPS if triad_groups is None else triad_groups
    names: list[str] = ["air", "air_sq"]
    for hx, hy in shells:
        names.append(f"s{hx}{hy}")
    names.append("aniso10")
    for group_name in groups:
        names.append(f"bamp_{group_name}")
    for group_name in groups:
        names.append(f"breal_{group_name}")
    for group_name in groups:
        names.append(f"bphase_{group_name}")
    return tuple(names)


def _validate_grid_shape(height: int, width: int, shells: Sequence[tuple[int, int]],
                         triad_groups: Mapping[str, Sequence[tuple[tuple[int, int], tuple[int, int]]]]) -> None:
    if height < 5 or width < 5:
        raise ValueError(f"grid dimensions must be >= 5 to resolve harmonics, got {(height, width)}")
    max_h = max(
        [max(abs(hx), abs(hy)) for hx, hy in shells]
        + [
            max(abs(g1[0]), abs(g1[1]), abs(g2[0]), abs(g2[1]), abs(g1[0] + g2[0]), abs(g1[1] + g2[1]))
            for pairs in triad_groups.values()
            for g1, g2 in pairs
        ]
    )
    if 2 * max_h >= min(height, width):
        raise ValueError(
            f"grid size {(height, width)} cannot resolve harmonic order {max_h} without aliasing"
        )


def compute_spectral_features_numpy(
    masks: np.ndarray,
    *,
    shells: Sequence[tuple[int, int]] = DEFAULT_SHELLS,
    triad_groups: Mapping[str, Sequence[tuple[tuple[int, int], tuple[int, int]]]] | None = None,
    damping: float = 1e-5,
) -> dict[str, np.ndarray]:
    """Extract D4-symmetric Fourier magnitude and damped bispectrum features.

    Parameters
    ----------
    masks:
        Binary or soft dielectric fraction array with shape ``(H, W)`` or
        ``(N, H, W)``. Convention: ``1`` = dielectric (eps=8.9), ``0`` = air.
    damping:
        Strictly positive stabilizing denominator term ``tau`` for normalized
        bispectrum phase ``Re[F1 F2 F3*] / (|F1||F2||F3| + tau)``.
    """
    if not math.isfinite(damping) or damping <= 0.0:
        raise ValueError("damping must be a strictly positive finite float")
    groups = DEFAULT_TRIAD_GROUPS if triad_groups is None else triad_groups
    arr = np.asarray(masks, dtype=np.float64)
    squeeze = arr.ndim == 2
    if squeeze:
        arr = arr[None, :, :]
    if arr.ndim != 3:
        raise ValueError(f"expected shape (H, W) or (N, H, W), got {arr.shape}")
    _, height, width = arr.shape
    _validate_grid_shape(height, width, shells, groups)

    # Material fraction (1 = dielectric) and air fraction (0 = air).
    air = 1.0 - arr.mean(axis=(1, 2))
    spectrum = np.fft.fft2(arr, axes=(-2, -1)) / float(height * width)
    mag = np.abs(spectrum)

    out: dict[str, np.ndarray] = {
        "air": air,
        "air_sq": air * air,
    }
    for hx, hy in shells:
        orbit = _d4_shell_orbit(hx, hy)
        vals = np.stack([mag[:, gx % height, gy % width] for gx, gy in orbit], axis=1)
        out[f"s{hx}{hy}"] = vals.mean(axis=1)
    out["aniso10"] = np.abs(mag[:, 1 % height, 0] - mag[:, 0, 1 % width])

    for group_name, pairs in groups.items():
        b_amps = []
        b_reals = []
        b_phases = []
        for g1, g2 in pairs:
            f1 = spectrum[:, g1[0] % height, g1[1] % width]
            f2 = spectrum[:, g2[0] % height, g2[1] % width]
            f3 = spectrum[:, (g1[0] + g2[0]) % height, (g1[1] + g2[1]) % width]
            triple = f1 * f2 * np.conj(f3)
            triple_abs = np.abs(f1) * np.abs(f2) * np.abs(f3)
            b_amps.append(triple_abs)
            b_reals.append(triple.real)
            b_phases.append(triple.real / (triple_abs + damping))
        out[f"bamp_{group_name}"] = np.stack(b_amps, axis=1).mean(axis=1)
        out[f"breal_{group_name}"] = np.stack(b_reals, axis=1).mean(axis=1)
        out[f"bphase_{group_name}"] = np.stack(b_phases, axis=1).mean(axis=1)

    if squeeze:
        return {k: np.asarray(v[0], dtype=np.float64) for k, v in out.items()}
    return out


def soft_binarize_torch(
    x0: Any,
    *,
    temperature: float,
    mode: str = "soft",
) -> Any:
    """Map diffusion clean estimate x0 in [-1, 1] to dielectric fraction [0, 1].

    Parameters
    ----------
    mode:
        ``"soft"`` uses ``sigmoid(temperature * x0)``.
        ``"ste"`` uses hard ``(x0 > 0)`` in the forward pass and
        ``sigmoid(temperature * x0)`` gradient in the backward pass.
    """
    import torch

    if not math.isfinite(temperature) or temperature <= 0.0:
        raise ValueError("temperature must be positive and finite")
    soft = torch.sigmoid(float(temperature) * x0)
    if mode == "soft":
        return soft
    if mode == "ste":
        hard = (x0 > 0).to(dtype=x0.dtype)
        return hard + (soft - soft.detach())
    raise ValueError(f"unsupported binarization mode: {mode!r}")


def compute_spectral_features_torch(
    fraction: Any,
    *,
    shells: Sequence[tuple[int, int]] = DEFAULT_SHELLS,
    triad_groups: Mapping[str, Sequence[tuple[tuple[int, int], tuple[int, int]]]] | None = None,
    damping: float = 1e-5,
) -> dict[str, Any]:
    """Differentiable PyTorch counterpart of :func:`compute_spectral_features_numpy`.

    Accepts dielectric fraction tensors of shape ``(B, H, W)`` or ``(B, 1, H, W)``
    with values in ``[0, 1]`` (``1`` = dielectric, ``0`` = air).
    """
    import torch

    if not math.isfinite(damping) or damping <= 0.0:
        raise ValueError("damping must be a strictly positive finite float")
    groups = DEFAULT_TRIAD_GROUPS if triad_groups is None else triad_groups
    grid = fraction
    if grid.ndim == 4 and grid.shape[1] == 1:
        grid = grid[:, 0]
    if grid.ndim != 3:
        raise ValueError(f"expected shape (B, H, W) or (B, 1, H, W), got {tuple(fraction.shape)}")
    _, height, width = grid.shape
    _validate_grid_shape(height, width, shells, groups)

    # Promote to float64 if input is float64, otherwise float32 for speed & autograd stability.
    work_dtype = torch.float64 if grid.dtype == torch.float64 else torch.float32
    work = grid.to(dtype=work_dtype)
    air = 1.0 - work.mean(dim=(1, 2))
    spectrum = torch.fft.fft2(work, dim=(-2, -1)) / float(height * width)
    # Safe magnitude: eps inside sqrt avoids NaN backward at exactly zero Fourier mode.
    eps_mag = 1e-18 if work_dtype == torch.float64 else 1e-12
    mag = torch.sqrt(spectrum.real * spectrum.real + spectrum.imag * spectrum.imag + eps_mag)

    out: dict[str, Any] = {
        "air": air,
        "air_sq": air * air,
    }
    for hx, hy in shells:
        orbit = _d4_shell_orbit(hx, hy)
        vals = torch.stack([mag[:, gx % height, gy % width] for gx, gy in orbit], dim=1)
        out[f"s{hx}{hy}"] = vals.mean(dim=1)
    out["aniso10"] = torch.sqrt((mag[:, 1 % height, 0] - mag[:, 0, 1 % width]).square() + eps_mag)

    for group_name, pairs in groups.items():
        b_amps = []
        b_reals = []
        b_phases = []
        for g1, g2 in pairs:
            r1 = spectrum.real[:, g1[0] % height, g1[1] % width]
            i1 = spectrum.imag[:, g1[0] % height, g1[1] % width]
            r2 = spectrum.real[:, g2[0] % height, g2[1] % width]
            i2 = spectrum.imag[:, g2[0] % height, g2[1] % width]
            r3 = spectrum.real[:, (g1[0] + g2[0]) % height, (g1[1] + g2[1]) % width]
            i3 = spectrum.imag[:, (g1[0] + g2[0]) % height, (g1[1] + g2[1]) % width]
            # Re[(r1 + i i1)(r2 + i i2)(r3 - i i3)]
            p12_r = r1 * r2 - i1 * i2
            p12_i = r1 * i2 + i1 * r2
            triple_real = p12_r * r3 + p12_i * i3
            m1 = mag[:, g1[0] % height, g1[1] % width]
            m2 = mag[:, g2[0] % height, g2[1] % width]
            m3 = mag[:, (g1[0] + g2[0]) % height, (g1[1] + g2[1]) % width]
            triple_abs = m1 * m2 * m3
            b_amps.append(triple_abs)
            b_reals.append(triple_real)
            b_phases.append(triple_real / (triple_abs + float(damping)))
        out[f"bamp_{group_name}"] = torch.stack(b_amps, dim=1).mean(dim=1)
        out[f"breal_{group_name}"] = torch.stack(b_reals, dim=1).mean(dim=1)
        out[f"bphase_{group_name}"] = torch.stack(b_phases, dim=1).mean(dim=1)

    return out


def periodic_tv_loss_torch(fraction: Any, *, eps: float = 1e-6) -> Any:
    """Isotropic periodic total-variation smoothness penalty per sample."""
    import torch

    grid = fraction[:, 0] if (fraction.ndim == 4 and fraction.shape[1] == 1) else fraction
    dx = torch.roll(grid, shifts=-1, dims=1) - grid
    dy = torch.roll(grid, shifts=-1, dims=2) - grid
    return torch.sqrt(dx * dx + dy * dy + eps).mean(dim=(1, 2))


@dataclass(frozen=True)
class AnalyticLawSpec:
    """Serializable linear analytic law for bandgap width and center frequency.

    Stores frozen coefficients fitted on development splits along with feature
    standardization and trust-region radius ``R_b`` to guard against OOD
    reward hacking during diffusion guidance.
    """

    lower_band: int
    feature_names: tuple[str, ...]
    width_intercept: float
    width_coef: tuple[float, ...]
    center_intercept: float
    center_coef: tuple[float, ...]
    feature_mean: tuple[float, ...]
    feature_std: tuple[float, ...]
    trust_radius: float
    damping: float = 1e-5
    shells: tuple[tuple[int, int], ...] = DEFAULT_SHELLS
    triad_groups: dict[str, tuple[tuple[tuple[int, int], tuple[int, int]], ...]] = field(
        default_factory=lambda: dict(DEFAULT_TRIAD_GROUPS)
    )
    include_trispectrum: bool = False
    quad_groups: dict[str, tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...]] = field(
        default_factory=lambda: dict(DEFAULT_QUAD_GROUPS)
    )
    trispectrum_damping: float = 1e-6
    include_soft_topology: bool = False
    soft_topo_sharpness: float = 12.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        n = len(self.feature_names)
        if n == 0:
            raise ValueError("feature_names must be non-empty")
        for label, values in (
            ("width_coef", self.width_coef),
            ("center_coef", self.center_coef),
            ("feature_mean", self.feature_mean),
            ("feature_std", self.feature_std),
        ):
            if len(values) != n:
                raise ValueError(f"{label} length {len(values)} != feature_names length {n}")
        if not math.isfinite(self.trust_radius) or self.trust_radius <= 0:
            raise ValueError("trust_radius must be positive and finite")
        if any(not math.isfinite(s) or s <= 0 for s in self.feature_std):
            raise ValueError("feature_std entries must be positive and finite")

    def predict_numpy(
        self,
        masks: np.ndarray,
        *,
        active_features: Sequence[str] | None = None,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return ``(width_hat, center_hat, trust_distance)`` on NumPy arrays."""
        feats = compute_spectral_features_numpy(
            masks, shells=self.shells, triad_groups=self.triad_groups, damping=self.damping
        )
        if self.include_trispectrum:
            feats.update(
                compute_trispectrum_features_numpy(
                    masks, quad_groups=self.quad_groups, damping=self.trispectrum_damping
                )
            )
        if self.include_soft_topology:
            feats.update(
                compute_soft_minkowski_features_numpy(masks, sharpness=self.soft_topo_sharpness)
            )
        single = np.asarray(masks).ndim == 2
        names = self.feature_names
        if single:
            x = np.array([float(feats[k]) for k in names], dtype=np.float64)[None, :]
        else:
            x = np.column_stack([feats[k] for k in names]).astype(np.float64)
        w_coef = np.asarray(self.width_coef, dtype=np.float64)
        c_coef = np.asarray(self.center_coef, dtype=np.float64)
        if active_features is not None:
            active_set = set(active_features)
            mask = np.array([1.0 if name in active_set else 0.0 for name in names], dtype=np.float64)
            w_coef = w_coef * mask
            c_coef = c_coef * mask
        width = self.width_intercept + x @ w_coef
        center = self.center_intercept + x @ c_coef
        z = (x - np.asarray(self.feature_mean, dtype=np.float64)) / np.asarray(
            self.feature_std, dtype=np.float64
        )
        dist = np.linalg.norm(z, axis=1)
        if single:
            return width[0], center[0], dist[0]
        return width, center, dist

    def predict_torch(
        self,
        fraction: Any,
        *,
        active_features: Sequence[str] | None = None,
        phase_permutation: Sequence[int] | None = None,
    ) -> tuple[Any, Any, Any]:
        """Differentiable ``(width_hat, center_hat, trust_distance)`` in PyTorch."""
        import torch

        feats = compute_spectral_features_torch(
            fraction, shells=self.shells, triad_groups=self.triad_groups, damping=self.damping
        )
        if self.include_trispectrum:
            feats.update(
                compute_trispectrum_features_torch(
                    fraction, quad_groups=self.quad_groups, damping=self.trispectrum_damping
                )
            )
        if self.include_soft_topology:
            feats.update(
                compute_soft_minkowski_features_torch(fraction, sharpness=self.soft_topo_sharpness)
            )
        x = torch.stack([feats[k] for k in self.feature_names], dim=1)
        dtype, device = x.dtype, x.device
        w_coef = torch.tensor(self.width_coef, dtype=dtype, device=device)
        c_coef = torch.tensor(self.center_coef, dtype=dtype, device=device)
        if phase_permutation is not None:
            phase_idx = [
                i for i, name in enumerate(self.feature_names)
                if name.startswith(("breal_", "bphase_", "qreal_", "qphase_"))
            ]
            if len(phase_permutation) != len(phase_idx):
                raise ValueError("phase_permutation length must match phase feature count")
            perm = torch.tensor(phase_permutation, dtype=torch.long, device=device)
            w_orig = w_coef[phase_idx].clone()
            c_orig = c_coef[phase_idx].clone()
            w_coef[phase_idx] = w_orig[perm]
            c_coef[phase_idx] = c_orig[perm]
        if active_features is not None:
            active_set = set(active_features)
            mask = torch.tensor(
                [1.0 if name in active_set else 0.0 for name in self.feature_names],
                dtype=dtype,
                device=device,
            )
            w_coef = w_coef * mask
            c_coef = c_coef * mask
        width = float(self.width_intercept) + x @ w_coef
        center = float(self.center_intercept) + x @ c_coef
        mean = torch.tensor(self.feature_mean, dtype=dtype, device=device)
        std = torch.tensor(self.feature_std, dtype=dtype, device=device)
        z = (x - mean) / std
        dist = torch.sqrt((z * z).sum(dim=1) + 1e-12)
        return width, center, dist

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "lower_band": self.lower_band,
            "feature_names": list(self.feature_names),
            "width_intercept": float(self.width_intercept),
            "width_coef": [float(v) for v in self.width_coef],
            "center_intercept": float(self.center_intercept),
            "center_coef": [float(v) for v in self.center_coef],
            "feature_mean": [float(v) for v in self.feature_mean],
            "feature_std": [float(v) for v in self.feature_std],
            "trust_radius": float(self.trust_radius),
            "damping": float(self.damping),
            "shells": [list(s) for s in self.shells],
            "triad_groups": {
                k: [[list(g1), list(g2)] for g1, g2 in pairs]
                for k, pairs in self.triad_groups.items()
            },
            "metadata": self.metadata,
        }
        if self.include_trispectrum:
            payload["include_trispectrum"] = True
            payload["trispectrum_damping"] = float(self.trispectrum_damping)
            payload["quad_groups"] = {
                k: [[list(g1), list(g2), list(g3)] for g1, g2, g3 in quads]
                for k, quads in self.quad_groups.items()
            }
        if self.include_soft_topology:
            payload["include_soft_topology"] = True
            payload["soft_topo_sharpness"] = float(self.soft_topo_sharpness)
        return payload

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> "AnalyticLawSpec":
        raw_quads = payload.get("quad_groups", DEFAULT_QUAD_GROUPS)
        quad_groups = {
            str(k): tuple(
                ((int(g1[0]), int(g1[1])), (int(g2[0]), int(g2[1])), (int(g3[0]), int(g3[1])))
                for g1, g2, g3 in quads
            )
            for k, quads in raw_quads.items()
        }
        return cls(
            lower_band=int(payload["lower_band"]),
            feature_names=tuple(str(v) for v in payload["feature_names"]),
            width_intercept=float(payload["width_intercept"]),
            width_coef=tuple(float(v) for v in payload["width_coef"]),
            center_intercept=float(payload["center_intercept"]),
            center_coef=tuple(float(v) for v in payload["center_coef"]),
            feature_mean=tuple(float(v) for v in payload["feature_mean"]),
            feature_std=tuple(float(v) for v in payload["feature_std"]),
            trust_radius=float(payload["trust_radius"]),
            damping=float(payload.get("damping", 1e-5)),
            shells=tuple((int(a), int(b)) for a, b in payload.get("shells", DEFAULT_SHELLS)),
            triad_groups={
                str(k): tuple(((int(g1[0]), int(g1[1])), (int(g2[0]), int(g2[1]))) for g1, g2 in pairs)
                for k, pairs in payload.get("triad_groups", DEFAULT_TRIAD_GROUPS).items()
            },
            include_trispectrum=bool(payload.get("include_trispectrum", False)),
            quad_groups=quad_groups,
            trispectrum_damping=float(payload.get("trispectrum_damping", 1e-6)),
            include_soft_topology=bool(payload.get("include_soft_topology", False)),
            soft_topo_sharpness=float(payload.get("soft_topo_sharpness", 12.0)),
            metadata=dict(payload.get("metadata", {})),
        )

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, allow_nan=False) + "\n", encoding="utf8")

    @classmethod
    def load_json(cls, path: Path) -> "AnalyticLawSpec":
        return cls.from_dict(json.loads(path.read_text(encoding="utf8")))

"""3D photonic-crystal slab MPB guided-mode and light-cone verification adapter.

Supports both symmetric air-suspended silicon membranes (``zeven`` TE-like guided modes)
and asymmetric silicon-on-insulator (SOI on SiO2 BOX) slabs (full 3D vector modes with
mid-plane TE-like polarization classification and exact cladding light-cone filtering
following Johnson et al., Phys. Rev. B 60, 5751 (1999)).

Heavy Meep/MPB dependencies remain lazy-imported so CLI and unit checks stay lightweight.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
import hashlib
import math
import time
from typing import Any, Mapping

import numpy as np

from phc2d.solvers.mpb import _normalize_freqs, load_mpb_modules


@dataclass(frozen=True)
class Slab3dMpbConfig:
    """Configuration for 3D finite-thickness photonic-crystal slab MPB verification."""

    slab_thickness_over_a: float
    supercell_lz_over_a: float = 4.0
    epsilon_core: float = 12.1
    epsilon_hole: float = 1.0
    epsilon_substrate: float = 1.0
    epsilon_superstrate: float = 1.0
    resolution_xy: int = 24
    resolution_z: int = 24
    mesh_size: int = 3
    num_bands: int = 10
    band_guard_count: int = 2
    eigensolver_tolerance: float = 1.0e-6
    light_cone_margin: float = 1.0e-3
    te_fraction_threshold: float = 0.50

    def __post_init__(self) -> None:
        if not (0.0 < float(self.slab_thickness_over_a) < float(self.supercell_lz_over_a)):
            raise ValueError("0 < slab_thickness_over_a < supercell_lz_over_a required")
        if min(self.epsilon_core, self.epsilon_hole, self.epsilon_substrate, self.epsilon_superstrate) <= 0.0:
            raise ValueError("all dielectric constants must be strictly positive")
        if float(self.epsilon_core) <= max(float(self.epsilon_substrate), float(self.epsilon_superstrate)):
            raise ValueError("epsilon_core must exceed cladding permittivity for slab guiding")
        if min(int(self.resolution_xy), int(self.resolution_z), int(self.mesh_size), int(self.num_bands)) <= 0:
            raise ValueError("resolutions, mesh_size, and num_bands must be positive")
        if float(self.eigensolver_tolerance) <= 0.0 or float(self.light_cone_margin) < 0.0:
            raise ValueError("eigensolver_tolerance > 0 and light_cone_margin >= 0 required")

    @property
    def is_symmetric_cladding(self) -> bool:
        return abs(float(self.epsilon_substrate) - float(self.epsilon_superstrate)) <= 1.0e-9

    @property
    def cladding_index(self) -> float:
        return math.sqrt(max(float(self.epsilon_substrate), float(self.epsilon_superstrate)))

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> "Slab3dMpbConfig":
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass(frozen=True)
class Slab3dGuidedGapSummary:
    """Guided-mode band-gap evaluation below the 3D cladding light cone for one band pair."""

    lower_band_one_based: int
    upper_band_one_based: int
    guided_k_count_lower: int
    guided_k_count_upper: int
    lower_guided_max: float | None
    upper_guided_min: float | None
    upper_cone_crossing_min: float
    effective_upper_bound: float | None
    guided_signed_width: float | None
    guided_relative_gap: float
    survives_below_light_cone: bool
    failure_reason: str | None


@dataclass(frozen=True)
class Slab3dMpbResult:
    """Complete 3D slab dispersion, light-cone line, TE fractions, and guided gap audit."""

    k_points: np.ndarray
    frequencies: np.ndarray
    light_cone_frequencies: np.ndarray
    guided_mask: np.ndarray
    te_like_fractions: np.ndarray | None
    gap_summaries: dict[int, Slab3dGuidedGapSummary]
    runtime_s: float
    metadata: dict[str, Any]


def compute_cladding_light_cone_frequencies(
    k_points: Sequence[Sequence[float]],
    *,
    cladding_index: float,
) -> np.ndarray:
    """Compute dimensionless light-cone cutoff ``f_cone(k_par) = min_G ||k_par + G||_2 / n_clad``."""
    n_clad = float(cladding_index)
    if not math.isfinite(n_clad) or n_clad <= 0.0:
        raise ValueError("cladding_index must be finite and positive")
    pts = np.asarray(k_points, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[1] not in (2, 3) or len(pts) == 0 or not np.isfinite(pts).all():
        raise ValueError("k_points must be a finite array of shape [K, 2] or [K, 3]")
    k_xy = pts[:, :2]
    # Wrap to centered first Brillouin zone [-0.5, 0.5)^2 for minimum reciprocal distance.
    wrapped = np.mod(k_xy + 0.5, 1.0) - 0.5
    # Check neighboring G in {-1, 0, 1}^2 to handle zone boundaries identically.
    min_norm = np.full((len(wrapped),), np.inf, dtype=np.float64)
    for gx in (-1.0, 0.0, 1.0):
        for gy in (-1.0, 0.0, 1.0):
            cand = np.hypot(wrapped[:, 0] + gx, wrapped[:, 1] + gy)
            min_norm = np.minimum(min_norm, cand)
    return min_norm / n_clad


def summarize_guided_slab_gap(
    frequencies: np.ndarray,
    light_cone_frequencies: np.ndarray,
    *,
    lower_band_one_based: int,
    light_cone_margin: float = 1.0e-3,
    te_like_fractions: np.ndarray | None = None,
    te_fraction_threshold: float = 0.50,
) -> Slab3dGuidedGapSummary:
    """Evaluate the 3D slab guided-mode gap below the cladding light cone.

    For asymmetric slabs solved with full vector modes (where both quasi-TE and quasi-TM
    bound modes coexist), ``te_like_fractions`` filters to the TE-like guided branch before
    indexing ``(lower_band, lower_band + 1)`` at each wavevector.
    """
    freqs = np.asarray(frequencies, dtype=np.float64)
    cone = np.asarray(light_cone_frequencies, dtype=np.float64)
    if freqs.ndim != 2 or cone.ndim != 1 or len(freqs) != len(cone):
        raise ValueError("frequencies [K, B] and light_cone_frequencies [K] must align")
    lb = int(lower_band_one_based)
    if lb < 1:
        raise ValueError("lower_band_one_based must be >= 1")

    k_count, band_count = freqs.shape
    margin = float(light_cone_margin)

    lower_vals: list[float] = []
    upper_vals: list[float] = []
    cone_at_guided_lower: list[float] = []

    for k_idx in range(k_count):
        f_row = freqs[k_idx]
        if te_like_fractions is not None:
            te_row = np.asarray(te_like_fractions[k_idx], dtype=np.float64)
            selected = f_row[te_row >= float(te_fraction_threshold)]
        else:
            selected = f_row
        if len(selected) < lb:
            continue
        f_lo = float(selected[lb - 1])
        c_lim = float(cone[k_idx]) - margin
        if f_lo < c_lim:
            lower_vals.append(f_lo)
            cone_at_guided_lower.append(float(cone[k_idx]))
        if len(selected) >= lb + 1:
            f_hi = float(selected[lb])
            if f_hi < c_lim:
                upper_vals.append(f_hi)

    cone_min_all = float(np.max(cone))
    if not lower_vals:
        return Slab3dGuidedGapSummary(
            lower_band_one_based=lb,
            upper_band_one_based=lb + 1,
            guided_k_count_lower=0,
            guided_k_count_upper=len(upper_vals),
            lower_guided_max=None,
            upper_guided_min=min(upper_vals) if upper_vals else None,
            upper_cone_crossing_min=cone_min_all,
            effective_upper_bound=None,
            guided_signed_width=None,
            guided_relative_gap=0.0,
            survives_below_light_cone=False,
            failure_reason="lower_band_entirely_inside_light_cone",
        )
    if not upper_vals:
        return Slab3dGuidedGapSummary(
            lower_band_one_based=lb,
            upper_band_one_based=lb + 1,
            guided_k_count_lower=len(lower_vals),
            guided_k_count_upper=0,
            lower_guided_max=max(lower_vals),
            upper_guided_min=None,
            upper_cone_crossing_min=cone_min_all,
            effective_upper_bound=None,
            guided_signed_width=None,
            guided_relative_gap=0.0,
            survives_below_light_cone=False,
            failure_reason="upper_band_entirely_above_light_cone",
        )

    l_max = float(max(lower_vals))
    u_min = float(min(upper_vals))
    # Guided-mode band gap is bounded above by the lowest guided upper-band mode AND by the
    # maximum light-cone ceiling (above which no guided states exist anywhere in the BZ).
    eff_upper = min(u_min, cone_min_all)
    signed_w = eff_upper - l_max
    rel_gap = float(2.0 * signed_w / (eff_upper + l_max)) if signed_w > 0.0 and (eff_upper + l_max) > 0.0 else 0.0
    reason = None if signed_w > 0.0 else "guided_bands_overlap_below_light_cone"
    return Slab3dGuidedGapSummary(
        lower_band_one_based=lb,
        upper_band_one_based=lb + 1,
        guided_k_count_lower=len(lower_vals),
        guided_k_count_upper=len(upper_vals),
        lower_guided_max=l_max,
        upper_guided_min=u_min,
        upper_cone_crossing_min=cone_min_all,
        effective_upper_bound=eff_upper,
        guided_signed_width=signed_w,
        guided_relative_gap=rel_gap,
        survives_below_light_cone=bool(signed_w > 0.0),
        failure_reason=reason,
    )


def solve_slab3d_guided_bands_mpb(
    grid: np.ndarray,
    *,
    k_points: Sequence[Sequence[float]],
    config: Slab3dMpbConfig,
    band_pairs_lower_one_based: Sequence[int] = (1, 2, 3, 4, 5),
) -> Slab3dMpbResult:
    """Solve 3D SOI slab guided dispersion in MPB using fast C++ ``MaterialGrid``."""
    arr = np.asarray(grid)
    if arr.ndim != 2 or arr.shape[0] == 0 or arr.shape[0] != arr.shape[1]:
        raise ValueError("grid must be a nonempty square 2D array")
    if not np.isfinite(arr).all() or not np.isin(arr, (0, 1)).all():
        raise ValueError("grid must be finite and binary {0, 1}")

    pts = np.asarray(k_points, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[1] not in (2, 3) or len(pts) == 0:
        raise ValueError("k_points must have shape [K, 2] or [K, 3]")
    k_xy = pts[:, :2]

    mp, mpb = load_mpb_modules()
    started = time.perf_counter()

    side = int(arr.shape[0])
    material_yx = np.ascontiguousarray(arr.astype(np.uint8))
    lz = float(config.supercell_lz_over_a)
    half_h = 0.5 * float(config.slab_thickness_over_a)

    # Pre-allocate Medium instances once so MPB subpixel mesh callbacks do zero SWIG allocations.
    med_sup = mp.Medium(epsilon=float(config.epsilon_superstrate))
    med_sub = med_sup if config.is_symmetric_cladding else mp.Medium(epsilon=float(config.epsilon_substrate))
    core_media = (
        mp.Medium(epsilon=float(config.epsilon_hole)),
        mp.Medium(epsilon=float(config.epsilon_core)),
    )

    def slab_material(position: Any) -> Any:
        z = float(position.z)
        if z > half_h:
            return med_sup
        if z < -half_h:
            return med_sub
        x = (float(position.x) + 0.5) % 1.0
        y = (float(position.y) + 0.5) % 1.0
        iy = min(int(y * side), side - 1)
        ix = min(int(x * side), side - 1)
        return core_media[int(material_yx[iy, ix])]

    requested = int(config.num_bands)
    solved = requested + max(0, int(config.band_guard_count))
    if not config.is_symmetric_cladding:
        # Asymmetric slab mixes both polarizations; double solved bands so enough TE-like bands exist.
        solved = max(solved, 2 * requested + 2)

    mp_kpts = [mp.Vector3(float(kx), float(ky), 0.0) for kx, ky in k_xy]
    resolution = mp.Vector3(
        int(config.resolution_xy), int(config.resolution_xy), int(config.resolution_z)
    )
    mode_solver = mpb.ModeSolver(
        num_bands=solved,
        k_points=mp_kpts,
        geometry=[],
        geometry_lattice=mp.Lattice(size=mp.Vector3(1.0, 1.0, lz)),
        default_material=slab_material,
        resolution=resolution,
        mesh_size=int(config.mesh_size),
        tolerance=float(config.eigensolver_tolerance),
    )

    te_fractions: np.ndarray | None = None
    if config.is_symmetric_cladding:
        mode_solver.run_zeven()
        freqs_all = _normalize_freqs(
            np.asarray(mode_solver.all_freqs, dtype=np.float64),
            len(mp_kpts),
            solved,
            band_order_policy="frequency_ascending",
        )[:, :requested]
    else:
        te_rows: list[list[float]] = []

        def _measure_midplane_te(ms: Any, band_one_based: int) -> None:
            # At z=0 mid-plane of slab core, TE-like modes concentrate magnetic field in |Hz|^2
            # and electric field in in-plane |Ex|^2 + |Ey|^2.
            h_slice = np.asarray(
                ms.get_hfield(
                    band_one_based,
                    bloch_phase=False,
                ),
                dtype=np.complex128,
            )
            mid_z = h_slice.shape[2] // 2
            hx = h_slice[:, :, mid_z, 0]
            hy = h_slice[:, :, mid_z, 1]
            hz = h_slice[:, :, mid_z, 2]
            hz_e = float(np.sum(np.abs(hz) ** 2))
            htot_e = float(np.sum(np.abs(hx) ** 2 + np.abs(hy) ** 2 + np.abs(hz) ** 2))
            frac = hz_e / max(htot_e, 1.0e-18)
            te_rows[-1].append(frac)

        all_f_rows: list[list[float]] = []
        mode_solver.init_params(mp.NO_PARITY, True)
        for kp in mp_kpts:
            te_rows.append([])
            mode_solver.solve_kpoint(kp)
            all_f_rows.append(list(mode_solver.freqs))
            for b_idx in range(1, solved + 1):
                _measure_midplane_te(mode_solver, b_idx)

        freqs_all = _normalize_freqs(
            np.asarray(all_f_rows, dtype=np.float64),
            len(mp_kpts),
            solved,
            band_order_policy="frequency_ascending",
        )
        te_fractions = np.asarray(te_rows, dtype=np.float64)

    cone = compute_cladding_light_cone_frequencies(k_xy, cladding_index=config.cladding_index)
    guided_mask = freqs_all < (cone[:, None] - float(config.light_cone_margin))

    summaries: dict[int, Slab3dGuidedGapSummary] = {}
    for lb in band_pairs_lower_one_based:
        if int(lb) >= 1 and (
            (te_fractions is None and int(lb) + 1 <= freqs_all.shape[1])
            or (te_fractions is not None)
        ):
            summaries[int(lb)] = summarize_guided_slab_gap(
                freqs_all,
                cone,
                lower_band_one_based=int(lb),
                light_cone_margin=config.light_cone_margin,
                te_like_fractions=te_fractions,
                te_fraction_threshold=config.te_fraction_threshold,
            )

    runtime_s = time.perf_counter() - started
    grid_u8 = np.ascontiguousarray(arr.astype(np.uint8))
    metadata = {
        "solver_backend": "meep.mpb.ModeSolver_3d_slab",
        "solver_version": {
            "meep": str(getattr(mp, "__version__", "unknown")),
            "mpb": str(getattr(mpb, "__version__", "unknown")),
        },
        "parity_mode": "zeven_symmetric_te" if config.is_symmetric_cladding else "full_vector_midplane_te_classified",
        "cladding_index": config.cladding_index,
        "max_bz_light_cone_frequency": float(np.max(cone)),
        "grid_shape": list(grid_u8.shape),
        "grid_sha256": hashlib.sha256(grid_u8.tobytes()).hexdigest(),
        "slab_config": asdict(config),
    }
    return Slab3dMpbResult(
        k_points=k_xy,
        frequencies=freqs_all.astype(np.float64),
        light_cone_frequencies=cone,
        guided_mask=guided_mask,
        te_like_fractions=te_fractions,
        gap_summaries=summaries,
        runtime_s=runtime_s,
        metadata=metadata,
    )


__all__ = [
    "Slab3dGuidedGapSummary",
    "Slab3dMpbConfig",
    "Slab3dMpbResult",
    "compute_cladding_light_cone_frequencies",
    "solve_slab3d_guided_bands_mpb",
    "summarize_guided_slab_gap",
]

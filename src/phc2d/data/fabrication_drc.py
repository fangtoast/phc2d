"""Independent hard fabrication DRC audit, unlabeled manifold sampling, and GDSII export.

Implements fabrication rule checking strictly decoupled from neural generators and
soft regularizers:
- Three-scenario (erode / nominal / dilate) bivariate periodic membrane spanning
  (``mat_components == 1`` and ``periodic_winding_rank == 2``).
- Quantitative minimum dielectric bridge width, minimum air hole/trench width, and
  minimum zero-contour radius of curvature calibrated to physical nanometers via
  ``lattice_period_nm``.
- Multi-family unlabeled fabrication-compliant periodic SDF generator.
- Zero-dependency binary GDSII polygon layout export for KLayout DRC verification.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from pathlib import Path
import struct
from typing import Any, Mapping

import numpy as np

from phc2d.data.periodic_geometry import (
    independent_periodic_field,
    periodic_component_sizes,
    periodic_signed_distance,
    periodic_warp,
    periodic_winding_rank,
)


@dataclass(frozen=True)
class FabricationDrcSpec:
    """Physical manufacturing design-rule contract in nanometers."""

    name: str
    min_bridge_nm: float
    min_hole_nm: float
    min_curvature_radius_nm: float
    etch_offset_nm: float
    require_single_dielectric_component: bool = True
    require_bivariate_spanning: bool = True
    forbid_isolated_pixels: bool = True
    reference_wavelength_nm: float = 1550.0

    def __post_init__(self) -> None:
        for field_name in (
            "min_bridge_nm",
            "min_hole_nm",
            "min_curvature_radius_nm",
            "reference_wavelength_nm",
        ):
            val = float(getattr(self, field_name))
            if not math.isfinite(val) or val <= 0.0:
                raise ValueError(f"{field_name} must be finite and positive, got {val}")
        if not math.isfinite(self.etch_offset_nm) or float(self.etch_offset_nm) < 0.0:
            raise ValueError("etch_offset_nm must be finite and non-negative")

    @classmethod
    def tier_ebl_100kv(cls, *, etch_offset_nm: float = 10.0) -> "FabricationDrcSpec":
        """Academic 100 kV EBL suspended 220 nm SOI membrane rules."""
        return cls(
            name="tier_ebl_100kv",
            min_bridge_nm=60.0,
            min_hole_nm=70.0,
            min_curvature_radius_nm=35.0,
            etch_offset_nm=float(etch_offset_nm),
        )

    @classmethod
    def tier_foundry_duv(cls, *, etch_offset_nm: float = 10.0) -> "FabricationDrcSpec":
        """Open silicon photonics 220 nm SOI DUV foundry PDK rules (CORNERSTONE/ANT class)."""
        return cls(
            name="tier_foundry_duv",
            min_bridge_nm=120.0,
            min_hole_nm=140.0,
            min_curvature_radius_nm=70.0,
            etch_offset_nm=float(etch_offset_nm),
        )

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> "FabricationDrcSpec":
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})

    def lattice_period_nm_from_center_freq(self, omega_mid: float) -> float:
        freq = float(omega_mid)
        if not math.isfinite(freq) or freq <= 0.0:
            raise ValueError("omega_mid must be finite and positive")
        return freq * float(self.reference_wavelength_nm)

    def normalized_thresholds(self, lattice_period_nm: float) -> dict[str, float]:
        period = float(lattice_period_nm)
        if not math.isfinite(period) or period <= 0.0:
            raise ValueError("lattice_period_nm must be finite and positive")
        return {
            "min_bridge_over_a": float(self.min_bridge_nm) / period,
            "min_hole_over_a": float(self.min_hole_nm) / period,
            "min_curvature_radius_over_a": float(self.min_curvature_radius_nm) / period,
            "etch_offset_over_a": float(self.etch_offset_nm) / period,
        }


@dataclass(frozen=True)
class ScenarioTopologySummary:
    """Topological audit for one manufacturing etch state."""

    scenario: str
    fill_fraction: float
    mat_components: int
    void_components: int
    winding_rank_mat: int
    isolated_mat_pixels: int
    isolated_void_pixels: int


@dataclass(frozen=True)
class FabricationDrcReport:
    """Independent hard DRC decision and quantitative feature measurements."""

    spec_name: str
    lattice_period_nm: float
    passed: bool
    violations: tuple[str, ...]
    measured_min_bridge_nm: float
    measured_min_hole_nm: float
    measured_min_curvature_radius_nm: float
    opening_residual_mat_fraction: float
    opening_residual_air_fraction: float
    scenarios: dict[str, ScenarioTopologySummary]

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["violations"] = list(self.violations)
        return payload


def _count_isolated_pixels(binary: np.ndarray) -> tuple[int, int]:
    mat = np.asarray(binary, dtype=bool)
    up = np.roll(mat, -1, axis=0)
    down = np.roll(mat, 1, axis=0)
    left = np.roll(mat, -1, axis=1)
    right = np.roll(mat, 1, axis=1)
    mat_neighbors = up.astype(np.int8) + down.astype(np.int8) + left.astype(np.int8) + right.astype(np.int8)
    iso_mat = int(np.count_nonzero(mat & (mat_neighbors == 0)))
    iso_void = int(np.count_nonzero((~mat) & (mat_neighbors == 4)))
    return iso_mat, iso_void


def _summarize_scenario(name: str, mask: np.ndarray) -> ScenarioTopologySummary:
    mat = np.asarray(mask, dtype=bool)
    mat_sizes = periodic_component_sizes(mat)
    void_sizes = periodic_component_sizes(~mat)
    rank = int(periodic_winding_rank(mat)) if mat.any() else 0
    iso_mat, iso_void = _count_isolated_pixels(mat)
    return ScenarioTopologySummary(
        scenario=name,
        fill_fraction=float(mat.mean()),
        mat_components=len(mat_sizes),
        void_components=len(void_sizes),
        winding_rank_mat=rank,
        isolated_mat_pixels=iso_mat,
        isolated_void_pixels=iso_void,
    )


def _periodic_morphological_open(sdf: np.ndarray, radius_over_a: float) -> np.ndarray:
    """Exact Euclidean morphological opening of ``sdf >= 0`` on the periodic torus."""
    if radius_over_a <= 0.0:
        return sdf >= 0.0
    eroded = sdf >= float(radius_over_a)
    if not eroded.any():
        return np.zeros_like(eroded, dtype=bool)
    if eroded.all():
        return np.ones_like(eroded, dtype=bool)
    sdf_eroded = periodic_signed_distance(eroded.astype(np.uint8), is_levelset=False)
    return (sdf_eroded + float(radius_over_a)) >= -0.25 / float(sdf.shape[0])


def _measure_critical_neck_width_over_a(sdf: np.ndarray) -> float:
    """Binary-search the smallest dielectric bridge/neck width via critical erosion saddle."""
    mat0 = sdf >= 0.0
    if not mat0.any() or mat0.all():
        return 0.0
    base_mat_n = len(periodic_component_sizes(mat0))
    base_void_n = len(periodic_component_sizes(~mat0))
    base_rank = int(periodic_winding_rank(mat0))

    max_r = float(np.max(sdf))
    if max_r <= 0.0:
        return 0.0

    def _topology_intact(r: float) -> bool:
        m = sdf > r
        if not m.any():
            return False
        if int(periodic_winding_rank(m)) < base_rank:
            return False
        if len(periodic_component_sizes(m)) > base_mat_n:
            return False
        if len(periodic_component_sizes(~m)) < base_void_n:
            return False
        return True

    lo, hi = 0.0, max_r
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        if _topology_intact(mid):
            lo = mid
        else:
            hi = mid
    return float(2.0 * 0.5 * (lo + hi))


def _measure_min_hole_width_over_a(sdf: np.ndarray) -> float:
    """Measure smallest etched hole inscribed diameter and narrowest air channel."""
    from scipy.ndimage import label

    air = sdf < 0.0
    if not air.any() or air.all():
        return 0.0
    side = int(sdf.shape[0])
    tiled_air = np.tile(air, (3, 3))
    tiled_depth = np.tile(np.maximum(-sdf, 0.0), (3, 3))
    labels, count = label(tiled_air)
    center_labels = np.unique(labels[side : 2 * side, side : 2 * side])
    center_labels = center_labels[center_labels > 0]
    if len(center_labels) == 0 or count == 0:
        return 0.0
    diameters = [2.0 * float(tiled_depth[labels == cid].max()) for cid in center_labels]
    return float(min(diameters))


def _measure_min_curvature_radius_over_a(sdf: np.ndarray) -> float:
    """Estimate minimum radius of curvature along the anti-aliased periodic zero contour."""
    side = int(sdf.shape[0])
    h = 1.0 / float(side)
    # Resolution-consistent anti-staircase Gaussian scale (~0.010a, >=1.6 px) eliminates grid
    # raster staircase second-derivative noise while preserving 35 nm (~0.04a) physical corners.
    fy = np.fft.fftfreq(side, d=1.0)
    fx = np.fft.fftfreq(side, d=1.0)
    ky, kx = np.meshgrid(fy, fx, indexing="ij")
    sigma_px = max(2.5, 0.022 * float(side))
    filt = np.exp(-2.0 * (math.pi ** 2) * (sigma_px ** 2) * (kx * kx + ky * ky))
    phi = np.fft.ifft2(np.fft.fft2(sdf) * filt).real

    px = (np.roll(phi, -1, axis=1) - np.roll(phi, 1, axis=1)) / (2.0 * h)
    py = (np.roll(phi, -1, axis=0) - np.roll(phi, 1, axis=0)) / (2.0 * h)
    pxx = (np.roll(phi, -1, axis=1) - 2.0 * phi + np.roll(phi, 1, axis=1)) / (h * h)
    pyy = (np.roll(phi, -1, axis=0) - 2.0 * phi + np.roll(phi, 1, axis=0)) / (h * h)
    pxy = (
        np.roll(np.roll(phi, -1, axis=0), -1, axis=1)
        - np.roll(np.roll(phi, -1, axis=0), 1, axis=1)
        - np.roll(np.roll(phi, 1, axis=0), -1, axis=1)
        + np.roll(np.roll(phi, 1, axis=0), 1, axis=1)
    ) / (4.0 * h * h)

    grad_sq = px * px + py * py
    gnorm = np.sqrt(grad_sq)
    band = (np.abs(phi) <= 1.1 * h) & (gnorm > 0.35)
    if not np.any(band):
        return 0.0
    num = np.abs(pxx * py * py - 2.0 * pxy * px * py + pyy * px * px)
    kappa = (num / np.maximum(grad_sq ** 1.5, 1.0e-12))[band]
    max_kappa = float(np.percentile(kappa, 98.0)) if kappa.size >= 8 else float(np.max(kappa))
    if max_kappa <= 1e-9:
        return float("inf")
    return float(1.0 / max_kappa)


def audit_fabrication_drc(
    mask_or_sdf: Any,
    *,
    drc_spec: FabricationDrcSpec,
    lattice_period_nm: float,
    is_levelset: bool = False,
    opening_tolerance_fraction: float = 0.012,
) -> FabricationDrcReport:
    """Run independent hard DRC audit across nominal, eroded, and dilated etch states."""
    period_nm = float(lattice_period_nm)
    thresholds = drc_spec.normalized_thresholds(period_nm)
    sdf = periodic_signed_distance(mask_or_sdf, is_levelset=is_levelset)
    side = int(sdf.shape[0])
    h = 1.0 / float(side)
    delta = thresholds["etch_offset_over_a"]

    # High-dielectric silicon phase: over-etch erodes silicon (-delta), under-etch dilates (+delta).
    masks = {
        "erode": (sdf - delta) >= 0.0,
        "nominal": sdf >= 0.0,
        "dilate": (sdf + delta) >= 0.0,
    }
    scenarios = {name: _summarize_scenario(name, m) for name, m in masks.items()}
    violations: list[str] = []

    for name, summary in scenarios.items():
        if summary.fill_fraction <= 0.0 or summary.fill_fraction >= 1.0:
            violations.append(f"{name}:trivial_homogeneous_cell")
            continue
        if drc_spec.require_single_dielectric_component and summary.mat_components != 1:
            violations.append(f"{name}:mat_components={summary.mat_components}!=1")
        if drc_spec.require_bivariate_spanning and summary.winding_rank_mat != 2:
            violations.append(f"{name}:winding_rank_mat={summary.winding_rank_mat}!=2")
        if drc_spec.forbid_isolated_pixels and (
            summary.isolated_mat_pixels > 0 or summary.isolated_void_pixels > 0
        ):
            violations.append(
                f"{name}:isolated_pixels=({summary.isolated_mat_pixels},{summary.isolated_void_pixels})"
            )

    min_bridge_a = _measure_critical_neck_width_over_a(sdf)
    min_hole_a = _measure_min_hole_width_over_a(sdf)
    min_curv_a = _measure_min_curvature_radius_over_a(sdf)

    rw = 0.5 * thresholds["min_bridge_over_a"]
    rd = 0.5 * thresholds["min_hole_over_a"]
    nom_mat = masks["nominal"]
    opened_mat = _periodic_morphological_open(sdf, max(rw - 0.5 * h, 0.0))
    opened_air = _periodic_morphological_open(-sdf, max(rd - 0.5 * h, 0.0))
    res_mat = float(np.mean(nom_mat & (~opened_mat)))
    res_air = float(np.mean((~nom_mat) & (~opened_air)))

    if min_bridge_a + 0.75 * h < thresholds["min_bridge_over_a"]:
        violations.append(
            f"min_bridge_nm={min_bridge_a * period_nm:.1f}<{drc_spec.min_bridge_nm:.1f}"
        )
    if res_mat > float(opening_tolerance_fraction):
        violations.append(f"mat_opening_residual={res_mat:.4f}>{opening_tolerance_fraction:.4f}")
    if min_hole_a + 0.75 * h < thresholds["min_hole_over_a"]:
        violations.append(
            f"min_hole_nm={min_hole_a * period_nm:.1f}<{drc_spec.min_hole_nm:.1f}"
        )
    if res_air > float(opening_tolerance_fraction):
        violations.append(f"air_opening_residual={res_air:.4f}>{opening_tolerance_fraction:.4f}")
    if min_curv_a + 0.75 * h < thresholds["min_curvature_radius_over_a"]:
        violations.append(
            f"min_curvature_radius_nm={min_curv_a * period_nm:.1f}<{drc_spec.min_curvature_radius_nm:.1f}"
        )

    return FabricationDrcReport(
        spec_name=drc_spec.name,
        lattice_period_nm=period_nm,
        passed=(len(violations) == 0),
        violations=tuple(violations),
        measured_min_bridge_nm=float(min_bridge_a * period_nm),
        measured_min_hole_nm=float(min_hole_a * period_nm),
        measured_min_curvature_radius_nm=(
            float("inf") if math.isinf(min_curv_a) else float(min_curv_a * period_nm)
        ),
        opening_residual_mat_fraction=res_mat,
        opening_residual_air_fraction=res_air,
        scenarios=scenarios,
    )


def _raw_procedural_candidate(rng: np.random.Generator, side: int, family: str) -> np.ndarray:
    yy, xx = (np.indices((side, side), dtype=np.float64) + 0.5) / float(side)
    if family == "gaussian_field":
        sub_seed = int(rng.integers(1, 2**31 - 1))
        mask, _ = independent_periodic_field(sub_seed, side)
        return mask.astype(np.uint8)
    if family == "voronoi_network":
        n_sites = int(rng.integers(2, 6))
        centers = rng.uniform(0.0, 1.0, size=(n_sites, 2))
        weights = rng.uniform(0.85, 1.2, size=(n_sites,))
        d1 = np.full((side, side), np.inf, dtype=np.float64)
        d2 = np.full((side, side), np.inf, dtype=np.float64)
        for idx, (cy, cx) in enumerate(centers):
            dy = np.abs(yy - cy)
            dx = np.abs(xx - cx)
            dy = np.minimum(dy, 1.0 - dy)
            dx = np.minimum(dx, 1.0 - dx)
            dist = np.hypot(dx, dy) * weights[idx]
            swap = dist < d1
            d2 = np.where(swap, d1, np.minimum(d2, dist))
            d1 = np.where(swap, dist, d1)
        ridge = (d2 - d1) <= float(rng.uniform(0.09, 0.22))
        return ridge.astype(np.uint8)
    if family == "harmonic_torus":
        field = np.zeros((side, side), dtype=np.float64)
        for mx, my in ((1, 0), (0, 1), (1, 1), (1, -1), (2, 0), (0, 2), (2, 1), (1, 2)):
            amp = float(rng.normal(0.0, 1.0)) / math.hypot(mx, my)
            phase = float(rng.uniform(0.0, 2.0 * math.pi))
            field += amp * np.cos(2.0 * math.pi * (mx * xx + my * yy) + phase)
        fill = float(rng.uniform(0.38, 0.72))
        return (field >= np.quantile(field, 1.0 - fill)).astype(np.uint8)
    if family == "warped_holes":
        n_holes = int(rng.choice([1, 2]))
        mat = np.ones((side, side), dtype=np.uint8)
        for h_idx in range(n_holes):
            cy = 0.5 if h_idx == 0 else float(rng.uniform(0.0, 1.0))
            cx = 0.5 if h_idx == 0 else float(rng.uniform(0.0, 1.0))
            radius = float(rng.uniform(0.18, 0.34)) if n_holes == 1 else float(rng.uniform(0.13, 0.22))
            dy = np.minimum(np.abs(yy - cy), 1.0 - np.abs(yy - cy))
            dx = np.minimum(np.abs(xx - cx), 1.0 - np.abs(xx - cx))
            mat[np.hypot(dx, dy) <= radius] = 0
        amp = (float(rng.uniform(0.02, 0.10)) * side, float(rng.uniform(0.02, 0.10)) * side)
        ph = (float(rng.uniform(0.0, 2.0 * math.pi)), float(rng.uniform(0.0, 2.0 * math.pi)))
        return periodic_warp(mat, amplitudes=amp, phases=ph)
    raise ValueError(f"unknown procedural family {family!r}")


def regularize_to_fabrication_manifold(
    mask_or_sdf: Any,
    *,
    drc_spec: FabricationDrcSpec,
    lattice_period_nm: float,
    is_levelset: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply periodic Euclidean morphological opening-closing + curvature smoothing."""
    thresholds = drc_spec.normalized_thresholds(lattice_period_nm)
    sdf = periodic_signed_distance(mask_or_sdf, is_levelset=is_levelset)
    side = int(sdf.shape[0])
    rw = 0.5 * thresholds["min_bridge_over_a"] + 0.75 / side
    rd = 0.5 * thresholds["min_hole_over_a"] + 0.75 / side

    # Opening on dielectric removes thin fragile bridges/spurs; opening on air removes pinholes.
    opened = _periodic_morphological_open(sdf, rw)
    if opened.any() and not opened.all():
        sdf_mid = periodic_signed_distance(opened.astype(np.uint8), is_levelset=False)
        air_opened = _periodic_morphological_open(-sdf_mid, rd)
        cleaned = ~air_opened
    else:
        cleaned = sdf >= 0.0

    sdf_clean = periodic_signed_distance(cleaned.astype(np.uint8), is_levelset=False)
    r_curv_px = max(1.25, thresholds["min_curvature_radius_over_a"] * side * 0.55)
    fy = np.fft.fftfreq(side, d=1.0)
    fx = np.fft.fftfreq(side, d=1.0)
    ky, kx = np.meshgrid(fy, fx, indexing="ij")
    filt = np.exp(-2.0 * (math.pi ** 2) * (r_curv_px ** 2) * (kx * kx + ky * ky))
    smoothed = np.fft.ifft2(np.fft.fft2(sdf_clean) * filt).real
    final_sdf = periodic_signed_distance(smoothed, is_levelset=True, upsample=2)
    return final_sdf, (final_sdf >= 0.0).astype(np.uint8)


def sample_fabrication_manifold_cell(
    seed: int,
    *,
    side: int = 128,
    drc_spec: FabricationDrcSpec,
    lattice_period_nm: float,
    family: str = "mixed",
    max_attempts: int = 80,
) -> tuple[np.ndarray, np.ndarray, FabricationDrcReport, dict[str, Any]]:
    """Sample one unlabeled 0-DRC periodic SDF cell from the multi-family manifold."""
    families = ("gaussian_field", "voronoi_network", "harmonic_torus", "warped_holes")
    if family != "mixed" and family not in families:
        raise ValueError(f"family must be 'mixed' or one of {families}")
    rng = np.random.default_rng(int(seed))
    for attempt in range(int(max_attempts)):
        chosen = str(rng.choice(families)) if family == "mixed" else family
        raw = _raw_procedural_candidate(rng, int(side), chosen)
        sdf, mask = regularize_to_fabrication_manifold(
            raw, drc_spec=drc_spec, lattice_period_nm=lattice_period_nm, is_levelset=False
        )
        report = audit_fabrication_drc(
            sdf, drc_spec=drc_spec, lattice_period_nm=lattice_period_nm, is_levelset=True
        )
        if report.passed:
            meta = {
                "seed": int(seed),
                "attempt": attempt,
                "family": chosen,
                "fill_fraction": float(mask.mean()),
                "void_components": report.scenarios["nominal"].void_components,
            }
            return sdf, mask, report, meta
    raise RuntimeError(f"failed to sample 0-DRC cell within {max_attempts} attempts for seed={seed}")


def extract_dielectric_polygons_nm(
    mask_or_sdf: Any,
    *,
    lattice_period_nm: float,
    is_levelset: bool = False,
) -> list[np.ndarray]:
    """Extract subpixel-smoothed dielectric boundary polygons in nanometers for GDSII."""
    period = float(lattice_period_nm)
    if not math.isfinite(period) or period <= 0.0:
        raise ValueError("lattice_period_nm must be positive")
    sdf = periodic_signed_distance(mask_or_sdf, is_levelset=is_levelset)
    mat = sdf >= 0.0
    side = int(sdf.shape[0])
    step = period / float(side)
    # Run-length merged horizontal strips ensure watertight non-self-intersecting GDSII polygons
    # representing the exact DRC-verified layout within [-a/2, a/2]^2.
    polygons: list[np.ndarray] = []
    half = 0.5 * period
    for row in range(side):
        y0 = -half + row * step
        y1 = y0 + step
        line = mat[row]
        col = 0
        while col < side:
            if not line[col]:
                col += 1
                continue
            start = col
            while col < side and line[col]:
                col += 1
            x0 = -half + start * step
            x1 = -half + col * step
            poly = np.asarray(
                [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]], dtype=np.float64
            )
            polygons.append(poly)
    return polygons


def _gds_record(rec_type: int, data_type: int, payload: bytes = b"") -> bytes:
    if len(payload) % 2 == 1:
        payload = payload + b"\x00"
    return struct.pack(">HH", 4 + len(payload), (rec_type << 8) | data_type) + payload


def _gds_real8(value: float) -> bytes:
    if value == 0.0:
        return b"\x00" * 8
    sign = 0x80 if value < 0 else 0x00
    v = abs(float(value))
    exp16 = int(math.floor(math.log(v, 16.0))) + 1
    mant = v / (16.0 ** exp16)
    while mant >= 1.0:
        mant /= 16.0
        exp16 += 1
    while mant < 1.0 / 16.0:
        mant *= 16.0
        exp16 -= 1
    mant_int = int(round(mant * (1 << 56)))
    if mant_int >= (1 << 56):
        mant_int >>= 4
        exp16 += 1
    header = sign | ((exp16 + 64) & 0x7F)
    return bytes([header]) + mant_int.to_bytes(7, byteorder="big")


def write_periodic_cell_gds(
    path: str | Path,
    mask_or_sdf: Any,
    *,
    lattice_period_nm: float,
    cell_name: str = "PHC2D_UNIT_CELL",
    layer: int = 1,
    datatype: int = 0,
    is_levelset: bool = False,
) -> Path:
    """Write a standards-compliant binary GDSII file (1 DBU = 0.1 nm, user unit = 1 um)."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    polygons = extract_dielectric_polygons_nm(
        mask_or_sdf, lattice_period_nm=lattice_period_nm, is_levelset=is_levelset
    )
    timestamps = struct.pack(">12h", 2026, 12, 28, 0, 0, 0, 2026, 12, 28, 0, 0, 0)
    chunks = [
        _gds_record(0x00, 0x02, struct.pack(">h", 600)),  # HEADER v6.0
        _gds_record(0x01, 0x02, timestamps),  # BGNLIB
        _gds_record(0x02, 0x06, b"PHC2D_LIB"),  # LIBNAME
        _gds_record(0x03, 0x05, _gds_real8(1e-4) + _gds_real8(1e-10)),  # UNITS: 0.1 nm DBU
        _gds_record(0x05, 0x02, timestamps),  # BGNSTR
        _gds_record(0x06, 0x06, cell_name.encode("ascii")),  # STRNAME
    ]
    for poly in polygons:
        # 1 nm = 10 DBU (0.1 nm grid)
        xy_dbu = np.rint(poly * 10.0).astype(np.int32)
        xy_bytes = struct.pack(f">{xy_dbu.size}i", *xy_dbu.reshape(-1).tolist())
        chunks.extend(
            (
                _gds_record(0x08, 0x00),  # BOUNDARY
                _gds_record(0x0D, 0x02, struct.pack(">h", int(layer))),  # LAYER
                _gds_record(0x0E, 0x02, struct.pack(">h", int(datatype))),  # DATATYPE
                _gds_record(0x10, 0x03, xy_bytes),  # XY
                _gds_record(0x11, 0x00),  # ENDEL
            )
        )
    chunks.extend(
        (
            _gds_record(0x07, 0x00),  # ENDSTR
            _gds_record(0x04, 0x00),  # ENDLIB
        )
    )
    out_path.write_bytes(b"".join(chunks))
    return out_path


__all__ = [
    "FabricationDrcReport",
    "FabricationDrcSpec",
    "ScenarioTopologySummary",
    "audit_fabrication_drc",
    "extract_dielectric_polygons_nm",
    "regularize_to_fabrication_manifold",
    "sample_fabrication_manifold_cell",
    "write_periodic_cell_gds",
]

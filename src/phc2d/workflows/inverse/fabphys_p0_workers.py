"""Parallel solver workers and geometry helpers for EXP-INV-943 (Line A Phase P0).

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import os
from typing import Any

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.periodic_geometry import (
    periodic_d4_matches,
    periodic_d4_reference_index,
    periodic_signed_distance,
)
from phc2d.physics.anisotropic_bloch_pwe import fold_time_reversal_kpoints
from phc2d.physics.common_gap import decompose_nested_common_gap
from phc2d.solvers.full_cell import (
    FullCellMpbBandSolverConfig,
    solve_bands_for_periodic_binary_grid_mpb,
)
from phc2d.solvers.slab3d_mpb import Slab3dMpbConfig, solve_slab3d_guided_bands_mpb


def upsample_binary_grid(mask: np.ndarray, target_side: int) -> np.ndarray:
    """Integer block-repeat upsampling preserving exact cell-boundary alignment."""
    side = int(mask.shape[0])
    if side == target_side:
        return mask.astype(np.uint8, copy=True)
    if target_side % side != 0:
        raise ValueError(f"target_side={target_side} must be an integer multiple of {side}")
    factor = target_side // side
    return np.repeat(np.repeat(mask.astype(np.uint8), factor, axis=0), factor, axis=1)


def build_classical_template(kind: str, param: Any, side: int) -> tuple[str, np.ndarray]:
    """Construct square-lattice classical circle, square, bridged-ring, dual-circle, or vein cells."""
    yy, xx = (np.indices((side, side), dtype=np.float64) + 0.5) / float(side) - 0.5
    if kind == "circle":
        r = float(param)
        return f"circle_r{r:.2f}", (np.hypot(xx, yy) >= r).astype(np.uint8)
    if kind == "square":
        hw = float(param)
        return f"square_hw{hw:.2f}", (np.maximum(np.abs(xx), np.abs(yy)) >= hw).astype(np.uint8)
    if kind == "bridged_ring":
        ro = float(param["r_outer"])
        ri = float(param["r_inner"])
        bw = float(param["bridge_width"])
        rad = np.hypot(xx, yy)
        annular_air = (rad >= ri) & (rad <= ro)
        bridge = (np.abs(xx) <= 0.5 * bw) | (np.abs(yy) <= 0.5 * bw)
        mat = (~annular_air) | bridge
        return f"ring_ro{ro:.2f}_ri{ri:.2f}_bw{bw:.2f}", mat.astype(np.uint8)
    if kind == "dual_circle":
        r_center = float(param["r_center"])
        r_corner = float(param["r_corner"])
        d_center = np.hypot(xx, yy)
        dx_c = 0.5 - np.abs(xx)
        dy_c = 0.5 - np.abs(yy)
        d_corner = np.hypot(dx_c, dy_c)
        mat = (d_center >= r_center) & (d_corner >= r_corner)
        return f"dual_rc{r_center:.2f}_rk{r_corner:.2f}", mat.astype(np.uint8)
    if kind == "diagonal_vein":
        w_orth = float(param.get("w_orth", 0.0))
        w_diag = float(param["w_diag"])
        # Periodic distance to x+y = integer and x-y = integer diagonals on [-0.5, 0.5]^2.
        s1 = (xx + yy) - np.rint(xx + yy)
        s2 = (xx - yy) - np.rint(xx - yy)
        diag = (np.abs(s1) / np.sqrt(2.0) <= 0.5 * w_diag) | (np.abs(s2) / np.sqrt(2.0) <= 0.5 * w_diag)
        orth = (np.abs(xx) <= 0.5 * w_orth) | (np.abs(yy) <= 0.5 * w_orth) if w_orth > 0.0 else False
        mat = diag | orth
        return f"vein_wd{w_diag:.2f}_wo{w_orth:.2f}", np.asarray(mat, dtype=np.uint8)
    raise ValueError(f"unknown classical template kind {kind!r}")


def folded_bz_with_trim(k_grid_side: int) -> np.ndarray:
    """Return time-reversal-unique full-BZ wavevectors augmented with exact TRIM points."""
    k_full, _ = build_full_bz_grid(int(k_grid_side))
    k_tr, _, _, _ = fold_time_reversal_kpoints(k_full)
    trim = np.asarray([[0.0, 0.0], [0.5, 0.0], [0.0, 0.5], [0.5, 0.5]], dtype=np.float64)
    merged = {tuple(np.round(pt, 8)): pt for pt in np.vstack([k_tr, trim])}
    return np.asarray([merged[k] for k in sorted(merged)], dtype=np.float64)


def solve_2d_three_scenario_worker(task: dict[str, Any]) -> dict[str, Any]:
    """Solve eroded, nominal, and dilated 2D TE MPB spectra and decompose common-gap drift."""
    os.environ["OMP_NUM_THREADS"] = "1"
    mask = np.asarray(task["mask"], dtype=np.uint8)
    delta_over_a = float(task["delta_over_a"])
    sdf = periodic_signed_distance(mask, is_levelset=False)
    erode_mask = ((sdf - delta_over_a) >= 0.0).astype(np.uint8)
    nom_mask = (sdf >= 0.0).astype(np.uint8)
    dilate_mask = ((sdf + delta_over_a) >= 0.0).astype(np.uint8)

    lb = int(task["lower_band"])
    cfg = FullCellMpbBandSolverConfig(
        num_bands=lb + 1,
        resolution=int(task["resolution"]),
        polarization="TE",
        epsilon_air=1.0,
        epsilon_material=float(task["eps_mat"]),
        eigensolver_tolerance=float(task["tol"]),
        band_guard_count=int(task["guard"]),
        mesh_size=int(task["mesh_size"]),
    )
    k_pts = np.asarray(task["k_points"], dtype=np.float64)
    b_er, _ = solve_bands_for_periodic_binary_grid_mpb(erode_mask, k_points=k_pts, config=cfg)
    b_no, _ = solve_bands_for_periodic_binary_grid_mpb(nom_mask, k_points=k_pts, config=cfg)
    b_di, _ = solve_bands_for_periodic_binary_grid_mpb(dilate_mask, k_points=k_pts, config=cfg)

    dec = decompose_nested_common_gap(b_er, b_no, b_di, lower_band=lb)
    return {
        "task_id": task["task_id"],
        "group": task["group"],
        "name": task["name"],
        "lower_band": lb,
        "eps_mat": float(task["eps_mat"]),
        "resolution": int(task["resolution"]),
        "period_nm": float(task["period_nm"]),
        "delta_over_a": delta_over_a,
        "nominal_lower": dec.nominal_lower,
        "nominal_upper": dec.nominal_upper,
        "nominal_width": dec.nominal_width,
        "nominal_rel_gap": dec.nominal_relative_gap,
        "erode_lower": dec.erode_lower,
        "erode_upper": dec.erode_upper,
        "dilate_lower": dec.dilate_lower,
        "dilate_upper": dec.dilate_upper,
        "erode_rel_gap": dec.erode_relative_gap,
        "dilate_rel_gap": dec.dilate_relative_gap,
        "erode_lower_drift": dec.erode_lower_drift,
        "dilate_upper_drift": dec.dilate_upper_drift,
        "total_edge_drift": dec.total_edge_drift,
        "common_width": dec.worst_common_width,
        "common_rel_gap": dec.common_relative_gap,
        "drift_to_nominal_ratio": (
            dec.total_edge_drift / dec.nominal_width if dec.nominal_width > 1e-6 else None
        ),
        "monotonicity_holds": dec.monotonicity_holds,
        "extra_meta": task.get("extra_meta", {}),
    }


def solve_2d_endpoints_worker(task: dict[str, Any]) -> dict[str, Any]:
    """Solve eroded and dilated 2D TE MPB endpoints for common-gap perturbation evaluation."""
    os.environ["OMP_NUM_THREADS"] = "1"
    mask = np.asarray(task["mask"], dtype=np.uint8)
    delta = float(task["delta_over_a"])
    sdf = periodic_signed_distance(mask, is_levelset=False)
    erode_mask = ((sdf - delta) >= 0.0).astype(np.uint8)
    dilate_mask = ((sdf + delta) >= 0.0).astype(np.uint8)

    lb = int(task["lower_band"])
    cfg = FullCellMpbBandSolverConfig(
        num_bands=lb + 1,
        resolution=int(task["resolution"]),
        polarization="TE",
        epsilon_air=1.0,
        epsilon_material=float(task["eps_mat"]),
        eigensolver_tolerance=float(task["tol"]),
        band_guard_count=2,
        mesh_size=3,
    )
    k_pts = np.asarray(task["k_points"], dtype=np.float64)
    b_er, _ = solve_bands_for_periodic_binary_grid_mpb(erode_mask, k_points=k_pts, config=cfg)
    b_di, _ = solve_bands_for_periodic_binary_grid_mpb(dilate_mask, k_points=k_pts, config=cfg)
    l_er = float(np.max(b_er[:, lb - 1]))
    u_di = float(np.min(b_di[:, lb]))
    w_com = u_di - l_er
    r_com = float(2.0 * w_com / (u_di + l_er)) if w_com > 0.0 and (u_di + l_er) > 0.0 else 0.0
    return {
        "key": task["key"],
        "l_erode": l_er,
        "u_dilate": u_di,
        "g_common_signed": w_com,
        "r_common": r_com,
    }


def solve_3d_slab_worker(task: dict[str, Any]) -> dict[str, Any]:
    """Solve 3D 220 nm SOI slab guided bands and light-cone survival for one geometry/cladding."""
    os.environ["OMP_NUM_THREADS"] = "1"
    mask = np.asarray(task["mask"], dtype=np.uint8)
    lb = int(task["lower_band"])
    cfg = Slab3dMpbConfig(
        slab_thickness_over_a=float(task["h_over_a"]),
        supercell_lz_over_a=float(task["lz_over_a"]),
        epsilon_core=float(task["eps_core"]),
        epsilon_hole=1.0,
        epsilon_substrate=float(task["eps_sub"]),
        epsilon_superstrate=1.0,
        resolution_xy=int(task["res_xy"]),
        resolution_z=int(task["res_z"]),
        mesh_size=int(task["mesh_size"]),
        num_bands=lb + 2,
        band_guard_count=2,
        eigensolver_tolerance=float(task["tol"]),
    )
    res = solve_slab3d_guided_bands_mpb(
        mask,
        k_points=task["k_points"],
        config=cfg,
        band_pairs_lower_one_based=(lb,),
    )
    g = res.gap_summaries[lb]
    return {
        "name": task["name"],
        "geometry_kind": task["geometry_kind"],
        "lower_band": lb,
        "cladding": task["cladding"],
        "period_nm": float(task["period_nm"]),
        "h_over_a": float(task["h_over_a"]),
        "max_light_cone_freq": float(np.max(res.light_cone_frequencies)),
        "guided_k_lower": g.guided_k_count_lower,
        "guided_k_upper": g.guided_k_count_upper,
        "lower_guided_max": g.lower_guided_max,
        "upper_guided_min": g.upper_guided_min,
        "effective_upper_bound": g.effective_upper_bound,
        "guided_signed_width": g.guided_signed_width,
        "guided_rel_gap": g.guided_relative_gap,
        "survives_below_light_cone": g.survives_below_light_cone,
        "failure_reason": g.failure_reason,
        "runtime_s": res.runtime_s,
    }


def apply_equal_area_boundary_flip(mask: np.ndarray, score_add: np.ndarray, n_flip: int) -> np.ndarray:
    """Flip top-ranked boundary pixels (half add-dielectric on air border, half remove on mat border)."""
    m = np.asarray(mask, dtype=bool)
    air_adj_mat = (~m) & (
        np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    )
    mat_adj_air = m & (
        (~np.roll(m, 1, 0)) | (~np.roll(m, -1, 0)) | (~np.roll(m, 1, 1)) | (~np.roll(m, -1, 1))
    )
    out = m.astype(np.uint8).copy()
    half = max(1, int(n_flip) // 2)

    air_idx = np.flatnonzero(air_adj_mat)
    if air_idx.size > 0:
        flat_s = score_add.reshape(-1)[air_idx]
        pick_add = air_idx[np.argsort(flat_s)[::-1][: min(half, air_idx.size)]]
        out.reshape(-1)[pick_add] = 1

    mat_idx = np.flatnonzero(mat_adj_air)
    if mat_idx.size > 0:
        flat_s = (-score_add).reshape(-1)[mat_idx]
        pick_rem = mat_idx[np.argsort(flat_s)[::-1][: min(int(n_flip) - half, mat_idx.size)]]
        out.reshape(-1)[pick_rem] = 0
    return out


def spearman_rank_corr(x: np.ndarray, y: np.ndarray) -> float:
    """Compute tie-free Spearman rank correlation coefficient."""
    if len(x) < 3:
        return 0.0
    rx = np.argsort(np.argsort(x)).astype(np.float64)
    ry = np.argsort(np.argsort(y)).astype(np.float64)
    rx -= rx.mean()
    ry -= ry.mean()
    denom = float(np.linalg.norm(rx) * np.linalg.norm(ry))
    return float(np.dot(rx, ry) / denom) if denom > 1e-12 else 0.0


def count_unique_d4_periodic(masks: np.ndarray, *, max_hamming_fraction: float = 0.01) -> int:
    """Count unique binary cells modulo periodic torus translations and square D4 symmetry."""
    arr = np.asarray(masks, dtype=np.uint8)
    if arr.ndim != 3 or len(arr) == 0:
        return 0
    max_px = int(round(float(max_hamming_fraction) * arr.shape[1] * arr.shape[2]))
    kept: list[np.ndarray] = []
    for mask in arr:
        if not kept:
            kept.append(mask)
            continue
        ref_stack = np.stack(kept, axis=0)
        counts, transformed = periodic_d4_reference_index(ref_stack)
        matches = periodic_d4_matches(mask, counts, transformed, max_pixels=max_px)
        if not matches:
            kept.append(mask)
    return len(kept)


def paired_bootstrap_ci(
    diffs: np.ndarray,
    *,
    n_boot: int = 10000,
    alpha: float = 0.05,
    seed: int = 2026944,
) -> tuple[float, float]:
    """Compute non-parametric paired bootstrap confidence interval for mean difference."""
    d = np.asarray(diffs, dtype=np.float64)
    if d.size == 0:
        return 0.0, 0.0
    rng = np.random.default_rng(int(seed))
    idx = rng.integers(0, d.size, size=(int(n_boot), d.size))
    means = d[idx].mean(axis=1)
    lo = float(np.quantile(means, 0.5 * float(alpha)))
    hi = float(np.quantile(means, 1.0 - 0.5 * float(alpha)))
    return lo, hi


__all__ = [
    "apply_equal_area_boundary_flip",
    "build_classical_template",
    "count_unique_d4_periodic",
    "folded_bz_with_trim",
    "paired_bootstrap_ci",
    "solve_2d_endpoints_worker",
    "solve_2d_three_scenario_worker",
    "solve_3d_slab_worker",
    "spearman_rank_corr",
    "upsample_binary_grid",
]

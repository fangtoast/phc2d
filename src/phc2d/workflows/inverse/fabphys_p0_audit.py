"""Workflow orchestrator for EXP-INV-943 (Line A Phase P0): drift, gradient, and 3D SOI light-cone audit.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from typing import Any, Callable

import numpy as np
import yaml

from phc2d.data.fabrication_drc import (
    FabricationDrcSpec,
    audit_fabrication_drc,
    sample_fabrication_manifold_cell,
    write_periodic_cell_gds,
)
from phc2d.data.periodic_geometry import periodic_signed_distance
from phc2d.physics.anisotropic_bloch_pwe import (
    AnisotropicBlochOperator,
    compute_johnson_interface_sensitivity_torch,
    evaluate_robust_multivalley_envelope_torch,
)
from phc2d.solvers.meep_scattering import (
    MeepTransmissionConfig,
    solve_normalized_transmission_meep,
)
from phc2d.workflows.inverse.fabphys_p0_workers import (
    apply_equal_area_boundary_flip,
    build_classical_template,
    folded_bz_with_trim,
    solve_2d_endpoints_worker,
    solve_2d_three_scenario_worker,
    solve_3d_slab_worker,
    spearman_rank_corr,
    upsample_binary_grid,
)


def _run_part1_drc_and_drift(
    cfg: dict[str, Any],
    hist_rows: list[dict[str, str]],
    cells_archive: Any,
    *,
    spec_ebl: FabricationDrcSpec,
    spec_duv: FabricationDrcSpec,
    k_2d: np.ndarray,
    gds_dir: Path,
    log_fn: Callable[[str], None],
) -> tuple[dict[int, dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[tuple[int, float], dict[str, Any]]]:
    raster_side = int(cfg["fabrication"]["raster_side"])
    lam_nm = float(cfg["fabrication"]["reference_wavelength_nm"])
    etch_nm = float(cfg["fabrication"]["etch_offset_nm"])
    max_workers = int(cfg["resources"]["max_workers"])

    champions: dict[int, dict[str, Any]] = {}
    drc_audit_rows: list[dict[str, Any]] = []
    part1_tasks: list[dict[str, Any]] = []

    for idx, row in enumerate(hist_rows, start=1):
        raw_64 = np.asarray(cells_archive[f"B{idx}_our"], dtype=np.uint8)
        actual_sha = hashlib.sha256(raw_64.tobytes()).hexdigest()
        if actual_sha != row["sha256"]:
            raise ValueError(f"EXP-INV-111 B{idx} SHA-256 mismatch: {actual_sha} != {row['sha256']}")
        omega_mid_114 = 0.5 * (float(row["L114"]) + float(row["U114"]))
        period_nm = omega_mid_114 * lam_nm
        up_mask = upsample_binary_grid(raw_64, raster_side)

        rep_ebl = audit_fabrication_drc(up_mask, drc_spec=spec_ebl, lattice_period_nm=period_nm)
        rep_duv = audit_fabrication_drc(up_mask, drc_spec=spec_duv, lattice_period_nm=period_nm)
        write_periodic_cell_gds(
            gds_dir / f"exp_inv_111_B{idx}_B{idx+1}_champion.gds",
            up_mask,
            lattice_period_nm=period_nm,
            cell_name=f"INV111_B{idx}_B{idx+1}",
        )
        champions[idx] = {
            "raw_64": raw_64,
            "mask_128": up_mask,
            "omega_mid_114": omega_mid_114,
            "period_nm": period_nm,
        }
        drc_audit_rows.append(
            {
                "band_pair": f"B{idx}-B{idx+1}",
                "period_nm_at_1550": round(period_nm, 2),
                "h220_over_a": round(220.0 / period_nm, 4),
                "ebl_passed": rep_ebl.passed,
                "ebl_violations": list(rep_ebl.violations),
                "duv_passed": rep_duv.passed,
                "duv_violations": list(rep_duv.violations),
                "measured_min_bridge_nm": round(rep_ebl.measured_min_bridge_nm, 2),
                "measured_min_hole_nm": round(rep_ebl.measured_min_hole_nm, 2),
                "measured_min_curvature_nm": round(rep_ebl.measured_min_curvature_radius_nm, 2),
                "erode_winding_rank": rep_ebl.scenarios["erode"].winding_rank_mat,
                "nominal_winding_rank": rep_ebl.scenarios["nominal"].winding_rank_mat,
                "dilate_winding_rank": rep_ebl.scenarios["dilate"].winding_rank_mat,
            }
        )
        for eps_m in cfg["mpb_2d"]["materials"]:
            omega_ref = 0.5 * (float(row["L89"]) + float(row["U89"])) if float(eps_m) < 10.0 else omega_mid_114
            p_nm = omega_ref * lam_nm
            part1_tasks.append(
                {
                    "task_id": f"champ_B{idx}_eps{eps_m}_r64",
                    "group": "EXP-INV-111_champion",
                    "name": f"INV111_B{idx}_B{idx+1}",
                    "lower_band": idx,
                    "mask": up_mask,
                    "eps_mat": float(eps_m),
                    "resolution": int(cfg["mpb_2d"]["resolution"]),
                    "period_nm": p_nm,
                    "delta_over_a": etch_nm / p_nm,
                    "k_points": k_2d,
                    "tol": float(cfg["mpb_2d"]["eigensolver_tolerance"]),
                    "guard": int(cfg["mpb_2d"]["band_guard_count"]),
                    "mesh_size": int(cfg["mpb_2d"]["mesh_size"]),
                }
            )
        if idx in cfg["mpb_2d"]["high_resolution_bands"]:
            part1_tasks.append(
                {
                    "task_id": f"champ_B{idx}_eps11.4_r128",
                    "group": "EXP-INV-111_champion_r128",
                    "name": f"INV111_B{idx}_B{idx+1}",
                    "lower_band": idx,
                    "mask": up_mask,
                    "eps_mat": 11.4,
                    "resolution": int(cfg["mpb_2d"]["high_resolution_check"]),
                    "period_nm": period_nm,
                    "delta_over_a": etch_nm / period_nm,
                    "k_points": k_2d,
                    "tol": float(cfg["mpb_2d"]["eigensolver_tolerance"]),
                    "guard": int(cfg["mpb_2d"]["band_guard_count"]),
                    "mesh_size": int(cfg["mpb_2d"]["mesh_size"]),
                }
            )

    templates: list[tuple[str, np.ndarray]] = []
    for r in cfg["classical_sweep"]["circle_radii"]:
        templates.append(build_classical_template("circle", r, raster_side))
    for hw in cfg["classical_sweep"]["square_half_widths"]:
        templates.append(build_classical_template("square", hw, raster_side))
    for r_cfg in cfg["classical_sweep"]["bridged_ring_configs"]:
        templates.append(build_classical_template("bridged_ring", r_cfg, raster_side))

    for t_name, t_mask in templates:
        for lb in (1, 2, 3, 4, 5):
            p_ref = champions[lb]["period_nm"]
            if not audit_fabrication_drc(t_mask, drc_spec=spec_ebl, lattice_period_nm=p_ref).passed:
                continue
            for eps_m in cfg["mpb_2d"]["materials"]:
                part1_tasks.append(
                    {
                        "task_id": f"classic_{t_name}_B{lb}_eps{eps_m}",
                        "group": "classical_0drc",
                        "name": t_name,
                        "lower_band": lb,
                        "mask": t_mask,
                        "eps_mat": float(eps_m),
                        "resolution": int(cfg["mpb_2d"]["resolution"]),
                        "period_nm": p_ref,
                        "delta_over_a": etch_nm / p_ref,
                        "k_points": k_2d,
                        "tol": float(cfg["mpb_2d"]["eigensolver_tolerance"]),
                        "guard": int(cfg["mpb_2d"]["band_guard_count"]),
                        "mesh_size": int(cfg["mpb_2d"]["mesh_size"]),
                    }
                )

    log_fn(f"Part 1: Running {len(part1_tasks)} 3-scenario 2D MPB drift decompositions across {max_workers} workers...")
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        part1_results = list(pool.map(solve_2d_three_scenario_worker, part1_tasks))

    best_classical: dict[tuple[int, float], dict[str, Any]] = {}
    for row in part1_results:
        if row["group"] != "classical_0drc":
            continue
        key = (int(row["lower_band"]), float(row["eps_mat"]))
        if key not in best_classical or row["common_rel_gap"] > best_classical[key]["common_rel_gap"]:
            best_classical[key] = row
    return champions, drc_audit_rows, part1_results, best_classical


def _run_part2_gradient_audit(
    cfg: dict[str, Any],
    *,
    spec_ebl: FabricationDrcSpec,
    k_2d: np.ndarray,
    log_fn: Callable[[str], None],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    import torch

    g_cfg = cfg["gradient_audit"]
    g_side = int(g_cfg["grid_side"])
    g_eps = float(g_cfg["epsilon_material"])
    n_flip = int(g_cfg["boundary_flip_pixels"])
    max_g2 = int(g_cfg["max_g2"])
    etch_nm = float(cfg["fabrication"]["etch_offset_nm"])
    max_workers = int(cfg["resources"]["max_workers"])

    op_aniso = AnisotropicBlochOperator(
        (g_side, g_side), k_grid_side=9, max_g2=max_g2, num_bands=10, anisotropic=True, epsilon=(1.0, g_eps)
    )
    op_scalar = AnisotropicBlochOperator(
        (g_side, g_side), k_grid_side=9, max_g2=max_g2, num_bands=10, anisotropic=False, epsilon=(1.0, g_eps)
    )

    grad_mpb_tasks: list[dict[str, Any]] = []
    grad_meta: list[dict[str, Any]] = []
    rng = np.random.default_rng(int(cfg["seed"]))

    sample_counter = 0
    for lb in g_cfg["band_pairs"]:
        lb_int = int(lb)
        p_nm = float(g_cfg["nominal_period_nm_by_band"][lb_int])
        delta_a = etch_nm / p_nm
        for s_idx in range(int(g_cfg["samples_per_band"])):
            cell_seed = int(cfg["seed"]) + sample_counter * 17
            sample_counter += 1
            sdf0, mask0, _, _ = sample_fabrication_manifold_cell(
                cell_seed, side=g_side, drc_spec=spec_ebl, lattice_period_nm=p_nm, family="mixed"
            )
            er0 = ((sdf0 - delta_a) >= 0.0).astype(np.float64)
            di0 = ((sdf0 + delta_a) >= 0.0).astype(np.float64)

            t_er = torch.tensor(er0[None], dtype=torch.float64, requires_grad=True)
            t_di = torch.tensor(di0[None], dtype=torch.float64, requires_grad=True)
            evaluate_robust_multivalley_envelope_torch(
                op_aniso, t_er, t_di, lower_band=lb_int, temperature=0.004
            )["smooth_common_width"].sum().backward()
            score_aniso = (t_er.grad[0] + t_di.grad[0]).detach().numpy()

            t_er_s = torch.tensor(er0[None], dtype=torch.float64, requires_grad=True)
            t_di_s = torch.tensor(di0[None], dtype=torch.float64, requires_grad=True)
            evaluate_robust_multivalley_envelope_torch(
                op_scalar, t_er_s, t_di_s, lower_band=lb_int, temperature=0.004
            )["smooth_common_width"].sum().backward()
            score_scalar = (t_er_s.grad[0] + t_di_s.grad[0]).detach().numpy()

            u_nom_t = torch.tensor(mask0[None].astype(np.float64), dtype=torch.float64)
            sens_lo = compute_johnson_interface_sensitivity_torch(op_aniso, u_nom_t, band_one_based=lb_int)
            sens_hi = compute_johnson_interface_sensitivity_torch(op_aniso, u_nom_t, band_one_based=lb_int + 1)
            k_lo = int(torch.argmax(sens_lo["frequencies"][0]).item())
            k_hi = int(torch.argmin(sens_hi["frequencies"][0]).item())
            denom_sq = (1.0 + (g_eps - 1.0) * u_nom_t[0]) ** 2
            e_sq_lo = (sens_lo["e_par_sq"][0, k_lo] + sens_lo["d_perp_sq"][0, k_lo] / denom_sq).detach().numpy()
            e_sq_hi = (sens_hi["e_par_sq"][0, k_hi] + sens_hi["d_perp_sq"][0, k_hi] / denom_sq).detach().numpy()
            score_naive_e2 = e_sq_lo - e_sq_hi
            score_rand = rng.normal(0.0, 1.0, size=(g_side, g_side))

            masks_by_arm = {
                "orig": mask0,
                "aniso_pos": apply_equal_area_boundary_flip(mask0, score_aniso, n_flip),
                "aniso_neg": apply_equal_area_boundary_flip(mask0, -score_aniso, n_flip),
                "scalar_pos": apply_equal_area_boundary_flip(mask0, score_scalar, n_flip),
                "naive_e2_pos": apply_equal_area_boundary_flip(mask0, score_naive_e2, n_flip),
                "random_pos": apply_equal_area_boundary_flip(mask0, score_rand, n_flip),
            }
            with torch.no_grad():
                def _pred_w(m_bin: np.ndarray) -> float:
                    s_loc = periodic_signed_distance(m_bin, is_levelset=False)
                    e_loc = torch.tensor(((s_loc - delta_a) >= 0.0)[None].astype(np.float64))
                    d_loc = torch.tensor(((s_loc + delta_a) >= 0.0)[None].astype(np.float64))
                    ev = evaluate_robust_multivalley_envelope_torch(
                        op_aniso, e_loc, d_loc, lower_band=lb_int, temperature=0.004
                    )
                    return float(ev["hard_common_width"][0].item())

                pred_w0 = _pred_w(mask0)
                pred_pos = _pred_w(masks_by_arm["aniso_pos"]) - pred_w0
                pred_neg = _pred_w(masks_by_arm["aniso_neg"]) - pred_w0

            case_id = f"B{lb_int}_s{s_idx}"
            grad_meta.append(
                {
                    "case_id": case_id,
                    "lower_band": lb_int,
                    "pred_pair_diff": pred_pos - pred_neg,
                }
            )
            for arm, m_arm in masks_by_arm.items():
                grad_mpb_tasks.append(
                    {
                        "key": f"{case_id}:{arm}",
                        "mask": m_arm,
                        "delta_over_a": delta_a,
                        "lower_band": lb_int,
                        "resolution": 64,
                        "eps_mat": g_eps,
                        "k_points": k_2d,
                        "tol": 1.0e-7,
                    }
                )

    log_fn(f"Part 2: Running {len(grad_mpb_tasks)} paired boundary-flip 2D MPB evaluations...")
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        grad_map = {r["key"]: r for r in pool.map(solve_2d_endpoints_worker, grad_mpb_tasks)}

    pred_diffs, mpb_diffs = [], []
    sign_hits, resolvable_pairs = 0, 0
    gains: dict[str, list[float]] = {
        "aniso_tpwe_drift": [],
        "scalar_iso_pwe": [],
        "naive_e2": [],
        "random_boundary": [],
    }
    detail_rows: list[dict[str, Any]] = []
    for meta in grad_meta:
        cid = meta["case_id"]
        orig_g = grad_map[f"{cid}:orig"]["g_common_signed"]
        pos_g = grad_map[f"{cid}:aniso_pos"]["g_common_signed"]
        neg_g = grad_map[f"{cid}:aniso_neg"]["g_common_signed"]
        sc_g = grad_map[f"{cid}:scalar_pos"]["g_common_signed"]
        nv_g = grad_map[f"{cid}:naive_e2_pos"]["g_common_signed"]
        rd_g = grad_map[f"{cid}:random_pos"]["g_common_signed"]

        true_diff = pos_g - neg_g
        pred_diff = float(meta["pred_pair_diff"])
        pred_diffs.append(pred_diff)
        mpb_diffs.append(true_diff)
        if abs(true_diff) > 1.0e-4:
            resolvable_pairs += 1
            if true_diff * pred_diff > 0.0:
                sign_hits += 1
        gains["aniso_tpwe_drift"].append(pos_g - orig_g)
        gains["scalar_iso_pwe"].append(sc_g - orig_g)
        gains["naive_e2"].append(nv_g - orig_g)
        gains["random_boundary"].append(rd_g - orig_g)
        detail_rows.append(
            {
                "case_id": cid,
                "lower_band": meta["lower_band"],
                "orig_g_common": orig_g,
                "aniso_delta_g": pos_g - orig_g,
                "aniso_neg_delta_g": neg_g - orig_g,
                "scalar_delta_g": sc_g - orig_g,
                "naive_e2_delta_g": nv_g - orig_g,
                "random_delta_g": rd_g - orig_g,
                "pred_pair_diff": pred_diff,
                "mpb_pair_diff": true_diff,
            }
        )

    summary = {
        "n_cases": len(grad_meta),
        "resolvable_pairs": resolvable_pairs,
        "paired_sign_agreement": round(float(sign_hits / max(resolvable_pairs, 1)), 4),
        "paired_spearman_rho": round(spearman_rank_corr(np.asarray(pred_diffs), np.asarray(mpb_diffs)), 4),
        "mean_delta_g_common_aniso_tpwe": round(float(np.mean(gains["aniso_tpwe_drift"])), 6),
        "mean_delta_g_common_scalar_pwe": round(float(np.mean(gains["scalar_iso_pwe"])), 6),
        "mean_delta_g_common_naive_e2": round(float(np.mean(gains["naive_e2"])), 6),
        "mean_delta_g_common_random": round(float(np.mean(gains["random_boundary"])), 6),
        "positive_gain_rate_aniso_tpwe": round(
            float(np.mean(np.asarray(gains["aniso_tpwe_drift"]) > 0.0)), 4
        ),
    }
    return summary, detail_rows


def _run_part3_soi3d_and_meep(
    cfg: dict[str, Any],
    champions: dict[int, dict[str, Any]],
    part1_results: list[dict[str, Any]],
    *,
    log_fn: Callable[[str], None],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    s_cfg = cfg["slab_3d_soi"]
    max_workers = int(cfg["resources"]["max_workers"])
    etch_nm = float(cfg["fabrication"]["etch_offset_nm"])
    slab_tasks: list[dict[str, Any]] = []

    for lb in s_cfg["band_pairs"]:
        lb_int = int(lb)
        p_nm = champions[lb_int]["period_nm"]
        h_over_a = float(s_cfg["slab_thickness_nm"]) / p_nm
        _, classic_circle = build_classical_template("circle", 0.34, 64)
        for g_kind, g_name, g_mask in (
            ("freeform_champion", f"INV111_B{lb_int}_B{lb_int+1}", champions[lb_int]["raw_64"]),
            ("classical_circle", "circle_r0.34", classic_circle),
        ):
            for clad_name, eps_sub in (
                ("air_suspended", 1.0),
                ("sio2_box", float(s_cfg["epsilon_sio2_1550"])),
            ):
                slab_tasks.append(
                    {
                        "name": g_name,
                        "geometry_kind": g_kind,
                        "mask": g_mask,
                        "lower_band": lb_int,
                        "cladding": clad_name,
                        "period_nm": p_nm,
                        "h_over_a": h_over_a,
                        "lz_over_a": float(s_cfg["supercell_lz_over_a"]),
                        "eps_core": float(s_cfg["epsilon_si_1550"]),
                        "eps_sub": eps_sub,
                        "res_xy": int(s_cfg["resolution_xy"]),
                        "res_z": int(s_cfg["resolution_z"]),
                        "mesh_size": int(s_cfg["mesh_size"]),
                        "tol": float(s_cfg["eigensolver_tolerance"]),
                        "k_points": s_cfg["k_points_2d"],
                    }
                )

    log_fn(f"Part 3A: Running {len(slab_tasks)} 3D 220 nm SOI slab MPB light-cone audits...")
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        slab_results = list(pool.map(solve_3d_slab_worker, slab_tasks))

    m_cfg = cfg["meep_transmission"]
    meep_rows: list[dict[str, Any]] = []
    ref_cache: dict[str, Any] = {}
    log_fn("Part 3B: Running power-normalized 10-period Meep transmission stopband checks...")

    for lb in m_cfg["band_pairs"]:
        lb_int = int(lb)
        champ_row = next(
            r
            for r in part1_results
            if r["group"] == "EXP-INV-111_champion"
            and int(r["lower_band"]) == lb_int
            and abs(float(r["eps_mat"]) - 11.4) < 0.1
        )
        fcen = 0.5 * (champ_row["nominal_lower"] + champ_row["nominal_upper"])
        fwidth = max(0.32, 1.45 * champ_row["nominal_width"])
        t_conf = MeepTransmissionConfig(
            periods_x=int(m_cfg["periods_x"]),
            y_periodic_strip=bool(m_cfg["y_periodic_strip"]),
            resolution=int(m_cfg["resolution"]),
            pml_thickness=float(m_cfg["pml_thickness"]),
            spacer_x=float(m_cfg["spacer_x"]),
            center_frequency=fcen,
            frequency_width=fwidth,
            nfreq=int(m_cfg["nfreq"]),
            epsilon_background=1.0,
            epsilon_material=float(m_cfg["epsilon_material"]),
            dft_decay_tolerance=float(m_cfg["dft_decay_tolerance"]),
            dft_maximum_run_time=float(m_cfg.get("dft_maximum_run_time", 4000.0)),
        )
        p_nm = champions[lb_int]["period_nm"]
        delta_a = etch_nm / p_nm
        sdf_c = periodic_signed_distance(champions[lb_int]["mask_128"], is_levelset=False)
        ext_by_state: dict[str, np.ndarray] = {}
        max_stopband_bal_res = 0.0
        median_all_bal_res = 0.0
        freqs_arr: np.ndarray | None = None
        stopband_lo = champ_row["nominal_lower"] + 0.15 * champ_row["nominal_width"]
        stopband_hi = champ_row["nominal_upper"] - 0.15 * champ_row["nominal_width"]

        for state_name, d_shift in (("erode", -delta_a), ("nominal", 0.0), ("dilate", +delta_a)):
            m_state = ((sdf_c + d_shift) >= 0.0).astype(np.float64)
            m_res = solve_normalized_transmission_meep(m_state, config=t_conf, reference_cache=ref_cache)
            ext_by_state[state_name] = m_res.extinction_db
            freqs_arr = m_res.frequencies
            in_stop = (
                (m_res.frequencies >= stopband_lo)
                & (m_res.frequencies <= stopband_hi)
                & (m_res.frequencies < 0.96)
            )
            if state_name == "nominal" and np.any(in_stop):
                max_stopband_bal_res = float(np.max(m_res.power_balance_residual[in_stop]))
                median_all_bal_res = float(np.median(m_res.power_balance_residual[m_res.frequencies < 0.96]))

        assert freqs_arr is not None
        min_common_ext = np.minimum.reduce(
            [ext_by_state["erode"], ext_by_state["nominal"], ext_by_state["dilate"]]
        )
        nom_20db_bw = float(np.sum(ext_by_state["nominal"] >= 20.0) / max(len(freqs_arr) - 1, 1) * fwidth)
        com_20db_bw = float(np.sum(min_common_ext >= 20.0) / max(len(freqs_arr) - 1, 1) * fwidth)
        meep_rows.append(
            {
                "band_pair": f"B{lb_int}-B{lb_int+1}",
                "structure": f"INV111_B{lb_int}_B{lb_int+1}",
                "center_frequency": round(fcen, 4),
                "peak_nominal_extinction_db": round(float(np.max(ext_by_state["nominal"])), 2),
                "peak_common_extinction_db": round(float(np.max(min_common_ext)), 2),
                "nominal_20db_bandwidth_a_over_lambda": round(nom_20db_bw, 4),
                "common_20db_bandwidth_a_over_lambda": round(com_20db_bw, 4),
                "max_stopband_power_balance_residual": round(max_stopband_bal_res, 5),
                "median_subdiffraction_power_balance_residual": round(median_all_bal_res, 5),
            }
        )
    return slab_results, meep_rows


def run_fabphys_p0_audit(config_path: str | Path, *, run_root: str | Path = "runs") -> Path:
    """Execute full Line A Phase P0 (EXP-INV-943) diagnosis and emit standard auditable run artifacts."""
    started = time.perf_counter()
    cfg_file = Path(config_path).resolve()
    cfg = yaml.safe_load(cfg_file.read_text(encoding="utf-8"))
    exp_id = str(cfg["experiment_id"])
    if exp_id != "EXP-INV-943":
        raise ValueError(f"expected experiment_id EXP-INV-943, got {exp_id}")

    repo_root = cfg_file.parents[2]
    cells_path = repo_root / cfg["inputs"]["exp_inv_111_cells_npz"]
    hist_path = repo_root / cfg["inputs"]["exp_inv_111_history_csv"]
    if not cells_path.is_file() or not hist_path.is_file():
        raise FileNotFoundError("EXP-INV-111 source artifacts missing")

    now = datetime.now()
    out_dir = Path(run_root).resolve() / now.strftime("%Y%m%d") / f"{exp_id}_{now.strftime('%Y%m%d%H%M')}"
    out_dir.mkdir(parents=True, exist_ok=True)
    gds_dir = out_dir / "gds"
    gds_dir.mkdir(exist_ok=True)

    log_lines: list[str] = []

    def _log(msg: str) -> None:
        line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
        print(line, flush=True)
        log_lines.append(line)
        (out_dir / "run.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    try:
        git_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root).decode().strip()
    except Exception:
        git_sha = "unknown"

    (out_dir / "config.resolved.yaml").write_text(
        yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    _log(f"Starting {exp_id} in {out_dir} (git={git_sha})")

    with hist_path.open("r", encoding="utf-8") as fh:
        hist_rows = list(csv.DictReader(fh))
    cells_archive = np.load(cells_path)

    spec_ebl = FabricationDrcSpec.from_mapping(cfg["fabrication"]["tiers"]["ebl_100kv"])
    spec_duv = FabricationDrcSpec.from_mapping(cfg["fabrication"]["tiers"]["foundry_duv"])
    k_2d = folded_bz_with_trim(int(cfg["mpb_2d"]["k_grid_side"]))
    max_workers = int(cfg["resources"]["max_workers"])

    champions, drc_rows, part1_results, best_classical = _run_part1_drc_and_drift(
        cfg, hist_rows, cells_archive, spec_ebl=spec_ebl, spec_duv=spec_duv, k_2d=k_2d, gds_dir=gds_dir, log_fn=_log
    )
    grad_summary, grad_details = _run_part2_gradient_audit(cfg, spec_ebl=spec_ebl, k_2d=k_2d, log_fn=_log)
    slab_results, meep_rows = _run_part3_soi3d_and_meep(cfg, champions, part1_results, log_fn=_log)

    total_wall_s = time.perf_counter() - started
    mono_all = all(bool(r["monotonicity_holds"]) for r in part1_results)
    max_meep_res = max(float(r["max_stopband_power_balance_residual"]) for r in meep_rows)

    gate_p0_1 = bool(mono_all)
    gate_p0_2 = bool(
        grad_summary["paired_sign_agreement"] >= 0.80
        and grad_summary["mean_delta_g_common_aniso_tpwe"] > grad_summary["mean_delta_g_common_naive_e2"]
        and grad_summary["mean_delta_g_common_aniso_tpwe"] > grad_summary["mean_delta_g_common_random"]
    )
    gate_p0_3 = bool(max_meep_res <= 0.015)

    with (out_dir / "history.csv").open("w", encoding="utf-8", newline="") as fh:
        fields = [
            "group", "name", "lower_band", "eps_mat", "resolution", "period_nm",
            "nominal_rel_gap", "erode_rel_gap", "dilate_rel_gap", "erode_lower_drift",
            "dilate_upper_drift", "total_edge_drift", "common_rel_gap",
            "drift_to_nominal_ratio", "monotonicity_holds",
        ]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for r in part1_results:
            writer.writerow({k: r.get(k) for k in fields})

    metrics = {
        "experiment_id": exp_id,
        "stage": "A-P0",
        "wall_clock_seconds": round(total_wall_s, 3),
        "estimated_cpu_core_hours": round(total_wall_s * max_workers / 3600.0, 4),
        "monotonicity_all_hold": mono_all,
        "part1_evaluations": len(part1_results),
        "gradient_audit": grad_summary,
        "max_meep_power_balance_residual": round(max_meep_res, 5),
        "gates": {
            "gate_p0_1_drc_and_monotonicity": gate_p0_1,
            "gate_p0_2_interface_gradient_fidelity": gate_p0_2,
            "gate_p0_3_soi3d_and_meep_conservation": gate_p0_3,
            "all_passed": bool(gate_p0_1 and gate_p0_2 and gate_p0_3),
        },
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "results.json").write_text(
        json.dumps(
            {
                "experiment_id": exp_id,
                "metrics": metrics,
                "drc_audit_champions": drc_rows,
                "champion_drift_114": [
                    r for r in part1_results if r["group"] == "EXP-INV-111_champion" and abs(r["eps_mat"] - 11.4) < 0.1
                ],
                "champion_drift_89": [
                    r for r in part1_results if r["group"] == "EXP-INV-111_champion" and abs(r["eps_mat"] - 8.9) < 0.1
                ],
                "champion_r128_check": [
                    r for r in part1_results if r["group"] == "EXP-INV-111_champion_r128"
                ],
                "best_classical_0drc": [best_classical[k] for k in sorted(best_classical)],
                "gradient_audit_details": grad_details,
                "slab_3d_soi_light_cone": slab_results,
                "meep_10period_transmission": meep_rows,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (out_dir / "run.meta.json").write_text(
        json.dumps(
            {
                "experiment_id": exp_id,
                "git_commit": git_sha,
                "python_executable": sys.executable,
                "started_at": now.isoformat(),
                "wall_clock_seconds": round(total_wall_s, 3),
                "max_workers": max_workers,
                "config_path": str(cfg_file.relative_to(repo_root).as_posix()),
                "source_cells_sha256": hashlib.sha256(cells_path.read_bytes()).hexdigest(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    _log(f"Completed {exp_id} in {total_wall_s:.2f}s; all_passed={metrics['gates']['all_passed']}")
    return out_dir


run_exp_inv_943 = run_fabphys_p0_audit


if __name__ == "__main__":
    run_fabphys_p0_audit(
        sys.argv[1] if len(sys.argv) > 1 else "configs/research/exp_inv_943_p0_drift_and_soi3d_audit.yaml"
    )

"""Workflow orchestrator for EXP-INV-944 (Line A Phase P1): no-diffusion constrained robust TO baseline.

Evaluates 10 paired independent seed clusters across five locked 2D/3D-anchored tasks,
comparing:
- ``AB-0``: Four-family DRC-compliant classical parametric templates;
- ``AB-1``: Freeform Eikonal-chained three-scenario robust topology optimization;
- ``AB-1-Nom``: Equal-operator-budget single-scenario nominal topology optimization;
- ``AB-5-TO``: Equal-operator-budget ``p4m``-symmetric three-scenario robust topology optimization.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import csv
from datetime import datetime
import json
import multiprocessing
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
    regularize_to_fabrication_manifold,
    sample_fabrication_manifold_cell,
    write_periodic_cell_gds,
)
from phc2d.data.periodic_geometry import periodic_signed_distance
from phc2d.inverse.search.constrained_robust_to import (
    ConstrainedRobustToConfig,
    run_constrained_robust_topology_optimization,
)
from phc2d.physics.anisotropic_bloch_pwe import (
    AnisotropicBlochOperator,
    evaluate_robust_multivalley_envelope_torch,
)
from phc2d.workflows.inverse.fabphys_p0_workers import (
    build_classical_template,
    count_unique_d4_periodic,
    folded_bz_with_trim,
    solve_2d_three_scenario_worker,
    solve_3d_slab_worker,
    upsample_binary_grid,
)
from phc2d.workflows.inverse.fabphys_p1_comparisons import aggregate_task_comparisons


def _downsample_mask(mask_fine: np.ndarray, target_side: int) -> np.ndarray:
    side = int(mask_fine.shape[0])
    if side == target_side:
        return mask_fine.astype(np.float64)
    factor = side // target_side
    return mask_fine.reshape(target_side, factor, target_side, factor).mean(axis=(1, 3))


def _score_3scenario_pwe_batch(
    operator: AnisotropicBlochOperator,
    masks_drc: list[np.ndarray],
    *,
    lower_band: int,
    delta_over_a: float,
    ceiling: float | None,
    lambda_ceiling: float,
    device: str,
) -> tuple[np.ndarray, np.ndarray]:
    """Rank DRC-verified 128x128 masks using zero-MPB 3-scenario Bloch-PWE envelope."""
    import torch

    if not masks_drc:
        return np.zeros((0,), dtype=np.float64), np.zeros((0,), dtype=np.float64)
    design_side = int(operator.shape[0])
    er_list: list[np.ndarray] = []
    di_list: list[np.ndarray] = []
    for m in masks_drc:
        sdf = periodic_signed_distance(m, is_levelset=False)
        er = ((sdf - delta_over_a) >= 0.0).astype(np.float64)
        di = ((sdf + delta_over_a) >= 0.0).astype(np.float64)
        er_list.append(_downsample_mask(er, design_side))
        di_list.append(_downsample_mask(di, design_side))

    dev = torch.device(device if (device == "cpu" or torch.cuda.is_available()) else "cpu")
    work_dtype = torch.float32 if dev.type == "cuda" else torch.float64
    with torch.no_grad():
        t_er = torch.tensor(np.stack(er_list, axis=0), dtype=work_dtype, device=dev)
        t_di = torch.tensor(np.stack(di_list, axis=0), dtype=work_dtype, device=dev)
        env = evaluate_robust_multivalley_envelope_torch(
            operator, t_er, t_di, lower_band=lower_band, temperature=0.004
        )
        hard_w = env["hard_common_width"].detach().cpu().numpy().astype(np.float64)
        hard_l = env["hard_lower_erode"].detach().cpu().numpy().astype(np.float64)
        hard_u_di = env["hard_upper_dilate"].detach().cpu().numpy().astype(np.float64)
        hard_u_er = env["hard_upper_erode"].detach().cpu().numpy().astype(np.float64)
        denom = np.maximum(hard_l + hard_u_di, 1e-6)
        raw_rel = 2.0 * hard_w / denom
        rank_score = raw_rel.copy()
        if ceiling is not None:
            excess = np.maximum(hard_u_er - (float(ceiling) + 0.015), 0.0)
            rank_score = rank_score - float(lambda_ceiling) * excess
    return rank_score, hard_u_er


def _screen_classical_ab0_for_task(
    task_cfg: dict[str, Any],
    cl_cfg: dict[str, Any],
    *,
    drc_spec: FabricationDrcSpec,
    drc_side: int,
    operator: AnisotropicBlochOperator,
    lambda_ceiling: float,
    device: str,
) -> list[dict[str, Any]]:
    """Build, regularize, hard-DRC filter, and PWE-rank classical AB-0 templates."""
    period_nm = float(task_cfg["period_nm"])
    delta_a = float(drc_spec.etch_offset_nm) / period_nm
    lb = int(task_cfg["lower_band"])
    ceiling = task_cfg.get("upper_frequency_ceiling")

    specs: list[tuple[str, Any]] = []
    for r in cl_cfg["circle_radii"]:
        specs.append(("circle", r))
    for hw in cl_cfg["square_half_widths"]:
        specs.append(("square", hw))
    for ring in cl_cfg["bridged_rings"]:
        specs.append(("bridged_ring", ring))
    for dc in cl_cfg["dual_circles"]:
        specs.append(("dual_circle", dc))
    for dv in cl_cfg["diagonal_veins"]:
        specs.append(("diagonal_vein", dv))

    valid_entries: list[dict[str, Any]] = []
    for kind, param in specs:
        base_name, raw_mask = build_classical_template(kind, param, drc_side)
        rep_raw = audit_fabrication_drc(raw_mask, drc_spec=drc_spec, lattice_period_nm=period_nm)
        if rep_raw.passed:
            cand_mask = raw_mask
            cand_name = base_name
            rep = rep_raw
        else:
            _, reg_mask = regularize_to_fabrication_manifold(
                raw_mask, drc_spec=drc_spec, lattice_period_nm=period_nm, is_levelset=False
            )
            rep = audit_fabrication_drc(reg_mask, drc_spec=drc_spec, lattice_period_nm=period_nm)
            if not rep.passed:
                continue
            cand_mask = reg_mask
            cand_name = f"{base_name}_fillet"
        valid_entries.append({"name": cand_name, "mask": cand_mask, "drc_report": rep})

    if not valid_entries:
        return []
    rank_scores, u_er = _score_3scenario_pwe_batch(
        operator,
        [e["mask"] for e in valid_entries],
        lower_band=lb,
        delta_over_a=delta_a,
        ceiling=ceiling,
        lambda_ceiling=lambda_ceiling,
        device=device,
    )
    order = np.argsort(rank_scores)[::-1][: int(cl_cfg["top_k_mpb"])]
    selected: list[dict[str, Any]] = []
    for idx in order:
        item = dict(valid_entries[int(idx)])
        item["pwe_rank_score"] = float(rank_scores[int(idx)])
        item["pwe_upper_erode"] = float(u_er[int(idx)])
        selected.append(item)
    return selected


def _audit_and_select_clusters(
    raw_masks_64: np.ndarray,
    *,
    n_clusters: int,
    n_per_cluster: int,
    drc_side: int,
    drc_spec: FabricationDrcSpec,
    period_nm: float,
    operator: AnisotropicBlochOperator,
    lower_band: int,
    ceiling: float | None,
    lambda_ceiling: float,
    device: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Audit raw & manifold-projected hard DRC on all trajectories and pick 1 winner/cluster via PWE."""
    total_n = int(raw_masks_64.shape[0])
    delta_a = float(drc_spec.etch_offset_nm) / float(period_nm)

    raw_pass_flags: list[bool] = []
    final_pass_flags: list[bool] = []
    used_proj_flags: list[bool] = []
    final_masks_128: list[np.ndarray] = []

    for idx in range(total_n):
        up = upsample_binary_grid(raw_masks_64[idx], drc_side)
        rep_raw = audit_fabrication_drc(up, drc_spec=drc_spec, lattice_period_nm=period_nm)
        raw_pass_flags.append(bool(rep_raw.passed))
        if rep_raw.passed:
            final_pass_flags.append(True)
            used_proj_flags.append(False)
            final_masks_128.append(up)
        else:
            _, reg_mask = regularize_to_fabrication_manifold(
                up, drc_spec=drc_spec, lattice_period_nm=period_nm, is_levelset=False
            )
            rep_reg = audit_fabrication_drc(reg_mask, drc_spec=drc_spec, lattice_period_nm=period_nm)
            final_pass_flags.append(bool(rep_reg.passed))
            used_proj_flags.append(True)
            final_masks_128.append(reg_mask)

    rank_scores, u_er = _score_3scenario_pwe_batch(
        operator,
        final_masks_128,
        lower_band=lower_band,
        delta_over_a=delta_a,
        ceiling=ceiling,
        lambda_ceiling=lambda_ceiling,
        device=device,
    )

    passing_pool = [final_masks_128[i] for i in range(total_n) if final_pass_flags[i]]
    unique_pool = count_unique_d4_periodic(np.stack(passing_pool, axis=0)) if passing_pool else 0

    cluster_winners: list[dict[str, Any]] = []
    for c_idx in range(n_clusters):
        start = c_idx * n_per_cluster
        stop = start + n_per_cluster
        valid_local = [i for i in range(start, stop) if final_pass_flags[i]]
        if not valid_local:
            cluster_winners.append(
                {
                    "cluster_id": c_idx,
                    "drc_passed": False,
                    "raw_drc_passed": False,
                    "used_projection": False,
                    "mask": final_masks_128[start],
                    "pwe_rank_score": -1.0,
                    "pwe_upper_erode": float(u_er[start]),
                }
            )
            continue
        best_i = max(valid_local, key=lambda i: float(rank_scores[i]))
        cluster_winners.append(
            {
                "cluster_id": c_idx,
                "trajectory_index": int(best_i),
                "drc_passed": True,
                "raw_drc_passed": bool(raw_pass_flags[best_i]),
                "used_projection": bool(used_proj_flags[best_i]),
                "mask": final_masks_128[best_i],
                "pwe_rank_score": float(rank_scores[best_i]),
                "pwe_upper_erode": float(u_er[best_i]),
            }
        )

    winner_masks = [w["mask"] for w in cluster_winners if w["drc_passed"]]
    unique_winners = count_unique_d4_periodic(np.stack(winner_masks, axis=0)) if winner_masks else 0
    drc_stats = {
        "total_trajectories": total_n,
        "raw_0drc_count": int(sum(raw_pass_flags)),
        "raw_0drc_pass_rate": round(sum(raw_pass_flags) / float(total_n), 4),
        "delivered_0drc_count": int(sum(final_pass_flags)),
        "delivered_0drc_pass_rate": round(sum(final_pass_flags) / float(total_n), 4),
        "unique_0drc_pool_count": int(unique_pool),
        "unique_0drc_cluster_winners": int(unique_winners),
    }
    return drc_stats, cluster_winners


def _run_gpu_optimization_stage(
    cfg: dict[str, Any],
    *,
    tiers: dict[str, FabricationDrcSpec],
    operator: AnisotropicBlochOperator,
    device: str,
    log_fn: Callable[[str], None],
) -> tuple[float, dict[str, Any], list[dict[str, Any]], dict[tuple[str, str, int], np.ndarray]]:
    """Run AB-0 screening and paired AB-1 / AB-1-Nom / AB-5-TO optimization on GPU."""
    import torch

    opt_cfg = cfg["optimization"]
    n_clusters = int(opt_cfg["n_clusters"])
    families = list(opt_cfg["families"])
    n_fam = len(families)
    design_side = int(cfg["fabrication"]["design_grid_side"])
    drc_side = int(cfg["fabrication"]["drc_audit_side"])
    base_seed = int(cfg["seed"])

    gpu_t0 = time.perf_counter()
    method_ledger_summary: dict[str, Any] = {}
    mpb_tasks: list[dict[str, Any]] = []
    mask_registry: dict[tuple[str, str, int], np.ndarray] = {}
    k_2d = folded_bz_with_trim(int(cfg["mpb_2d"]["k_grid_side"]))
    mpb_cfg = cfg["mpb_2d"]
    eps_mat = float(opt_cfg["epsilon_material"])

    for t_idx, t_cfg in enumerate(cfg["tasks"]):
        task_id = str(t_cfg["task_id"])
        lb = int(t_cfg["lower_band"])
        drc_spec = tiers[str(t_cfg["tier"])]
        period_nm = float(t_cfg["period_nm"])
        ceiling = float(t_cfg["upper_frequency_ceiling"]) if t_cfg.get("upper_frequency_ceiling") is not None else None
        thresholds = drc_spec.normalized_thresholds(period_nm)
        delta_a = thresholds["etch_offset_over_a"]
        filt_r = float(opt_cfg["filter_scale_factor"]) * max(
            thresholds["min_bridge_over_a"], thresholds["min_hole_over_a"]
        )

        # 1. Sample 10 paired clusters x 4 procedural 0-DRC initial SDFs on design_side.
        inits_list: list[np.ndarray] = []
        for c_idx in range(n_clusters):
            for f_idx, fam in enumerate(families):
                s_val = base_seed + t_idx * 10000 + c_idx * 100 + f_idx * 7
                sdf0, _, _, _ = sample_fabrication_manifold_cell(
                    s_val,
                    side=design_side,
                    drc_spec=drc_spec,
                    lattice_period_nm=period_nm,
                    family=str(fam),
                )
                inits_list.append(sdf0.astype(np.float32))
        paired_inits = np.stack(inits_list, axis=0)

        # 2. Screen classical AB-0 parametric templates.
        cl_selected = _screen_classical_ab0_for_task(
            t_cfg,
            cfg["classical_baseline"],
            drc_spec=drc_spec,
            drc_side=drc_side,
            operator=operator,
            lambda_ceiling=float(opt_cfg["lambda_ceiling"]),
            device=device,
        )
        for c_i, entry in enumerate(cl_selected):
            mask_registry[(task_id, "AB-0", c_i)] = entry["mask"]
            mpb_tasks.append(
                {
                    "task_id": f"{task_id}__AB-0__{c_i}",
                    "group": task_id,
                    "name": entry["name"],
                    "lower_band": lb,
                    "eps_mat": eps_mat,
                    "resolution": int(mpb_cfg["resolution"]),
                    "period_nm": period_nm,
                    "delta_over_a": delta_a,
                    "mask": entry["mask"],
                    "k_points": k_2d,
                    "tol": float(mpb_cfg["eigensolver_tolerance"]),
                    "guard": int(mpb_cfg["band_guard_count"]),
                    "mesh_size": int(mpb_cfg["mesh_size"]),
                    "extra_meta": {"task_id": task_id, "method": "AB-0", "slot": c_i, "drc_passed": True},
                }
            )

        # 3. Run paired AB-1, AB-1-Nom, and AB-5-TO with identical operator call budgets.
        arms = [
            ("AB-1", int(opt_cfg["robust_steps"]), delta_a, False),
            ("AB-1-Nom", int(opt_cfg["nominal_steps"]), 0.0, False),
            ("AB-5-TO", int(opt_cfg["robust_steps"]), delta_a, True),
        ]
        method_ledger_summary[task_id] = {"filter_radius_over_a": round(filt_r, 5), "arms": {}}
        for arm_name, steps_n, etch_a, is_p4m in arms:
            arm_t0 = time.perf_counter()
            to_cfg = ConstrainedRobustToConfig(
                lower_band=lb,
                steps=steps_n,
                learning_rate=float(opt_cfg["learning_rate"]),
                filter_radius_over_a=filt_r,
                etch_offset_over_a=etch_a,
                beta_start=float(opt_cfg["beta_start"]),
                beta_end=float(opt_cfg["beta_end"]),
                envelope_temperature=float(opt_cfg["envelope_temperature"]),
                upper_frequency_ceiling=ceiling,
                lambda_ceiling=float(opt_cfg["lambda_ceiling"]),
                lambda_tv=float(opt_cfg["lambda_tv"]),
                fill_bounds=(float(opt_cfg["fill_bounds"][0]), float(opt_cfg["fill_bounds"][1])),
                lambda_fill=float(opt_cfg["lambda_fill"]),
                enforce_p4m=is_p4m,
            )
            res = run_constrained_robust_topology_optimization(
                operator, paired_inits, config=to_cfg, device=device
            )
            if device.startswith("cuda") and torch.cuda.is_available():
                torch.cuda.synchronize()
            arm_dt = time.perf_counter() - arm_t0

            drc_stats, winners = _audit_and_select_clusters(
                res.nominal_masks,
                n_clusters=n_clusters,
                n_per_cluster=n_fam,
                drc_side=drc_side,
                drc_spec=drc_spec,
                period_nm=period_nm,
                operator=operator,
                lower_band=lb,
                ceiling=ceiling,
                lambda_ceiling=float(opt_cfg["lambda_ceiling"]),
                device=device,
            )
            method_ledger_summary[task_id]["arms"][arm_name] = {
                "operator_solves_total": int(res.operator_solves),
                "operator_solves_per_cluster": int(res.operator_solves // n_clusters),
                "guided_steps": int(res.guided_steps),
                "gpu_runtime_s": round(arm_dt, 3),
                **drc_stats,
            }
            log_fn(
                f"Task {task_id} | {arm_name}: solves={res.operator_solves}, time={arm_dt:.2f}s, "
                f"raw_0drc={drc_stats['raw_0drc_count']}/{drc_stats['total_trajectories']}, "
                f"delivered_0drc={drc_stats['delivered_0drc_count']}/{drc_stats['total_trajectories']}"
            )
            for w in winners:
                c_id = int(w["cluster_id"])
                mask_registry[(task_id, arm_name, c_id)] = w["mask"]
                mpb_tasks.append(
                    {
                        "task_id": f"{task_id}__{arm_name}__c{c_id}",
                        "group": task_id,
                        "name": f"{arm_name}_c{c_id}",
                        "lower_band": lb,
                        "eps_mat": eps_mat,
                        "resolution": int(mpb_cfg["resolution"]),
                        "period_nm": period_nm,
                        "delta_over_a": delta_a,
                        "mask": w["mask"],
                        "k_points": k_2d,
                        "tol": float(mpb_cfg["eigensolver_tolerance"]),
                        "guard": int(mpb_cfg["band_guard_count"]),
                        "mesh_size": int(mpb_cfg["mesh_size"]),
                        "extra_meta": {
                            "task_id": task_id,
                            "method": arm_name,
                            "cluster_id": c_id,
                            "drc_passed": bool(w["drc_passed"]),
                            "raw_drc_passed": bool(w["raw_drc_passed"]),
                            "used_projection": bool(w["used_projection"]),
                        },
                    }
                )

    if device.startswith("cuda") and torch.cuda.is_available():
        torch.cuda.empty_cache()
    gpu_elapsed = time.perf_counter() - gpu_t0
    return gpu_elapsed, method_ledger_summary, mpb_tasks, mask_registry


def _run_convergence_and_3d_soi_stage(
    cfg: dict[str, Any],
    champions: dict[tuple[str, str], dict[str, Any]],
    mask_registry: dict[tuple[str, str, int], np.ndarray],
    *,
    gds_dir: Path,
    log_fn: Callable[[str], None],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Verify r=128 & k=13 convergence, export GDSII, and run 3D 220 nm SOI MPB checks."""
    max_workers = int(cfg["resources"]["max_workers"])
    mpb_cfg = cfg["mpb_2d"]
    conv_res = int(mpb_cfg["convergence_resolution"])
    eps_mat = float(cfg["optimization"]["epsilon_material"])

    conv_tasks: list[dict[str, Any]] = []
    base_by_task: dict[str, dict[str, Any]] = {}
    slab_tasks: list[dict[str, Any]] = []
    s_cfg = cfg["slab_3d_soi"]
    k_3d = np.asarray(s_cfg["k_points_2d"], dtype=np.float64)

    for t_cfg in cfg["tasks"]:
        t_id = str(t_cfg["task_id"])
        lb = int(t_cfg["lower_band"])
        p_nm = float(t_cfg["period_nm"])
        clad = str(t_cfg["cladding_3d"])
        h_over_a = float(s_cfg["slab_thickness_nm"]) / p_nm

        if (t_id, "AB-1") in champions:
            champ_row = champions[(t_id, "AB-1")]
            base_by_task[t_id] = champ_row
            c_slot = int(champ_row["extra_meta"]["cluster_id"])
            champ_mask = mask_registry[(t_id, "AB-1", c_slot)]
            write_periodic_cell_gds(
                gds_dir / f"{t_id}_AB1_champion.gds",
                champ_mask,
                lattice_period_nm=p_nm,
                cell_name=f"{t_id}_AB1",
            )
            for k_side in mpb_cfg["convergence_k_grid_sides"]:
                conv_tasks.append(
                    {
                        "task_id": f"{t_id}__conv_r{conv_res}_k{k_side}",
                        "group": "convergence_check",
                        "name": f"{t_id}_AB1_c{c_slot}_r{conv_res}_k{k_side}",
                        "lower_band": lb,
                        "eps_mat": eps_mat,
                        "resolution": conv_res,
                        "period_nm": p_nm,
                        "delta_over_a": float(champ_row["delta_over_a"]),
                        "mask": champ_mask,
                        "k_points": folded_bz_with_trim(int(k_side)),
                        "tol": float(mpb_cfg["eigensolver_tolerance"]),
                        "guard": int(mpb_cfg["band_guard_count"]),
                        "mesh_size": int(mpb_cfg["mesh_size"]),
                        "extra_meta": {"task_id": t_id, "k_grid_side": int(k_side)},
                    }
                )
            slab_tasks.append(
                {
                    "name": f"{t_id}_AB1_c{c_slot}",
                    "geometry_kind": "AB-1_0DRC_champion",
                    "lower_band": lb,
                    "cladding": clad,
                    "period_nm": p_nm,
                    "h_over_a": h_over_a,
                    "mask": champ_mask,
                    "k_points": k_3d,
                    "lz": float(s_cfg["supercell_lz_over_a"]),
                    "res_xy": int(s_cfg["resolution_xy"]),
                    "res_z": int(s_cfg["resolution_z"]),
                    "eps_si": float(s_cfg["epsilon_si_1550"]),
                    "eps_box": float(s_cfg["epsilon_sio2_1550"]),
                    "tol": float(s_cfg["eigensolver_tolerance"]),
                    "mesh_size": int(s_cfg["mesh_size"]),
                }
            )

        if (t_id, "AB-0") in champions:
            ab0_row = champions[(t_id, "AB-0")]
            ab0_slot = int(ab0_row["extra_meta"]["slot"])
            ab0_mask = mask_registry[(t_id, "AB-0", ab0_slot)]
            slab_tasks.append(
                {
                    "name": f"{t_id}_AB0_{ab0_row['name']}",
                    "geometry_kind": "AB-0_0DRC_classical",
                    "lower_band": lb,
                    "cladding": clad,
                    "period_nm": p_nm,
                    "h_over_a": h_over_a,
                    "mask": ab0_mask,
                    "k_points": k_3d,
                    "lz": float(s_cfg["supercell_lz_over_a"]),
                    "res_xy": int(s_cfg["resolution_xy"]),
                    "res_z": int(s_cfg["resolution_z"]),
                    "eps_si": float(s_cfg["epsilon_si_1550"]),
                    "eps_box": float(s_cfg["epsilon_sio2_1550"]),
                    "tol": float(s_cfg["eigensolver_tolerance"]),
                    "mesh_size": int(s_cfg["mesh_size"]),
                }
            )

    spawn_ctx = multiprocessing.get_context("spawn")
    log_fn(f"Stage 3A: Running {len(conv_tasks)} high-resolution (r={conv_res}) 2D MPB convergence checks...")
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=spawn_ctx) as pool:
        conv_raw = list(pool.map(solve_2d_three_scenario_worker, conv_tasks))

    conv_rows: list[dict[str, Any]] = []
    for r in conv_raw:
        t_id = str(r["extra_meta"]["task_id"])
        base = base_by_task[t_id]
        max_edge_shift = max(
            abs(float(r["erode_lower"]) - float(base["erode_lower"])),
            abs(float(r["dilate_upper"]) - float(base["dilate_upper"])),
        )
        conv_rows.append(
            {
                "task_id": t_id,
                "k_grid_side": int(r["extra_meta"]["k_grid_side"]),
                "resolution": int(r["resolution"]),
                "r64_common_rel_gap": round(float(base["common_rel_gap"]), 5),
                "highres_common_rel_gap": round(float(r["common_rel_gap"]), 5),
                "abs_rel_gap_diff": round(abs(float(r["common_rel_gap"]) - float(base["common_rel_gap"])), 5),
                "max_endpoint_edge_shift": round(max_edge_shift, 6),
                "monotonicity_holds": bool(r["monotonicity_holds"]),
            }
        )

    log_fn(f"Stage 3B: Running {len(slab_tasks)} 3D 220 nm SOI guided-mode & light-cone evaluations...")
    with ProcessPoolExecutor(max_workers=min(max_workers, len(slab_tasks)), mp_context=spawn_ctx) as pool:
        slab_rows = list(pool.map(solve_3d_slab_worker, slab_tasks))

    return conv_rows, slab_rows


def run_fabphys_p1_baseline(config_path: str | Path, *, run_root: str | Path = "runs") -> Path:
    """Execute full EXP-INV-944 (A-P1) no-diffusion constrained robust TO campaign."""
    started = time.perf_counter()
    cfg_file = Path(config_path).resolve()
    cfg = yaml.safe_load(cfg_file.read_text(encoding="utf-8"))
    exp_id = str(cfg["experiment_id"])
    if exp_id != "EXP-INV-944":
        raise ValueError(f"expected experiment_id EXP-INV-944, got {exp_id}")

    repo_root = cfg_file.parents[2]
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

    tiers = {
        k: FabricationDrcSpec.from_mapping(v) for k, v in cfg["fabrication"]["tiers"].items()
    }
    opt_cfg = cfg["optimization"]
    design_side = int(cfg["fabrication"]["design_grid_side"])
    operator = AnisotropicBlochOperator(
        (design_side, design_side),
        k_grid_side=int(opt_cfg["k_grid_side"]),
        max_g2=int(opt_cfg["max_g2"]),
        num_bands=8,
        anisotropic=True,
        epsilon=(1.0, float(opt_cfg["epsilon_material"])),
    )

    device = str(cfg["resources"]["device"])
    max_workers = int(cfg["resources"]["max_workers"])

    gpu_s, ledger_summary, mpb_tasks, mask_registry = _run_gpu_optimization_stage(
        cfg, tiers=tiers, operator=operator, device=device, log_fn=_log
    )

    cpu_t0 = time.perf_counter()
    spawn_ctx = multiprocessing.get_context("spawn")
    _log(f"Stage 2: Running {len(mpb_tasks)} 3-scenario full-BZ 2D TE MPB evaluations across {max_workers} workers...")
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=spawn_ctx) as pool:
        mpb_results = list(pool.map(solve_2d_three_scenario_worker, mpb_tasks))

    task_summaries, champions = aggregate_task_comparisons(cfg, mpb_results, ledger_summary)
    conv_rows, slab_rows = _run_convergence_and_3d_soi_stage(
        cfg, champions, mask_registry, gds_dir=gds_dir, log_fn=_log
    )
    cpu_s = time.perf_counter() - cpu_t0
    total_wall_s = time.perf_counter() - started

    mono_all = all(bool(r["monotonicity_holds"]) for r in mpb_results) and all(
        bool(r["monotonicity_holds"]) for r in conv_rows
    )
    tasks_beating_ab0 = sum(
        ts["arms"]["AB-1"]["max_common_rel_gap"] > ts["classical_ab0_best"]["common_rel_gap"]
        and ts["arms"]["AB-1"]["mean_common_rel_gap"] > ts["classical_ab0_best"]["common_rel_gap"]
        for ts in task_summaries.values()
    )
    tasks_beating_nom = sum(
        ts["paired_comparisons"]["ab1_minus_ab1_nom"]["ci95_low"] > 0.0
        for ts in task_summaries.values()
    )
    max_conv_shift = max((float(r["max_endpoint_edge_shift"]) for r in conv_rows), default=0.0)

    slab_by_name = {str(r["name"]): r for r in slab_rows}
    t2_survives = any(
        k.startswith("T2_B2B3_EBL_BOX_AB1") and bool(v["survives_below_light_cone"]) and float(v["guided_rel_gap"]) > 0.0
        for k, v in slab_by_name.items()
    )
    t4_survives = any(
        k.startswith("T4_B4B5_EBL_LC_AB1") and bool(v["survives_below_light_cone"]) and float(v["guided_rel_gap"]) > 0.0
        for k, v in slab_by_name.items()
    )

    gate_p1_1 = bool(mono_all and tasks_beating_ab0 >= 3)
    gate_p1_2 = bool(tasks_beating_nom >= 3 and max_conv_shift <= 0.0025)
    gate_p1_3 = bool(t2_survives and t4_survives)

    with (out_dir / "history.csv").open("w", encoding="utf-8", newline="") as fh:
        fields = [
            "group", "name", "lower_band", "period_nm", "nominal_rel_gap",
            "erode_rel_gap", "dilate_rel_gap", "erode_lower_drift", "dilate_upper_drift",
            "total_edge_drift", "common_rel_gap", "drift_to_nominal_ratio",
            "erode_upper", "monotonicity_holds",
        ]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for r in mpb_results:
            writer.writerow({k: r.get(k) for k in fields})

    metrics = {
        "experiment_id": exp_id,
        "stage": "A-P1",
        "wall_clock_seconds": round(total_wall_s, 3),
        "gpu_stage_seconds": round(gpu_s, 3),
        "gpu_hours": round(gpu_s / 3600.0, 5),
        "cpu_mpb_stage_seconds": round(cpu_s, 3),
        "estimated_cpu_core_hours": round(cpu_s * max_workers / 3600.0, 4),
        "monotonicity_all_hold": mono_all,
        "mpb_3scenario_evaluations": len(mpb_results) + len(conv_rows),
        "slab_3d_evaluations": len(slab_rows),
        "tasks_beating_ab0_mean_and_max": int(tasks_beating_ab0),
        "tasks_ab1_ci95_above_ab1_nom": int(tasks_beating_nom),
        "max_r128_endpoint_edge_shift": round(max_conv_shift, 6),
        "t2_box_3d_survives": t2_survives,
        "t4_b4b5_3d_survives": t4_survives,
        "gates": {
            "gate_p1_1_beats_classical_0drc": gate_p1_1,
            "gate_p1_2_robust_drift_and_convergence": gate_p1_2,
            "gate_p1_3_soi3d_light_cone_anchoring": gate_p1_3,
            "all_passed": bool(gate_p1_1 and gate_p1_2 and gate_p1_3),
        },
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "results.json").write_text(
        json.dumps(
            {
                "experiment_id": exp_id,
                "metrics": metrics,
                "task_summaries": task_summaries,
                "convergence_r128_checks": conv_rows,
                "slab_3d_soi_light_cone": slab_rows,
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
                "gpu_hours": round(gpu_s / 3600.0, 5),
                "estimated_cpu_core_hours": round(cpu_s * max_workers / 3600.0, 4),
                "max_workers": max_workers,
                "config_path": str(cfg_file.relative_to(repo_root).as_posix()),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    _log(f"Completed {exp_id} in {total_wall_s:.2f}s; all_passed={metrics['gates']['all_passed']}")
    return out_dir


run_exp_inv_944 = run_fabphys_p1_baseline


if __name__ == "__main__":
    run_fabphys_p1_baseline(
        sys.argv[1] if len(sys.argv) > 1 else "configs/research/exp_inv_944_p1_constrained_robust_to.yaml"
    )

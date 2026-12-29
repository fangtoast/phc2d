"""Paired cluster statistics and champion selection for the FabPhys P1 baseline.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from phc2d.workflows.inverse.fabphys_p0_workers import paired_bootstrap_ci


def aggregate_task_comparisons(
    cfg: dict[str, Any],
    mpb_results: list[dict[str, Any]],
    method_ledger_summary: dict[str, Any],
) -> tuple[dict[str, Any], dict[tuple[str, str], dict[str, Any]]]:
    """Compute paired 10-cluster statistics, bootstrap 95% CIs, and select task champions."""
    n_clusters = int(cfg["optimization"]["n_clusters"])
    by_task: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for row in mpb_results:
        meta = row["extra_meta"]
        t_id = str(meta["task_id"])
        m_id = str(meta["method"])
        by_task.setdefault(t_id, {}).setdefault(m_id, []).append(row)

    task_summaries: dict[str, Any] = {}
    champions: dict[tuple[str, str], dict[str, Any]] = {}

    for t_cfg in cfg["tasks"]:
        t_id = str(t_cfg["task_id"])
        ceiling = float(t_cfg["upper_frequency_ceiling"])
        t_bucket = by_task.get(t_id, {})

        # Classical AB-0 best 0-DRC template
        ab0_rows = t_bucket.get("AB-0", [])
        if ab0_rows:
            best_ab0 = max(ab0_rows, key=lambda r: float(r["common_rel_gap"]))
            champions[(t_id, "AB-0")] = best_ab0
            ab0_best_com = float(best_ab0["common_rel_gap"])
            ab0_best_nom = float(best_ab0["nominal_rel_gap"])
            ab0_best_name = str(best_ab0["name"])
        else:
            ab0_best_com, ab0_best_nom, ab0_best_name = 0.0, 0.0, "none"

        arm_vectors: dict[str, np.ndarray] = {}
        arm_stats: dict[str, Any] = {}

        for arm in ("AB-1", "AB-1-Nom", "AB-5-TO"):
            rows = sorted(t_bucket.get(arm, []), key=lambda r: int(r["extra_meta"]["cluster_id"]))
            vec = np.zeros((n_clusters,), dtype=np.float64)
            nom_vec = np.zeros((n_clusters,), dtype=np.float64)
            drifts: list[float] = []
            valid_rows: list[dict[str, Any]] = []
            for r in rows:
                c_id = int(r["extra_meta"]["cluster_id"])
                if bool(r["extra_meta"]["drc_passed"]):
                    vec[c_id] = float(r["common_rel_gap"])
                    nom_vec[c_id] = float(r["nominal_rel_gap"])
                    valid_rows.append(r)
                    if r["drift_to_nominal_ratio"] is not None:
                        drifts.append(float(r["drift_to_nominal_ratio"]))
            arm_vectors[arm] = vec
            if valid_rows:
                best_row = max(valid_rows, key=lambda r: float(r["common_rel_gap"]))
                champions[(t_id, arm)] = best_row
                best_u_er = float(best_row["erode_upper"])
            else:
                best_u_er = float("nan")

            ledger_info = method_ledger_summary[t_id]["arms"][arm]
            arm_stats[arm] = {
                "mean_common_rel_gap": round(float(vec.mean()), 5),
                "median_common_rel_gap": round(float(np.median(vec)), 5),
                "std_common_rel_gap": round(float(vec.std(ddof=1)) if n_clusters > 1 else 0.0, 5),
                "max_common_rel_gap": round(float(vec.max()), 5),
                "mean_nominal_rel_gap": round(float(nom_vec.mean()), 5),
                "max_nominal_rel_gap": round(float(nom_vec.max()), 5),
                "mean_drift_to_nominal_ratio": round(float(np.mean(drifts)), 4) if drifts else None,
                "champion_erode_upper_freq": round(best_u_er, 5) if np.isfinite(best_u_er) else None,
                "champion_below_2d_ceiling_target": bool(np.isfinite(best_u_er) and best_u_er <= ceiling + 0.03),
                "per_cluster_common_rel_gap": [round(float(v), 5) for v in vec],
                **ledger_info,
            }

        diff_vs_nom = arm_vectors["AB-1"] - arm_vectors["AB-1-Nom"]
        diff_vs_p4m = arm_vectors["AB-1"] - arm_vectors["AB-5-TO"]
        diff_vs_ab0 = arm_vectors["AB-1"] - ab0_best_com

        ci_nom = paired_bootstrap_ci(diff_vs_nom, seed=20269441)
        ci_p4m = paired_bootstrap_ci(diff_vs_p4m, seed=20269442)
        ci_ab0 = paired_bootstrap_ci(diff_vs_ab0, seed=20269443)

        task_summaries[t_id] = {
            "lower_band": int(t_cfg["lower_band"]),
            "tier": str(t_cfg["tier"]),
            "period_nm": float(t_cfg["period_nm"]),
            "upper_frequency_ceiling": ceiling,
            "cladding_3d": str(t_cfg["cladding_3d"]),
            "classical_ab0_best": {
                "name": ab0_best_name,
                "common_rel_gap": round(ab0_best_com, 5),
                "nominal_rel_gap": round(ab0_best_nom, 5),
            },
            "arms": arm_stats,
            "paired_comparisons": {
                "ab1_minus_ab1_nom": {
                    "mean_diff": round(float(diff_vs_nom.mean()), 5),
                    "ci95_low": round(ci_nom[0], 5),
                    "ci95_high": round(ci_nom[1], 5),
                    "win_clusters": int(np.sum(diff_vs_nom > 1e-6)),
                },
                "ab1_minus_ab5_p4m": {
                    "mean_diff": round(float(diff_vs_p4m.mean()), 5),
                    "ci95_low": round(ci_p4m[0], 5),
                    "ci95_high": round(ci_p4m[1], 5),
                    "win_clusters": int(np.sum(diff_vs_p4m > 1e-6)),
                },
                "ab1_minus_ab0_best": {
                    "mean_diff": round(float(diff_vs_ab0.mean()), 5),
                    "ci95_low": round(ci_ab0[0], 5),
                    "ci95_high": round(ci_ab0[1], 5),
                    "clusters_beating_ab0": int(np.sum(diff_vs_ab0 > 1e-6)),
                },
            },
        }
    return task_summaries, champions

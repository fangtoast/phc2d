"""Reconcile evaluation shards and apply preregistered promotion rules."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import yaml

from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.artifacts.forward_tables import read_csv_rows as _read_csv
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.evidence import (
    _read_json,
    _write_csv,
    _write_json,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.protocol import (
    EXPECTED_EXECUTABLE_CELLS,
    EXPECTED_NOT_APPLICABLE_CELLS,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.report import (
    render_final_markdown_report,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.summaries import (
    _native_per_band_summary,
    _paired_bootstrap,
    _plot_summaries,
    _summary,
)
from phc2d.workflows.forward.model_upgrades.held_out import DIRECT_BASELINES


def finalize_evaluation_campaign(
    campaign_dir: str | Path,
    *,
    repository_root: str | Path = ".",
) -> Path:
    """Aggregate all shards and apply the preregistered promotion rules."""

    root = Path(repository_root).resolve()
    campaign = _resolve(root, campaign_dir)
    config = yaml.safe_load((campaign / "config.resolved.yaml").read_text(encoding="utf-8"))
    plan = _read_csv(campaign / "evaluation_plan.csv")
    planned = [row for row in plan if row["planned_status"] == "planned"]
    not_applicable = [row for row in plan if row["planned_status"] != "planned"]
    if len(planned) != EXPECTED_EXECUTABLE_CELLS or len(not_applicable) != EXPECTED_NOT_APPLICABLE_CELLS:
        raise RuntimeError("evaluation plan identity changed before finalization")
    completed, band_rows, sample_lookup, shard_metrics = collect_shard_evidence(campaign, config, planned)
    _write_csv(campaign / "evaluation_cells.csv", completed)
    _write_csv(campaign / "per_band_metrics.csv", band_rows)
    _write_csv(campaign / "native_per_band_summary.csv", _native_per_band_summary(band_rows, completed))
    _write_csv(campaign / "not_applicable_cells.csv", not_applicable)
    native_rows = [row for row in completed if row["contract"].startswith("native")]
    cross_rows = [row for row in completed if row["contract"].startswith("cross_lane")]
    resolution_rows = [row for row in completed if row["contract"] == "zero_shot_input_resolution"]
    native_summary = _summary(native_rows, ("source_group", "model", "head", "source_lane", "target_lane"))
    cross_summary = _summary(cross_rows, ("model", "head", "source_lane", "target_lane"))
    resolution_summary = _summary(
        resolution_rows,
        ("model", "head", "source_lane", "target_lane", "evaluation_resolution"),
    )
    _write_csv(campaign / "native_test_summary.csv", native_summary)
    _write_csv(campaign / "cross_lane_summary.csv", cross_summary)
    _write_csv(campaign / "resolution_transfer_summary.csv", resolution_summary)
    native_lookup = {
        (row["source_group"], row["model"], row["target_lane"]): row for row in native_summary
    }

    grouped_samples: dict[tuple[str, str, str], tuple[np.ndarray, np.ndarray]] = {}
    grouped_native: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in native_rows:
        grouped_native[(row["source_group"], row["model"], row["target_lane"])].append(row)
    for key, rows in grouped_native.items():
        rows = sorted(rows, key=lambda row: int(row["seed"]))
        arrays = [sample_lookup[row["evaluation_id"]] for row in rows]
        if len(arrays) != 3 or any(not np.array_equal(arrays[0][0], item[0]) for item in arrays[1:]):
            raise RuntimeError(f"paired seed sample contract mismatch: {key}")
        grouped_samples[key] = (arrays[0][0], np.mean(np.stack([item[1] for item in arrays]), axis=0))

    comparisons: list[dict[str, Any]] = []

    def compare(
        *,
        comparison: str,
        model: str,
        lane: str,
        reference_group: str,
        reference_model: str,
        seed: int,
    ) -> dict[str, Any]:
        upgrade_key = ("upgrade50k", model, lane)
        reference_key = (reference_group, reference_model, lane)
        upgrade_indices, upgrade_values = grouped_samples[upgrade_key]
        reference_indices, reference_values = grouped_samples[reference_key]
        if not np.array_equal(upgrade_indices, reference_indices):
            raise RuntimeError(f"paired test indices differ: {comparison}/{model}/{lane}")
        estimate, low, high = _paired_bootstrap(
            upgrade_values - reference_values,
            seed=seed,
            replicates=int(config["bootstrap_replicates"]),
        )
        upgrade_mean = float(native_lookup[upgrade_key]["mean_mre_pct"])
        reference_mean = float(native_lookup[reference_key]["mean_mre_pct"])
        record = {
            "comparison": comparison,
            "model": model,
            "lane": lane,
            "reference_group": reference_group,
            "reference_model": reference_model,
            "upgrade_mean_mre_pct": upgrade_mean,
            "reference_mean_mre_pct": reference_mean,
            "relative_improvement": (reference_mean - upgrade_mean) / reference_mean,
            "upgrade_minus_reference_mre_pct_points": estimate,
            "ci95_low": low,
            "ci95_high": high,
            "paired_sample_count": int(upgrade_values.size),
            "bootstrap_replicates": int(config["bootstrap_replicates"]),
        }
        comparisons.append(record)
        return record

    direct_comparisons: dict[tuple[str, str], dict[str, Any]] = {}
    counter = 0
    for model, baseline_model in DIRECT_BASELINES.items():
        if model == "dual_lane_band_operator_v1":
            continue
        for lane in ("B", "G"):
            direct_comparisons[(model, lane)] = compare(
                comparison="direct_baseline",
                model=model,
                lane=lane,
                reference_group="baseline40k_e200",
                reference_model=baseline_model,
                seed=20260809 + counter,
            )
            counter += 1
    fno_comparisons: dict[tuple[str, str], dict[str, Any]] = {}
    for model in DIRECT_BASELINES:
        for lane in ("B", "G"):
            fno_comparisons[(model, lane)] = compare(
                comparison="current_best_fno_e200",
                model=model,
                lane=lane,
                reference_group="baseline40k_e200",
                reference_model="fno2d_band_v2",
                seed=20260809 + counter,
            )
            counter += 1
    independent_models = tuple(model for model in DIRECT_BASELINES if model != "dual_lane_band_operator_v1")
    best_independent: dict[str, str] = {}
    joint_comparisons: dict[str, dict[str, Any]] = {}
    for lane in ("B", "G"):
        best_model = min(
            independent_models,
            key=lambda model: float(native_lookup[("upgrade50k", model, lane)]["mean_mre_pct"]),
        )
        best_independent[lane] = best_model
        joint_comparisons[lane] = compare(
            comparison="joint_vs_best_independent_upgrade",
            model="dual_lane_band_operator_v1",
            lane=lane,
            reference_group="upgrade50k",
            reference_model=best_model,
            seed=20260809 + counter,
        )
        counter += 1
    _write_csv(campaign / "paired_bootstrap_comparisons.csv", comparisons)

    promotion: list[dict[str, Any]] = []
    for model in independent_models:
        lanes = [direct_comparisons[(model, lane)] for lane in ("B", "G")]
        improvements = [float(row["relative_improvement"]) for row in lanes]
        significant_ten = [
            value >= 0.10 and float(row["ci95_high"]) < 0.0
            for value, row in zip(improvements, lanes, strict=True)
        ]
        parameter_count = int(native_lookup[("upgrade50k", model, "B")]["parameter_count"])
        artifacts_ok = 2_000_000 <= parameter_count <= 8_000_000
        promoted = any(significant_ten) and min(improvements) >= -0.03 and artifacts_ok
        if promoted:
            status = "promoted_over_direct_baseline"
        elif min(improvements) < -0.03:
            status = "regressed"
        elif max(improvements) > 0.0:
            status = "local_improvement_only"
        else:
            status = "no_clear_gain"
        promotion.append(
            {
                "model": model,
                "status": status,
                "parameter_count": parameter_count,
                "parameter_budget_met": artifacts_ok,
                "binary_relative_improvement": improvements[0],
                "graded_relative_improvement": improvements[1],
                "binary_ci95_high": lanes[0]["ci95_high"],
                "graded_ci95_high": lanes[1]["ci95_high"],
            }
        )
    overall_fno_models = []
    for model in DIRECT_BASELINES:
        rows = [fno_comparisons[(model, lane)] for lane in ("B", "G")]
        if all(float(row["relative_improvement"]) >= 0.05 and float(row["ci95_high"]) < 0.0 for row in rows):
            overall_fno_models.append(model)
    joint_native = {lane: native_lookup[("upgrade50k", "dual_lane_band_operator_v1", lane)] for lane in ("B", "G")}
    joint_degradation = {
        lane: -float(joint_comparisons[lane]["relative_improvement"]) for lane in ("B", "G")
    }
    joint_worst_regression = {
        lane: (
            float(joint_native[lane]["worst_seed_mre_pct"])
            - float(native_lookup[("upgrade50k", best_independent[lane], lane)]["worst_seed_mre_pct"])
        )
        / float(native_lookup[("upgrade50k", best_independent[lane], lane)]["worst_seed_mre_pct"])
        for lane in ("B", "G")
    }
    joint_params = int(joint_native["B"]["parameter_count"])
    independent_params = sum(
        int(native_lookup[("upgrade50k", best_independent[lane], lane)]["parameter_count"])
        for lane in ("B", "G")
    )
    joint_checkpoint_bytes = float(joint_native["B"]["checkpoint_bytes_mean"])
    independent_checkpoint_bytes = sum(
        float(native_lookup[("upgrade50k", best_independent[lane], lane)]["checkpoint_bytes_mean"])
        for lane in ("B", "G")
    )
    checkpoint_storage_fraction = joint_checkpoint_bytes / independent_checkpoint_bytes
    joint_replace = (
        all(value <= 0.03 for value in joint_degradation.values())
        and joint_params <= 0.60 * independent_params
        and checkpoint_storage_fraction <= 0.60
        and all(value <= 0.05 for value in joint_worst_regression.values())
    )
    promotion.append(
        {
            "model": "dual_lane_band_operator_v1",
            "status": "joint_replacement_promoted" if joint_replace else "joint_replacement_not_met",
            "parameter_count": joint_params,
            "independent_parameter_count_sum": independent_params,
            "parameter_fraction": joint_params / independent_params,
            "joint_checkpoint_bytes_mean": joint_checkpoint_bytes,
            "independent_checkpoint_bytes_mean_sum": independent_checkpoint_bytes,
            "checkpoint_storage_fraction": checkpoint_storage_fraction,
            "best_binary_independent": best_independent["B"],
            "best_graded_independent": best_independent["G"],
            "binary_relative_degradation": joint_degradation["B"],
            "graded_relative_degradation": joint_degradation["G"],
            "binary_worst_seed_relative_regression": joint_worst_regression["B"],
            "graded_worst_seed_relative_regression": joint_worst_regression["G"],
        }
    )
    _write_csv(campaign / "promotion_decisions.csv", promotion)
    _write_csv(campaign / "resource_summary.csv", shard_metrics)
    _plot_summaries(campaign, native_summary, cross_summary, resolution_summary)
    total_wall = sum(float(row["wall_time_total_s"]) for row in shard_metrics)
    _write_json(
        campaign / "metrics.json",
        {
            "native_evaluation_rows": len(native_rows),
            "cross_lane_evaluation_rows": len(cross_rows),
            "resolution_evaluation_rows": len(resolution_rows),
            "not_applicable_rows": len(not_applicable),
            "bootstrap_comparisons": len(comparisons),
            "bootstrap_replicates": int(config["bootstrap_replicates"]),
            "sum_shard_wall_time_s": total_wall,
        },
    )
    _write_json(
        campaign / "results.json",
        {
            "status": "formal_upgrade_50k_evaluation_success",
            "formal_completed": True,
            "promoted_over_direct_baseline": [
                row["model"] for row in promotion if row["status"] == "promoted_over_direct_baseline"
            ],
            "overall_better_than_current_fno_models": overall_fno_models,
            "overall_better_than_current_fno": bool(overall_fno_models),
            "joint_replacement_status": promotion[-1]["status"],
            "cross_lane_evidence_role": "domain_shift_diagnostic",
            "resolution_evidence_role": "zero_shot_input_resolution_not_physical_convergence",
            "threshold_diagnostic_status": "pending_frozen_winner_only",
            "next_gate": "final_report_and_human_understanding_record",
        },
    )
    _write_json(
        campaign / "run.meta.json",
        {
            "script": "python -m phc2d.forward.full_cell_upgrade_50k_evaluation finalize",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "plan_hash": config["plan_hash"],
        },
    )
    _write_csv(campaign / "history.csv", completed)
    (campaign / "run.log").write_text("formal frozen upgrade 50k evaluation finalized.\n", encoding="utf-8")
    render_final_markdown_report(campaign, threshold_dir=None, repository_root=root)
    return campaign


def collect_shard_evidence(
    campaign: Path,
    config: Mapping[str, Any],
    planned: Sequence[Mapping[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, tuple[np.ndarray, np.ndarray]], list[dict[str, Any]]]:
    """Require complete shards, matching plan hashes, and exactly one sample archive per cell."""
    completed: list[dict[str, Any]] = []
    band_rows: list[dict[str, Any]] = []
    sample_lookup: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    shard_metrics: list[dict[str, Any]] = []
    for shard_id in range(int(config["shard_count"])):
        shard = campaign / "shards" / f"shard_{shard_id:02d}"
        required = (
            "run.log",
            "run.meta.json",
            "config.resolved.yaml",
            "results.json",
            "metrics.json",
            "history.csv",
            "evaluation_cells.csv",
            "per_band_metrics.csv",
            "sample_metrics.npz",
            "n40_profile.csv",
            "n40_profile.json",
        )
        missing = [name for name in required if not (shard / name).is_file() or not (shard / name).stat().st_size]
        if missing:
            raise RuntimeError(f"evaluation shard {shard_id} is incomplete: {missing}")
        result = _read_json(shard / "results.json")
        profile = _read_json(shard / "n40_profile.json")
        metrics = _read_json(shard / "metrics.json")
        if result.get("status") != "formal_upgrade_50k_evaluation_shard_success":
            raise RuntimeError(f"evaluation shard {shard_id} did not succeed")
        if result.get("plan_hash") != config["plan_hash"] or profile.get("status") != "profile_collected":
            raise RuntimeError(f"evaluation shard {shard_id} identity/profile mismatch")
        shard_rows = _read_csv(shard / "evaluation_cells.csv")
        for row in shard_rows:
            row["evaluation_peak_gpu_memory_mb"] = float(metrics["peak_gpu_memory_mb"])
        completed.extend(shard_rows)
        band_rows.extend(_read_csv(shard / "per_band_metrics.csv"))
        shard_metrics.append({"shard_id": shard_id, **metrics, **profile})
        with np.load(shard / "sample_metrics.npz", allow_pickle=False) as payload:
            ids = payload["evaluation_ids"].astype(str).tolist()
            indices = payload["dataset_indices"]
            values = payload["sample_mre_pct"]
        for index, evaluation_id in enumerate(ids):
            if evaluation_id in sample_lookup:
                raise RuntimeError(f"duplicate sample metrics: {evaluation_id}")
            sample_lookup[evaluation_id] = (indices[index].astype(np.int64), values[index].astype(np.float64))
    expected_ids = {row["evaluation_id"] for row in planned}
    actual_ids = {row["evaluation_id"] for row in completed}
    if len(completed) != EXPECTED_EXECUTABLE_CELLS or actual_ids != expected_ids or set(sample_lookup) != expected_ids:
        raise RuntimeError("evaluation shards do not exactly cover the frozen plan")
    return completed, band_rows, sample_lookup, shard_metrics

"""Reconcile scale-study shards, report metrics and publish the campaign manifest."""

from __future__ import annotations

import hashlib
import os
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import yaml

from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.artifacts.forward_tables import read_csv_rows as _read_csv
from phc2d.workflows.forward.full_cell_study.aggregate_wave import MODELS, SEEDS
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.evidence import (
    _read_json,
    _write_csv,
    _write_json,
)
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.protocol import (
    EXPECTED_CURRENT_40K,
    EXPECTED_EXECUTABLE_CELLS,
    EXPECTED_LEGACY_ABLATION,
    EXPECTED_LEGACY_MAIN,
    EXPECTED_NOT_APPLICABLE_CELLS,
)
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.summaries import (
    _bootstrap_pair,
    _plot_evaluation_summary,
    _summary,
)


def finalize_evaluation_campaign(
    *,
    campaign_dir: str | Path,
    repository_root: str | Path = ".",
) -> Path:
    root = Path(repository_root).resolve()
    campaign = _resolve(root, campaign_dir)
    resolved = yaml.safe_load((campaign / "config.resolved.yaml").read_text(encoding="utf-8"))
    plan = _read_csv(campaign / "evaluation_plan.csv")
    inventory = _read_csv(campaign / "checkpoint_inventory.csv")
    _write_csv(
        campaign / "legacy_checkpoint_manifest.csv",
        [row for row in inventory if str(row["source_group"]).startswith("legacy10k")],
    )
    training_campaign = _read_json(_resolve(root, resolved["paths"]["training_campaign_status"]))
    _write_csv(
        campaign / "training_wave_manifest.csv",
        [
            {
                "index": wave["index"],
                "key": wave["key"],
                "representation": wave["representation"],
                "train_size": wave["train_size"],
                "max_epochs": wave["max_epochs"],
                "resolution": wave["resolution"],
                "status": wave["status"],
                "planned_runs": wave["planned_runs"],
                "manifest": wave["manifest"],
                "aggregation_dir": wave["aggregation_dir"],
                "job_ids": "|".join(str(value) for value in wave["job_ids"]),
            }
            for wave in training_campaign["waves"]
        ],
    )
    _write_csv(
        campaign / "cross_evaluation_manifest.csv",
        [row for row in plan if "cross" in str(row["contracts"])],
    )
    executable_plan = {row["evaluation_id"]: row for row in plan if row["planned_status"] == "planned"}
    completed_rows, sample_metrics, resource_rows = collect_shard_evidence(campaign, resolved, executable_plan)
    all_rows: list[dict[str, Any]] = sorted(completed_rows, key=lambda row: int(row["plan_index"]))
    for row in plan:
        if row["planned_status"] != "planned":
            all_rows.append(
                {
                    **row,
                    "status": row["planned_status"],
                    "bands_2_10_mre_pct": "",
                    "mae": "",
                    "rmse": "",
                    "sample_count": 0,
                    "source_normalization_reused": True,
                    "fine_tuned": False,
                    "selection_influence": False,
                }
            )
    all_rows.sort(key=lambda row: int(row["plan_index"]))
    _write_csv(campaign / "evaluation_cells.csv", all_rows)
    _write_csv(campaign / "history.csv", all_rows)
    _write_csv(campaign / "resource_summary.csv", resource_rows)
    _write_csv(campaign / "failed_tasks.csv", [], fields=("shard_id", "error"))

    legacy_native = [row for row in completed_rows if "legacy10k_to_50k_native" in row["contracts"]]
    legacy_cross = [row for row in completed_rows if "legacy10k_to_50k_cross" in row["contracts"]]
    current = [row for row in completed_rows if row["source_group"] == "current40k" and int(row["evaluation_resolution"]) == 64]
    resolution = [row for row in completed_rows if "zero_shot_input_resolution_transfer" in row["contracts"]]
    legacy_native_summary = _summary(legacy_native, ("source_representation", "model", "training_resolution"))
    legacy_cross_summary = _summary(legacy_cross, ("source_representation", "target_representation", "model"))
    current_summary = _summary(current, ("source_representation", "target_representation", "model", "epoch_budget"))
    resolution_summary = _summary(
        resolution,
        ("source_group", "source_representation", "model", "epoch_budget", "evaluation_resolution"),
    )
    _write_csv(campaign / "legacy_native_50k_summary.csv", legacy_native_summary)
    _write_csv(campaign / "legacy_cross_evaluation_summary.csv", legacy_cross_summary)
    _write_csv(campaign / "current_40k_evaluation_summary.csv", current_summary)
    _write_csv(campaign / "resolution_transfer_summary.csv", resolution_summary)
    cross_cells = [row for row in completed_rows if "cross" in row["contracts"]]
    _write_csv(campaign / "cross_evaluation_cells.csv", cross_cells)
    seed_summary: list[dict[str, Any]] = []
    for analysis, rows in (
        ("legacy_native_50k", legacy_native_summary),
        ("legacy_cross_50k", legacy_cross_summary),
        ("current_40k_native_and_cross", current_summary),
        ("zero_shot_resolution", resolution_summary),
    ):
        seed_summary.extend({"analysis": analysis, **row} for row in rows)
    _write_csv(campaign / "seed_summary.csv", seed_summary)

    lookup: dict[tuple[str, str, str, str, str, str], dict[str, str]] = {}
    for row in completed_rows:
        lookup[
            (
                row["source_group"],
                row["source_representation"],
                row["model"],
                row["seed"],
                row["epoch_budget"],
                f"{row['target_representation']}@{row['evaluation_resolution']}",
            )
        ] = row
    comparisons: list[dict[str, Any]] = []

    def compare(kind: str, left: Mapping[str, str], right: Mapping[str, str], label: str) -> None:
        seed = int(hashlib.sha256(label.encode("utf-8")).hexdigest()[:8], 16)
        comparisons.append(
            {
                "comparison_kind": kind,
                "comparison_id": label,
                "left_evaluation_id": left["evaluation_id"],
                "right_evaluation_id": right["evaluation_id"],
                "source_representation": right["source_representation"],
                "target_representation": right["target_representation"],
                "model": right["model"],
                "seed": right["seed"],
                **_bootstrap_pair(
                    sample_metrics[left["evaluation_id"]],
                    sample_metrics[right["evaluation_id"]],
                    replicates=int(resolved["bootstrap_replicates"]),
                    seed=seed,
                ),
            }
        )

    resolution_bundles: dict[tuple[str, str, str, str, str], dict[int, dict[str, str]]] = defaultdict(dict)
    for row in resolution:
        key = (row["source_group"], row["source_representation"], row["model"], row["seed"], row["epoch_budget"])
        resolution_bundles[key][int(row["evaluation_resolution"])] = row
    for key, values in sorted(resolution_bundles.items()):
        if set(values) != {32, 64, 128}:
            raise RuntimeError(f"resolution bundle is incomplete: {key}")
        for target_resolution in (32, 128):
            compare("zero_shot_resolution", values[64], values[target_resolution], f"resolution|{key}|64->{target_resolution}")

    for representation in ("binary", "continuous"):
        for model in MODELS:
            for seed_value in SEEDS:
                current_native = {
                    epoch: lookup[("current40k", representation, model, str(seed_value), str(epoch), f"{representation}@64")]
                    for epoch in (20, 100, 200)
                }
                for left_epoch, right_epoch in ((20, 100), (20, 200), (100, 200)):
                    compare(
                        "epoch_budget",
                        current_native[left_epoch],
                        current_native[right_epoch],
                        f"epoch|{representation}|{model}|seed{seed_value}|{left_epoch}->{right_epoch}",
                    )
                legacy = lookup[("legacy10k_main", representation, model, str(seed_value), "100", f"{representation}@64")]
                for epoch in (20, 100, 200):
                    compare(
                        "legacy10k_vs_current40k",
                        legacy,
                        current_native[epoch],
                        f"scale|{representation}|{model}|seed{seed_value}|10k100->40k{epoch}",
                    )
    _write_csv(campaign / "paired_comparisons.csv", comparisons)
    _plot_evaluation_summary(campaign, current_summary, resolution_summary)

    total_wall = sum(float(row["wall_time_total_s"]) for row in resource_rows)
    _write_json(
        campaign / "metrics.json",
        {
            "planned_executable_cells": EXPECTED_EXECUTABLE_CELLS,
            "completed_cells": len(completed_rows),
            "not_applicable_cells": EXPECTED_NOT_APPLICABLE_CELLS,
            "failed_cells": 0,
            "legacy_checkpoint_count": EXPECTED_LEGACY_MAIN + EXPECTED_LEGACY_ABLATION,
            "current_40k_checkpoint_count": EXPECTED_CURRENT_40K,
            "paired_comparison_count": len(comparisons),
            "bootstrap_replicates": int(resolved["bootstrap_replicates"]),
            "sum_shard_wall_time_s": total_wall,
            "inference_time_total_s": sum(float(row["inference_time_s"]) for row in completed_rows),
        },
    )
    _write_json(
        campaign / "results.json",
        {
            "status": "formal_50k_forward_evaluation_success",
            "completed_cells": len(completed_rows),
            "failed_cells": 0,
            "not_applicable_cells": EXPECTED_NOT_APPLICABLE_CELLS,
            "selection_influence": False,
            "source_normalization_reused": True,
            "current_50k_final_fit_test_executed": False,
            "current_50k_final_fit_boundary": "excluded_no_unbiased_external_test",
            "resolution_claim": "zero_shot_input_resolution_transfer_only",
            "next_gate": "result_report_and_documentation_audit",
        },
    )
    _write_json(
        campaign / "run.meta.json",
        {
            "script": "python -m phc2d.forward.full_cell_50k_evaluation finalize",
            "deployed_git_commit": os.environ.get("PHC2D_DEPLOYED_GIT_COMMIT"),
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
            "plan_hash": resolved["plan_hash"],
            "shard_count": int(resolved["shard_count"]),
        },
    )
    _write_json(
        campaign / "campaign_status.json",
        {
            "status": "evaluation_complete_pending_report",
            "plan_hash": resolved["plan_hash"],
            "shard_count": int(resolved["shard_count"]),
            "planned_cells": EXPECTED_EXECUTABLE_CELLS,
            "completed_cells": len(completed_rows),
            "not_applicable_cells": EXPECTED_NOT_APPLICABLE_CELLS,
            "failed_cells": 0,
            "next_gate": "result_report_and_documentation_audit",
        },
    )
    (campaign / "run.log").write_text(
        "\n".join(
            [
                "status=formal_50k_forward_evaluation_success",
                f"plan_hash={resolved['plan_hash']}",
                f"completed_cells={len(completed_rows)}",
                f"not_applicable_cells={EXPECTED_NOT_APPLICABLE_CELLS}",
                "failed_cells=0",
                f"paired_comparisons={len(comparisons)}",
                "next_gate=result_report_and_documentation_audit",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (campaign / "campaign_manifest.yaml").write_text(
        yaml.safe_dump(
            {
                "schema_version": resolved["schema_version"],
                "status": "evaluation_complete_pending_report",
                "plan_hash": resolved["plan_hash"],
                "training_campaign_status": resolved["paths"]["training_campaign_status"],
                "checkpoint_inventory": "checkpoint_inventory.csv",
                "legacy_checkpoint_manifest": "legacy_checkpoint_manifest.csv",
                "training_wave_manifest": "training_wave_manifest.csv",
                "evaluation_plan": "evaluation_plan.csv",
                "cross_evaluation_manifest": "cross_evaluation_manifest.csv",
                "evaluation_cells": "evaluation_cells.csv",
                "cross_evaluation_cells": "cross_evaluation_cells.csv",
                "seed_summary": "seed_summary.csv",
                "paired_comparisons": "paired_comparisons.csv",
                "resource_summary": "resource_summary.csv",
                "failed_tasks": "failed_tasks.csv",
                "scientific_boundary": resolved["scientific_boundary"],
                "next_gate": "result_report_and_documentation_audit",
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    return campaign


def collect_shard_evidence(
    campaign: Path,
    resolved: Mapping[str, Any],
    executable_plan: Mapping[str, Any],
) -> tuple[list[dict[str, str]], dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]], list[dict[str, Any]]]:
    """Load each compressed array once and check exact coverage of the frozen plan."""
    completed_rows: list[dict[str, str]] = []
    sample_metrics: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    resource_rows: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    for shard_id in range(int(resolved["shard_count"])):
        shard = campaign / "shards" / f"shard_{shard_id:02d}"
        status_path = shard / "shard_status.json"
        if not status_path.is_file():
            failures.append({"shard_id": shard_id, "error": "missing shard status"})
            continue
        status = _read_json(status_path)
        if status.get("status") != "complete":
            failures.append({"shard_id": shard_id, "error": status.get("error", status.get("status"))})
            continue
        rows = _read_csv(shard / "evaluation_cells.csv")
        completed_rows.extend(rows)
        with np.load(shard / "sample_metrics.npz", allow_pickle=False) as archive:
            ids = [str(value) for value in archive["evaluation_ids"]]
            shard_mre = np.asarray(archive["sample_mre_pct"])
            shard_mae = np.asarray(archive["sample_mae"])
            shard_mse = np.asarray(archive["sample_mse"])
            for index, evaluation_id in enumerate(ids):
                sample_metrics[evaluation_id] = (
                    shard_mre[index].copy(),
                    shard_mae[index].copy(),
                    shard_mse[index].copy(),
                )
        metrics = _read_json(shard / "metrics.json")
        meta = _read_json(shard / "run.meta.json")
        resource_rows.append({"shard_id": shard_id, **metrics, "slurm_job_id": meta.get("slurm_job_id"), "node": meta.get("slurm_node")})
    if failures:
        _write_csv(campaign / "failed_tasks.csv", failures)
        _write_json(
            campaign / "campaign_status.json",
            {
                "status": "evaluation_failed",
                "failed_shards": len(failures),
                "failed_cells": sum(int(row.get("failed_cells", 1)) for row in failures),
                "next_gate": "manual_failure_audit_no_automatic_retry",
            },
        )
        raise RuntimeError(f"evaluation shards are incomplete: {failures}")
    actual_ids = [row["evaluation_id"] for row in completed_rows]
    if len(actual_ids) != len(set(actual_ids)) or set(actual_ids) != set(executable_plan):
        raise RuntimeError("completed evaluation IDs do not exactly match the frozen plan")
    if set(sample_metrics) != set(executable_plan):
        raise RuntimeError("sample metric IDs do not exactly match the frozen plan")
    return completed_rows, sample_metrics, resource_rows

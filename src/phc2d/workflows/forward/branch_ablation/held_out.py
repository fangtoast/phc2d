"""Validate and test frozen EXP-FWD-032 checkpoints on six target domains.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import statistics
from pathlib import Path

from phc2d.data.full_cell_mixed import file_sha256 as file_digest
from phc2d.workflows.forward.task_manifest import read_tasks
from phc2d.artifacts.forward_tables import write_json, write_table
from phc2d.workflows.forward.task_manifest import claim_task
from phc2d.forward.evaluation.held_out import evaluate, inspect_test_target, ready_checkpoint
from phc2d.forward.evaluation.held_out_audit import audit_cell
from phc2d.forward.evaluation.per_band import report_per_band_validation


def _suite_contract(suite: Path) -> tuple[int, int, str]:
    """Read explicit campaign sizes while preserving the EXP-FWD-032 contract."""
    path = suite / "suite.json"
    info = json.loads(path.read_text()) if path.exists() else {}
    experiment = info.get("experiment_id", "EXP-FWD-032")
    allowed = {"EXP-FWD-032": (36, 216), "EXP-FWD-033": (24, 144)}
    if experiment not in allowed:
        raise ValueError("unsupported branch test experiment")
    tasks, cells = allowed[experiment]
    if info.get("expected_tasks", tasks) != tasks or info.get("expected_test_cells", cells) != cells:
        raise ValueError("branch test matrix contract changed")
    return tasks, cells, experiment


def validation_worker(suite: Path) -> None:
    """Re-evaluate selected validation checkpoints with exclusive claims."""
    rows = read_tasks(suite)
    audit = json.loads((suite / "training_audit.json").read_text())
    task_count, _, experiment = _suite_contract(suite)
    if len(rows) != task_count or audit["task_count"] != task_count or any(not (suite / "train_claims" / (suite.name + "_" + row["case_id"]) / "completed.json").is_file() for row in rows):
        raise ValueError("all training must be complete before validation export")
    for row in rows:
        out = Path(row["run_dir"])
        marker = suite / "train_claims" / (suite.name + "_" + row["case_id"]) / "completed.json"
        claim = claim_task(suite / "validation_claims", row["case_id"], dict(job_id=os.environ.get("SLURM_JOB_ID")))
        if claim is None:
            continue
        try:
            if (out / "per_band_validation.json").exists():
                raise FileExistsError(out / "per_band_validation.json")
            result = report_per_band_validation(out, batch_size=16, device="cuda:0", expected_experiment=experiment)
            if result["checkpoint_sha256"] != json.loads(marker.read_text())["checkpoint_sha256"]:
                raise ValueError("training marker and validation checkpoint differ")
            write_json(claim / "completed.json", dict(status="completed", checkpoint_sha256=result["checkpoint_sha256"]))
        except Exception as exc:
            write_json(claim / "failure.json", dict(error=repr(exc), retry_authorized=False))
            raise


def freeze_test(suite: Path, authorization_id: str) -> None:
    """Bind completed checkpoints to verified target bytes and frozen test indices."""
    if not authorization_id:
        raise ValueError("explicit test authorization is required")
    task_count, cell_count, _ = _suite_contract(suite)
    audit = json.loads((suite / "training_audit.json").read_text())
    if audit["task_count"] != task_count or audit["status"] != "training_artifacts_complete_pending_independent_review":
        raise ValueError("all local training artifacts must be audited")
    tasks = {r["case_id"]: r for r in read_tasks(suite)}
    freeze = json.loads((suite / "freeze.json").read_text())
    target_path = suite / "test_target_manifest.csv"
    if file_digest(target_path) != freeze["test_target_manifest_sha256"]:
        raise ValueError("planned test target manifest changed")
    with target_path.open(newline="", encoding="utf-8") as stream:
        targets = list(csv.DictReader(stream))
    if len(tasks) != task_count or len(targets) != cell_count or len({(r["case_id"], r["target"]) for r in targets}) != cell_count:
        raise ValueError("test target identities incomplete")
    source_data = json.loads((suite / "datasets.json").read_text())
    verified_targets, rows = {}, []
    for entry in targets:
        row = tasks[entry["case_id"]]
        marker = suite / "train_claims" / (suite.name + "_" + row["case_id"]) / "completed.json"
        result = ready_checkpoint(Path(row["run_dir"]), marker)
        key = entry["target"]
        if key not in verified_targets:
            verified_targets[key] = inspect_test_target(Path(entry["dataset"]), dataset_sha256=entry["dataset_sha256"],
                                                        grid_field=entry["grid_field"], external=entry["external"] == "True")
        target = verified_targets[key]
        if (any(entry[k] != target[k] for k in ("dataset", "grid_field", "external", "dataset_sha256"))
                or target["target_shape"] != source_data[row["domain"]]["target_shape"]
                or target["grid_shape"] != source_data[row["domain"]]["grid_shape"]
                or target["k_points_hash"] != source_data[row["domain"]]["k_points_hash"]):
            raise ValueError("target shape, hash, or k-point identity changed")
        rows.append(dict(**{k: entry[k] for k in ("case_id", "target", "dataset", "dataset_sha256", "grid_field", "external")},
                         source_run=row["run_dir"], model=row["model"], seed=row["seed"], domain=row["domain"], variant=row["variant"],
                         checkpoint_sha256=result["checkpoint_sha256"], sample_count=target["sample_count"],
                         split_sha256=target["split_sha256"], result_dir=str(suite / "test" / row["case_id"] / key)))
    path = suite / "test_manifest.csv"
    if path.exists() or (suite / "test_freeze.json").exists():
        raise FileExistsError(path)
    write_table(path, rows)
    write_json(suite / "test_freeze.json", dict(status="test_config_ready", authorization_id=authorization_id,
               cell_count=len(rows), manifest_sha256=file_digest(path), target_plan_sha256=file_digest(target_path),
               targets=verified_targets, test_labels_loaded=False, training_config_unchanged=True))


def test_rows(suite: Path) -> list[dict]:
    freeze = json.loads((suite / "test_freeze.json").read_text())
    path = suite / "test_manifest.csv"
    if not freeze.get("authorization_id") or file_digest(path) != freeze["manifest_sha256"]:
        raise ValueError("test authorization or frozen manifest changed")
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    _, cell_count, _ = _suite_contract(suite)
    if len(rows) != cell_count or len({(r["case_id"], r["target"]) for r in rows}) != cell_count:
        raise ValueError("test matrix is incomplete")
    return rows


def test_worker(suite: Path) -> None:
    _, _, experiment = _suite_contract(suite)
    for row in test_rows(suite):
        claim = claim_task(suite / "test_claims", row["case_id"] + "_" + row["target"],
                           dict(job_id=os.environ.get("SLURM_JOB_ID")))
        if claim is None:
            continue
        try:
            run = Path(row["source_run"])
            if file_digest(run / "model.pt") != row["checkpoint_sha256"]:
                raise ValueError("frozen checkpoint changed")
            marker = suite / "train_claims" / (suite.name + "_" + row["case_id"]) / "completed.json"
            record = evaluate(run, marker, Path(row["dataset"]), row["dataset_sha256"], row["grid_field"],
                              Path(row["result_dir"]), external=row["external"] == "True", save_predictions=True,
                              expected_experiment=experiment)
            if record["target_split_sha256"] != row["split_sha256"] or record["sample_count"] != int(row["sample_count"]):
                raise ValueError("test output differs from frozen target split")
            write_json(claim / "completed.json", dict(status="completed", checkpoint_sha256=row["checkpoint_sha256"]))
        except Exception as exc:
            write_json(claim / "failure.json", dict(error=repr(exc), retry_authorized=False))
            raise


def audit_test(suite: Path) -> dict:
    groups, cells = {}, []
    for row in test_rows(suite):
        claim = suite / "test_claims" / (row["case_id"] + "_" + row["target"])
        marker = json.loads((claim / "completed.json").read_text())
        if (claim / "failure.json").exists() or marker["checkpoint_sha256"] != row["checkpoint_sha256"]:
            raise ValueError("test completion claim is invalid")
        label = {"exp_dat_007_12k": "dat007_12000", "exp_dat_008_24k": "dat008_24000"}.get(row["target"], row["target"])
        source = dict(run_dir=row["source_run"], model=row["model"], case_id=row["case_id"], seed=row["seed"])
        output = Path(row["result_dir"])
        cell = audit_cell(output, source, label, row["dataset_sha256"], int(row["sample_count"]))
        if cell["checkpoint_sha256"] != row["checkpoint_sha256"]:
            raise ValueError("test checkpoint differs from manifest")
        export = json.loads((output / "prediction_export.json").read_text())
        if (export["checkpoint_sha256"] != row["checkpoint_sha256"] or export["data_sha256"] != row["dataset_sha256"]
                or export["idx_hash"] != row["split_sha256"] or export["sample_count"] != int(row["sample_count"])
                or set(export["files_sha256"]) != {"predictions.npy", "targets.npy", "sample_indices.npy"}
                or any(file_digest(output / name) != sha for name, sha in export["files_sha256"].items())):
            raise ValueError("prediction export provenance differs from manifest")
        cells.append(cell)
        groups.setdefault((row["domain"], row["variant"], row["target"]), []).append(cell)
    summaries = []
    for (domain, variant, target), group in sorted(groups.items()):
        if len(group) != 3 or {c["seed"] for c in group} != {0, 1, 2}:
            raise ValueError("incomplete three-seed group")
        values = [c["bands_1_10_mre_pct"] for c in group]
        summaries.append(dict(domain=domain, variant=variant, target=target, mean=statistics.fmean(values),
                              sample_sd=statistics.stdev(values)))
    _, cell_count, _ = _suite_contract(suite)
    if len(summaries) != cell_count // 3:
        raise ValueError("unexpected three-seed group count")
    record = dict(status="complete_pending_independent_review", cell_count=len(cells),
                  three_seed_group_count=len(summaries), cells=cells, summaries=summaries,
                  surrogate_only=True, physical_validation=False)
    write_json(suite / "test_audit.json", record)
    return record


def main() -> None:
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("stage", choices=["validation", "freeze-test", "test", "audit-test"])
    parser.add_argument("--suite", required=True, type=Path)
    parser.add_argument("--authorization-id")
    args = parser.parse_args()
    if args.stage == "validation":
        validation_worker(args.suite)
    elif args.stage == "freeze-test":
        freeze_test(args.suite, args.authorization_id)
    elif args.stage == "test":
        test_worker(args.suite)
    else:
        print(json.dumps({k: v for k, v in audit_test(args.suite).items() if k not in {"cells", "summaries"}}))


if __name__ == "__main__":
    main()

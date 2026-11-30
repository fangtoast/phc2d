"""Identify eligible frozen upgrade and baseline checkpoints."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from phc2d.artifacts.evidence_paths import relative_evidence_path as _relative
from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.artifacts.forward_tables import read_csv_rows as _read_csv
from phc2d.data.full_cell_mixed import file_sha256 as _sha256
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.evidence import (
    _finite_json,
    _read_json,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.protocol import (
    EXPECTED_BASELINE_SOURCES,
    EXPECTED_UPGRADE_SOURCES,
    REPRESENTATION_TO_LANE,
)
from phc2d.workflows.forward.model_upgrades.held_out import DIRECT_BASELINES


def _checkpoint_hash(result: Mapping[str, Any], checkpoint: Path) -> str:
    expected = str(result.get("checkpoint_sha256", ""))
    if len(expected) != 64:
        raise RuntimeError(f"training result lacks checkpoint_sha256: {checkpoint.parent}")
    if _sha256(checkpoint) != expected:
        raise RuntimeError(f"checkpoint hash mismatch: {checkpoint}")
    return expected


def _training_runtime(result: Mapping[str, Any], metrics: Mapping[str, Any]) -> float:
    for payload in (metrics, result):
        for key in ("train_time_s", "wall_time_total_s", "wall_time_s"):
            if key in payload:
                return float(payload[key])
    return float("nan")


def _last_history_epoch(path: Path) -> int:
    rows = _read_csv(path)
    if not rows or "epoch" not in rows[-1]:
        raise RuntimeError(f"training history lacks an epoch column: {path}")
    epochs = [int(row["epoch"]) for row in rows]
    if epochs != list(range(1, epochs[-1] + 1)):
        raise RuntimeError(f"training history epochs are not contiguous: {path}")
    if not 100 <= epochs[-1] <= 200:
        raise RuntimeError(f"50k actual stop epoch must be in [100, 200], got {epochs[-1]}")
    return epochs[-1]


def _load_upgrade_sources(root: Path, campaign: Path) -> list[dict[str, Any]]:
    manifest = _read_csv(campaign / "task_manifest.csv")
    selected = [row for row in manifest if row["action"] == "RUN"]
    if len(selected) != EXPECTED_UPGRADE_SOURCES:
        raise RuntimeError(f"50k training campaign must contain 27 RUN rows, got {len(selected)}")
    sources: list[dict[str, Any]] = []
    for row in selected:
        run = _resolve(root, row["run_dir"])
        required = (
            "run.log",
            "run.meta.json",
            "config.resolved.yaml",
            "results.json",
            "metrics.json",
            "history.csv",
            "checkpoint.pt",
            "model_summary.json",
            "epoch100.pt",
            "n40_profile.json",
        )
        missing = [name for name in required if not (run / name).is_file() or not (run / name).stat().st_size]
        if missing:
            raise RuntimeError(f"incomplete 50k training task {row['task_id']}: {missing}")
        result = _read_json(run / "results.json")
        metrics = _read_json(run / "metrics.json")
        meta = _read_json(run / "run.meta.json")
        profile = _read_json(run / "n40_profile.json")
        expected_status = "dual_lane_training_success" if row["lane"] == "J" else "formal_training_success"
        if result.get("status") != expected_status or profile.get("status") != "profile_collected":
            raise RuntimeError(f"50k training task is not admissible: {row['task_id']}")
        if result.get("selection_split", "validation") != "validation" or bool(result.get("test_executed")):
            raise RuntimeError(f"50k checkpoint was not selected without test leakage: {row['task_id']}")
        if not _finite_json(result) or not _finite_json(metrics):
            raise RuntimeError(f"non-finite 50k training artifact: {row['task_id']}")
        gate = result.get("epoch_100_continue_gate")
        if not isinstance(gate, Mapping) or gate.get("decision") not in {"stop_at_100", "continue_to_max_200"}:
            raise RuntimeError(f"missing epoch-100 gate record: {row['task_id']}")
        checkpoint = run / "checkpoint.pt"
        digest = _checkpoint_hash(result, checkpoint)
        actual_stop_epoch = _last_history_epoch(run / "history.csv")
        if gate["decision"] == "stop_at_100" and actual_stop_epoch != 100:
            raise RuntimeError(f"epoch-100 stop decision/history mismatch: {row['task_id']}")
        source = {
            "source_id": f"upgrade_{row['task_id']}",
            "source_group": "upgrade50k",
            "model": row["model"],
            "head": row["head"],
            "source_lane": row["lane"],
            "seed": int(row["seed"]),
            "checkpoint_path": _relative(root, checkpoint),
            "checkpoint_sha256": digest,
            "source_run_dir": _relative(root, run),
            "actual_stop_epoch": actual_stop_epoch,
            "best_validation_epoch": int(result.get("best_epoch", result.get("best_validation_epoch", 0))),
            "train_time_s": _training_runtime(result, metrics),
            "training_peak_gpu_memory_mib": float(profile.get("memory_used_mib_max", float("nan"))),
            "checkpoint_bytes": checkpoint.stat().st_size,
            "git_commit": str(meta.get("git_commit", "")),
            "epoch_100_decision": str(gate["decision"]),
        }
        sources.append(source)
    identities = {(row["model"], row["source_lane"], row["seed"]) for row in sources}
    if len(identities) != EXPECTED_UPGRADE_SOURCES:
        raise RuntimeError("upgrade 50k source identities are incomplete or duplicated")
    commits = {str(row["git_commit"]) for row in sources}
    if len(commits) != 1 or "" in commits:
        raise RuntimeError(f"upgrade 50k source commits are not homogeneous: {sorted(commits)}")
    return sources


def _load_baseline_sources(root: Path, inventory: Path) -> list[dict[str, Any]]:
    expected = set(DIRECT_BASELINES.values())
    selected = [
        row
        for row in _read_csv(inventory)
        if row.get("source_group") == "current40k"
        and row.get("model") in expected
        and int(row.get("epoch_budget", 0)) == 200
        and int(row.get("training_resolution", 0)) == 64
    ]
    if len(selected) != EXPECTED_BASELINE_SOURCES:
        raise RuntimeError(f"baseline inventory must resolve 24 current40k/e200 sources, got {len(selected)}")
    sources: list[dict[str, Any]] = []
    for row in selected:
        lane = REPRESENTATION_TO_LANE.get(str(row["source_representation"]))
        if lane is None:
            raise ValueError(f"unsupported baseline representation: {row['source_representation']}")
        checkpoint = _resolve(root, row["checkpoint_path"])
        if not checkpoint.is_file() or _sha256(checkpoint) != row["checkpoint_sha256"]:
            raise RuntimeError(f"baseline checkpoint hash mismatch: {checkpoint}")
        sources.append(
            {
                "source_id": f"baseline_{row['model']}_{lane}_s{row['seed']}",
                "source_group": "baseline40k_e200",
                "model": row["model"],
                "head": "legacy",
                "source_lane": lane,
                "seed": int(row["seed"]),
                "checkpoint_path": _relative(root, checkpoint),
                "checkpoint_sha256": row["checkpoint_sha256"],
                "source_run_dir": row["run_dir"],
                "actual_stop_epoch": 200,
                "best_validation_epoch": "",
                "train_time_s": "",
                "training_peak_gpu_memory_mib": "",
                "checkpoint_bytes": checkpoint.stat().st_size,
                "git_commit": "historical_frozen_source",
                "epoch_100_decision": "historical_e200_budget",
            }
        )
    identities = {(row["model"], row["source_lane"], row["seed"]) for row in sources}
    if len(identities) != EXPECTED_BASELINE_SOURCES:
        raise RuntimeError("baseline source identities are incomplete or duplicated")
    return sources

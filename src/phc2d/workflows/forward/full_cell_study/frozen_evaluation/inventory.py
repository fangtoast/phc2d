"""Discover and admit legacy and current scale-study checkpoints."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Mapping

from phc2d.artifacts.evidence_paths import relative_evidence_path as _relative
from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.artifacts.forward_tables import read_csv_rows as _read_csv
from phc2d.workflows.forward.full_cell_study.cross_evaluation import WAVE_LABELS
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.evidence import _read_json
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.protocol import (
    EXPECTED_CURRENT_40K,
    EXPECTED_LEGACY_ABLATION,
    EXPECTED_LEGACY_MAIN,
)


def _representation_label(value: str) -> str:
    aliases = {"binary_native": "binary", "graded_continuous": "continuous"}
    label = aliases.get(str(value), str(value))
    if label not in WAVE_LABELS:
        raise ValueError(f"unsupported representation: {value}")
    return label


def _is_validation_checkpoint_result(results: Mapping[str, Any]) -> bool:
    """Accept pre-role-field runs only when the immutable split facts agree."""

    return (
        results.get("selection_split") == "validation"
        and not bool(results.get("test_executed"))
        and results.get("checkpoint_role", "best_validation") == "best_validation"
    )


def _checkpoint_record(root: Path, run_dir: Path) -> tuple[Path, str, dict[str, Any]]:
    results = _read_json(run_dir / "results.json")
    if results.get("status") != "formal_training_success":
        raise RuntimeError(f"checkpoint source is not a successful formal run: {run_dir}")
    checkpoint = _resolve(root, str(results.get("checkpoint_path") or run_dir / "model.pt"))
    if not checkpoint.is_file():
        checkpoint = run_dir / "model.pt"
    expected_hash = str(results.get("checkpoint_sha256", ""))
    if len(expected_hash) != 64:
        raise RuntimeError(f"checkpoint source lacks a frozen SHA-256: {run_dir}")
    # The plan consumes the hash already frozen by the successful training run.
    # Actual checkpoint bytes are re-hashed once, in parallel, by the shard that
    # owns the complete source bundle.
    return checkpoint, expected_hash, results


def _source_id(row: Mapping[str, Any]) -> str:
    parts = (
        row["source_group"],
        row["source_representation"],
        row["model"],
        row["seed"],
        row["epoch_budget"],
        row["training_resolution"],
        row["checkpoint_sha256"],
    )
    return "src_" + hashlib.sha256("|".join(str(value) for value in parts).encode("utf-8")).hexdigest()[:20]


def _load_sources(
    *,
    root: Path,
    legacy_main_manifest: Path,
    legacy_ablation_manifest: Path,
    training_campaign_status: Path,
) -> list[dict[str, Any]]:
    sources: list[dict[str, Any]] = []
    for row in _read_csv(legacy_main_manifest):
        run_dir = _resolve(root, row["run_dir"])
        checkpoint, checkpoint_hash, results = _checkpoint_record(root, run_dir)
        source = {
            "source_group": "legacy10k_main",
            "source_dataset_size": 10000,
            "source_representation": _representation_label(row["wave"]),
            "model": row["model"],
            "seed": int(row["seed"]),
            "epoch_budget": 100,
            "training_resolution": 64,
            "checkpoint_role": "best_validation",
            "checkpoint_path": _relative(root, checkpoint),
            "checkpoint_sha256": checkpoint_hash,
            "run_dir": _relative(root, run_dir),
            "selection_split": results.get("selection_split", "validation"),
        }
        source["source_id"] = _source_id(source)
        sources.append(source)
    if len(sources) != EXPECTED_LEGACY_MAIN:
        raise RuntimeError(f"legacy main inventory must contain {EXPECTED_LEGACY_MAIN} sources")

    ablation_sources: list[dict[str, Any]] = []
    for row in _read_csv(legacy_ablation_manifest):
        run_dir = _resolve(root, row["run_dir"])
        checkpoint, checkpoint_hash, results = _checkpoint_record(root, run_dir)
        source = {
            "source_group": "legacy10k_ablation",
            "source_dataset_size": 10000,
            "source_representation": _representation_label(row["representation"]),
            "model": row["model"],
            "seed": int(row["seed"]),
            "epoch_budget": 100,
            "training_resolution": int(row["resolution"]),
            "checkpoint_role": "best_validation_native_resolution",
            "checkpoint_path": _relative(root, checkpoint),
            "checkpoint_sha256": checkpoint_hash,
            "run_dir": _relative(root, run_dir),
            "selection_split": results.get("selection_split", "validation"),
        }
        source["source_id"] = _source_id(source)
        ablation_sources.append(source)
    if len(ablation_sources) != EXPECTED_LEGACY_ABLATION:
        raise RuntimeError(f"legacy ablation inventory must contain {EXPECTED_LEGACY_ABLATION} sources")
    sources.extend(ablation_sources)

    campaign = _read_json(training_campaign_status)
    current_sources: list[dict[str, Any]] = []
    for wave in campaign.get("waves", []):
        if int(wave.get("train_size", 0)) != 40000:
            continue
        representation = _representation_label(str(wave["representation"]))
        if representation not in {"binary", "continuous"}:
            continue
        manifest = _resolve(root, wave["manifest"])
        for row in _read_csv(manifest):
            run_dir = _resolve(root, row["run_dir"])
            checkpoint, checkpoint_hash, results = _checkpoint_record(root, run_dir)
            if not _is_validation_checkpoint_result(results):
                raise RuntimeError(f"40k evaluation source is not validation-selected: {run_dir}")
            source = {
                "source_group": "current40k",
                "source_dataset_size": 40000,
                "source_representation": representation,
                "model": row["model"],
                "seed": int(row["seed"]),
                "epoch_budget": int(wave["max_epochs"]),
                "training_resolution": int(wave["resolution"]),
                "checkpoint_role": "best_validation",
                "checkpoint_path": _relative(root, checkpoint),
                "checkpoint_sha256": checkpoint_hash,
                "run_dir": _relative(root, run_dir),
                "selection_split": results.get("selection_split", "validation"),
            }
            source["source_id"] = _source_id(source)
            current_sources.append(source)
    if len(current_sources) != EXPECTED_CURRENT_40K:
        raise RuntimeError(f"40k inventory must contain {EXPECTED_CURRENT_40K} sources")
    sources.extend(current_sources)
    ids = [str(row["source_id"]) for row in sources]
    if len(ids) != len(set(ids)):
        raise RuntimeError("source inventory contains duplicate identities")
    return sources

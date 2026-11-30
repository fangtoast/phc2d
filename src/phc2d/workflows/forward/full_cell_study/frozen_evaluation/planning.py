"""Plan frozen 50k scale evaluations and record source manifests."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

from phc2d.artifacts.evidence_paths import relative_evidence_path as _relative
from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.data.full_cell_mixed import file_sha256 as _sha256_file
from phc2d.workflows.forward.full_cell_study.cross_evaluation import WAVE_LABELS
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.evidence import (
    _read_json,
    _sha256_values,
    _write_csv,
    _write_json,
)
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.inventory import (
    _load_sources,
    _representation_label,
)
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.protocol import (
    COMPATIBLE_RESOLUTION_MODELS,
    EXPECTED_CURRENT_40K,
    EXPECTED_EXECUTABLE_CELLS,
    EXPECTED_LEGACY_ABLATION,
    EXPECTED_LEGACY_MAIN,
    EXPECTED_NOT_APPLICABLE_CELLS,
    EXPECTED_TOTAL_CELLS,
)


def build_evaluation_cells(sources: Sequence[Mapping[str, Any]], *, shard_count: int) -> list[dict[str, Any]]:
    """Build the frozen, de-duplicated 50k evaluation matrix."""

    if int(shard_count) < 1:
        raise ValueError("shard_count must be positive")
    by_key: dict[tuple[str, str, int, str], dict[str, Any]] = {}

    def add(source: Mapping[str, Any], target: str, resolution: int, contract: str, *, status: str = "planned") -> None:
        target = _representation_label(target)
        key = (str(source["source_id"]), target, int(resolution), status)
        if key not in by_key:
            base = dict(source)
            base.update(
                {
                    "target_representation": target,
                    "target_lane": "binary" if target == "binary" else "graded",
                    "evaluation_resolution": int(resolution),
                    "planned_status": status,
                    "contracts": set(),
                }
            )
            by_key[key] = base
        by_key[key]["contracts"].add(contract)

    for source in sources:
        group = str(source["source_group"])
        source_representation = str(source["source_representation"])
        training_resolution = int(source["training_resolution"])
        if group == "legacy10k_main":
            for target in WAVE_LABELS:
                add(source, target, 64, "legacy10k_to_50k_native" if target == source_representation else "legacy10k_to_50k_cross")
        elif group == "legacy10k_ablation":
            add(source, source_representation, training_resolution, "legacy10k_to_50k_native")
        elif group == "current40k":
            for target in ("binary", "continuous"):
                add(source, target, 64, "current40k_native" if target == source_representation else "current40k_cross")

        if group in {"legacy10k_main", "current40k"}:
            if str(source["model"]) in COMPATIBLE_RESOLUTION_MODELS:
                for resolution in (32, 64, 128):
                    add(source, source_representation, resolution, "zero_shot_input_resolution_transfer")
            else:
                for resolution in (32, 128):
                    add(
                        source,
                        source_representation,
                        resolution,
                        "zero_shot_input_resolution_transfer",
                        status="not_applicable_architecture_shape_mismatch",
                    )

    executable_load: dict[str, int] = defaultdict(int)
    for row in by_key.values():
        if row["planned_status"] == "planned":
            executable_load[str(row["source_id"])] += 1
    shard_loads = [0] * int(shard_count)
    shard_for_source: dict[str, int] = {}
    for source_id, weight in sorted(executable_load.items(), key=lambda item: (-item[1], item[0])):
        shard = min(range(int(shard_count)), key=lambda index: (shard_loads[index], index))
        shard_for_source[source_id] = shard
        shard_loads[shard] += weight

    rows: list[dict[str, Any]] = []
    ordered = sorted(
        by_key.values(),
        key=lambda row: (
            str(row["source_group"]),
            str(row["source_representation"]),
            int(row["epoch_budget"]),
            str(row["model"]),
            int(row["seed"]),
            str(row["target_representation"]),
            int(row["evaluation_resolution"]),
            str(row["planned_status"]),
        ),
    )
    for plan_index, row in enumerate(ordered):
        contracts = "|".join(sorted(row.pop("contracts")))
        evaluation_id = "eval_" + hashlib.sha256(
            f"{row['source_id']}|{row['target_representation']}|{row['evaluation_resolution']}|{row['planned_status']}".encode("utf-8")
        ).hexdigest()[:20]
        row.update(
            {
                "plan_index": plan_index,
                "evaluation_id": evaluation_id,
                "contracts": contracts,
                "shard_id": shard_for_source.get(str(row["source_id"]), ""),
            }
        )
        rows.append(row)
    executable = sum(row["planned_status"] == "planned" for row in rows)
    not_applicable = sum(row["planned_status"] != "planned" for row in rows)
    if executable != EXPECTED_EXECUTABLE_CELLS or not_applicable != EXPECTED_NOT_APPLICABLE_CELLS:
        raise RuntimeError(
            f"evaluation matrix mismatch: executable={executable}, not_applicable={not_applicable}"
        )
    return rows


def plan_evaluation_campaign(
    *,
    campaign_dir: str | Path,
    legacy_main_manifest: str | Path,
    legacy_ablation_manifest: str | Path,
    training_campaign_status: str | Path,
    binary_dataset: str | Path,
    graded_dataset: str | Path,
    repository_root: str | Path = ".",
    shard_count: int = 8,
    bootstrap_replicates: int = 500,
) -> Path:
    root = Path(repository_root).resolve()
    campaign = _resolve(root, campaign_dir)
    if campaign.exists() and any(campaign.iterdir()):
        raise FileExistsError(f"campaign directory is not empty: {campaign}")
    campaign.mkdir(parents=True, exist_ok=True)
    paths = {
        "legacy_main_manifest": _resolve(root, legacy_main_manifest),
        "legacy_ablation_manifest": _resolve(root, legacy_ablation_manifest),
        "training_campaign_status": _resolve(root, training_campaign_status),
        "binary_dataset": _resolve(root, binary_dataset),
        "graded_dataset": _resolve(root, graded_dataset),
    }
    for label, path in paths.items():
        if not path.is_file():
            raise FileNotFoundError(f"missing {label}: {path}")
    sources = _load_sources(
        root=root,
        legacy_main_manifest=paths["legacy_main_manifest"],
        legacy_ablation_manifest=paths["legacy_ablation_manifest"],
        training_campaign_status=paths["training_campaign_status"],
    )
    rows = build_evaluation_cells(sources, shard_count=int(shard_count))
    _write_csv(campaign / "checkpoint_inventory.csv", sources)
    _write_csv(
        campaign / "legacy_checkpoint_manifest.csv",
        [row for row in sources if str(row["source_group"]).startswith("legacy10k")],
    )
    training_campaign = _read_json(paths["training_campaign_status"])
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
    _write_csv(campaign / "evaluation_plan.csv", rows)
    _write_csv(
        campaign / "cross_evaluation_manifest.csv",
        [row for row in rows if "cross" in str(row["contracts"])],
    )
    dataset_hashes = {
        "binary": _sha256_file(paths["binary_dataset"]),
        "graded": _sha256_file(paths["graded_dataset"]),
    }
    dataset_sizes = {
        "binary": paths["binary_dataset"].stat().st_size,
        "graded": paths["graded_dataset"].stat().st_size,
    }
    plan_hash = _sha256_values(
        [
            {
                key: row[key]
                for key in (
                    "evaluation_id",
                    "source_id",
                    "target_representation",
                    "evaluation_resolution",
                    "planned_status",
                    "contracts",
                    "shard_id",
                )
            }
            for row in rows
        ]
    )
    resolved = {
        "schema_version": "phc2d.full_cell_50k_evaluation.v1",
        "paths": {key: _relative(root, value) for key, value in paths.items()},
        "dataset_sha256": dataset_hashes,
        "dataset_size_bytes": dataset_sizes,
        "shard_count": int(shard_count),
        "bootstrap_replicates": int(bootstrap_replicates),
        "plan_hash": plan_hash,
        "expected": {
            "checkpoint_sources": len(sources),
            "legacy_checkpoint_sources": EXPECTED_LEGACY_MAIN + EXPECTED_LEGACY_ABLATION,
            "current_40k_sources": EXPECTED_CURRENT_40K,
            "executable_cells": EXPECTED_EXECUTABLE_CELLS,
            "not_applicable_cells": EXPECTED_NOT_APPLICABLE_CELLS,
            "total_cells": EXPECTED_TOTAL_CELLS,
        },
        "scientific_boundary": {
            "legacy_10k_checkpoints": "frozen_no_finetune_source_normalization",
            "current_40k_checkpoints": "best_validation_disjoint_50k_test",
            "current_50k_final_fit": "excluded_no_unbiased_test_available",
            "resolution_transfer": "zero_shot_input_resolution_not_retraining_or_physical_convergence",
        },
    }
    (campaign / "config.resolved.yaml").write_text(
        yaml.safe_dump(resolved, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    _write_json(
        campaign / "campaign_status.json",
        {
            "status": "evaluation_plan_ready",
            "plan_hash": plan_hash,
            "shard_count": int(shard_count),
            "planned_cells": EXPECTED_EXECUTABLE_CELLS,
            "not_applicable_cells": EXPECTED_NOT_APPLICABLE_CELLS,
            "completed_cells": 0,
            "failed_cells": 0,
            "shard_job_id": None,
            "finalizer_job_id": None,
            "next_gate": "authorized_slurm_evaluation_submission",
        },
    )
    return campaign

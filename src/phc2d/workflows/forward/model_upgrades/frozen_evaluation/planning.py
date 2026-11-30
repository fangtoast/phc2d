"""Freeze the upgrade evaluation matrix, datasets and shard assignments."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import yaml

from phc2d.artifacts.evidence_paths import relative_evidence_path as _relative
from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.artifacts.forward_tables import read_csv_rows as _read_csv
from phc2d.data.full_cell_mixed import file_sha256 as _sha256
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.evidence import (
    _sha256_array,
    _write_csv,
    _write_json,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.inventory import (
    _load_baseline_sources,
    _load_upgrade_sources,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.protocol import (
    EXPECTED_EXECUTABLE_CELLS,
    EXPECTED_NOT_APPLICABLE_CELLS,
    RESOLUTION_MODELS,
)


def build_evaluation_cells(sources: Sequence[Mapping[str, Any]], *, shard_count: int = 8) -> list[dict[str, Any]]:
    """Build the preregistered native, cross-lane, and resolution matrix."""

    if int(shard_count) <= 0:
        raise ValueError("shard_count must be positive")
    cells: list[dict[str, Any]] = []

    def add(source: Mapping[str, Any], target_lane: str, resolution: int, contract: str, status: str = "planned") -> None:
        cells.append(
            {
                **dict(source),
                "target_lane": target_lane,
                "evaluation_resolution": int(resolution),
                "contract": contract,
                "planned_status": status,
            }
        )

    for source in sources:
        group = str(source["source_group"])
        source_lane = str(source["source_lane"])
        model = str(source["model"])
        if group == "baseline40k_e200":
            add(source, source_lane, 64, "native_baseline")
            continue
        if source_lane == "J":
            for lane in ("B", "G"):
                add(source, lane, 64, "native_joint")
                for resolution in (32, 128):
                    add(source, lane, resolution, "zero_shot_input_resolution")
            for direction in ("B_to_G", "G_to_B"):
                add(source, direction[-1], 64, f"cross_lane_{direction}", "not_applicable_joint_trained_both_lanes")
            continue
        add(source, source_lane, 64, "native_upgrade")
        opposite = "G" if source_lane == "B" else "B"
        add(source, opposite, 64, f"cross_lane_{source_lane}_to_{opposite}")
        if model in RESOLUTION_MODELS:
            for resolution in (32, 128):
                add(source, source_lane, resolution, "zero_shot_input_resolution")
        else:
            for resolution in (32, 128):
                add(source, source_lane, resolution, "zero_shot_input_resolution", "not_applicable_fixed_flatten_shape")

    executable = [row for row in cells if row["planned_status"] == "planned"]
    not_applicable = [row for row in cells if row["planned_status"] != "planned"]
    if len(executable) != EXPECTED_EXECUTABLE_CELLS or len(not_applicable) != EXPECTED_NOT_APPLICABLE_CELLS:
        raise RuntimeError(
            f"evaluation matrix mismatch: executable={len(executable)}, not_applicable={len(not_applicable)}"
        )
    weights: dict[str, int] = defaultdict(int)
    for row in executable:
        weights[str(row["source_id"])] += 1
    loads = [0] * int(shard_count)
    source_shards: dict[str, int] = {}
    for source_id, weight in sorted(weights.items(), key=lambda item: (-item[1], item[0])):
        shard = min(range(int(shard_count)), key=lambda index: (loads[index], index))
        source_shards[source_id] = shard
        loads[shard] += weight
    ordered = sorted(
        cells,
        key=lambda row: (
            row["source_group"],
            row["model"],
            row["source_lane"],
            int(row["seed"]),
            row["contract"],
            row["target_lane"],
            int(row["evaluation_resolution"]),
        ),
    )
    for index, row in enumerate(ordered):
        row["evaluation_index"] = index
        row["evaluation_id"] = "up50eval_" + hashlib.sha256(
            f"{row['source_id']}|{row['target_lane']}|{row['evaluation_resolution']}|{row['contract']}".encode()
        ).hexdigest()[:20]
        row["shard_id"] = source_shards.get(str(row["source_id"]), "")
    return ordered


def _dataset_contracts(root: Path, training: Path) -> dict[str, dict[str, Any]]:
    import h5py

    rows = _read_csv(training / "task_manifest.csv")
    contracts: dict[str, dict[str, Any]] = {}
    for lane, label in (("B", "binary"), ("G", "graded")):
        row = next(item for item in rows if item["action"] == "RUN" and item["lane"] == lane)
        resolved = yaml.safe_load(_resolve(root, row["run_dir"]).joinpath("config.resolved.yaml").read_text(encoding="utf-8"))
        dataset = dict(resolved["dataset"])
        path = _resolve(root, dataset["path"])
        with h5py.File(path, "r") as handle:
            idx_test = np.asarray(handle["idx_test"], dtype=np.int64)
            k_points = np.asarray(handle["k_points"], dtype=np.float32)
            fields = {int(value): f"material_weight_grid_{int(value)}" for value in (32, 64, 128)}
            missing = [field for field in fields.values() if field not in handle]
            if missing:
                raise KeyError(f"{label} dataset lacks zero-shot resolution fields: {missing}")
        expected_hash = str(dataset.get("expected_dataset_sha256", ""))
        actual_hash = _sha256(path)
        if expected_hash and actual_hash != expected_hash:
            raise RuntimeError(f"{label} dataset hash mismatch while freezing evaluation")
        contracts[lane] = {
            "label": label,
            "path": _relative(root, path),
            "sha256": actual_hash,
            "size_bytes": path.stat().st_size,
            "idx_test_sha256": _sha256_array(idx_test),
            "test_count": int(idx_test.size),
            "k_points_sha256": _sha256_array(k_points),
            "grid_fields": fields,
            "sampling": "deterministic_threshold" if lane == "B" else "continuous",
            "threshold": 0.5 if lane == "B" else None,
        }
    if contracts["B"]["k_points_sha256"] != contracts["G"]["k_points_sha256"]:
        raise RuntimeError("binary and graded 50k k-point hashes differ")
    return contracts


def plan_evaluation_campaign(
    training_campaign: str | Path,
    *,
    baseline_inventory: str | Path,
    output_dir: str | Path,
    repository_root: str | Path = ".",
    shard_count: int = 8,
    bootstrap_replicates: int = 10_000,
) -> Path:
    """Freeze the post-W4 evaluation matrix without reading held-out metrics."""

    root = Path(repository_root).resolve()
    training = _resolve(root, training_campaign)
    baseline = _resolve(root, baseline_inventory)
    out = _resolve(root, output_dir)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"evaluation campaign is not empty: {out}")
    out.mkdir(parents=True, exist_ok=True)
    sources = _load_upgrade_sources(root, training) + _load_baseline_sources(root, baseline)
    cells = build_evaluation_cells(sources, shard_count=int(shard_count))
    datasets = _dataset_contracts(root, training)
    _write_csv(out / "checkpoint_inventory.csv", sources)
    _write_csv(out / "evaluation_plan.csv", cells)
    plan_hash = hashlib.sha256((out / "evaluation_plan.csv").read_bytes()).hexdigest()
    config = {
        "schema_version": "phc2d.full_cell_upgrade_50k_evaluation.v1",
        "training_campaign": _relative(root, training),
        "training_manifest_sha256": _sha256(training / "task_manifest.csv"),
        "baseline_inventory": _relative(root, baseline),
        "baseline_inventory_sha256": _sha256(baseline),
        "plan_hash": plan_hash,
        "shard_count": int(shard_count),
        "bootstrap_replicates": int(bootstrap_replicates),
        "datasets": datasets,
        "expected_executable_cells": EXPECTED_EXECUTABLE_CELLS,
        "expected_not_applicable_cells": EXPECTED_NOT_APPLICABLE_CELLS,
        "selection_boundary": "all checkpoints and e200 baselines frozen before upgrade 50k test",
        "resolution_boundary": "zero_shot_input_resolution_only_not_physical_convergence",
        "cross_lane_boundary": "domain_shift_diagnostic_not_native_promotion_metric",
    }
    (out / "config.resolved.yaml").write_text(
        yaml.safe_dump(config, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    _write_json(
        out / "campaign_status.json",
        {
            "status": "evaluation_plan_ready",
            "plan_hash": plan_hash,
            "executable_cells": EXPECTED_EXECUTABLE_CELLS,
            "not_applicable_cells": EXPECTED_NOT_APPLICABLE_CELLS,
            "test_metrics_read": False,
            "next_gate": "authorized_n40_evaluation_submission",
        },
    )
    return out

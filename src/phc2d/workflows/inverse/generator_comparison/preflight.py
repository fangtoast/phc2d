"""Freeze the baseline configuration and target roster before comparison."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.data import load_forward_dataset, recover_k_path
from phc2d.inverse.config import config_mapping
from phc2d.runs import setup_logging
from phc2d.workflows.inverse.generator_comparison.admission import (
    ALLOWED_EVIDENCE_STATUSES,
    _git_revision,
    _resolve_run_dir,
    _solver_payload,
    _write_standard_scaffold,
)
from phc2d.workflows.inverse.generator_comparison.artifacts import sha256_json, write_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    METHODS,
    dataset_config,
    is_objective_bridge,
    is_objective_bridge_test625,
    is_postrepair_validation,
    is_surrogate_ablation,
    protocol_config,
    read_config,
    require_file_hash,
    selected_training_run,
    sha256_file,
    solver_config,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    evidence_status as _evidence_status,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_preflight import (
    run_a2_postrepair_preflight,
)
from phc2d.workflows.inverse.generator_comparison.surrogate_preflight import (
    run_a2_surrogate_preflight,
)


def run_a2_preflight(config_path: str | Path, *, run_dir: str | Path | None = None) -> Path:
    """Validate all frozen A2 inputs and write a reject-by-default lineage decision."""

    cfg = read_config(config_path)
    if is_postrepair_validation(cfg):
        return run_a2_postrepair_preflight(config_path, run_dir=run_dir)
    if is_surrogate_ablation(cfg):
        return run_a2_surrogate_preflight(config_path, run_dir=run_dir)
    protocol = protocol_config(cfg)
    evidence_status = _evidence_status(cfg)
    if evidence_status not in ALLOWED_EVIDENCE_STATUSES:
        raise ValueError(f"protocol.evidence_status must be one of {list(ALLOWED_EVIDENCE_STATUSES)!r}")
    if [int(item) for item in protocol.get("seeds", [])] != [0]:
        raise ValueError("A2 single-seed protocol requires exactly seeds: [0]")
    if tuple(protocol.get("methods", ())) != METHODS:
        raise ValueError(f"A2 methods must be exactly {list(METHODS)}")

    run = _resolve_run_dir(cfg, run_dir)
    _write_standard_scaffold(run, cfg, stage="preflight")
    logger = setup_logging(
        log_file=run / "run.log",
        run_meta={"script": "phc2d inverse benchmark", "stage": "preflight", "pid": os.getpid()},
    )
    dataset_cfg = dataset_config(cfg)
    dataset_path = Path(str(dataset_cfg["path"]))
    dataset_hash = require_file_hash(dataset_path, str(dataset_cfg["expected_sha256"]), label="dataset")
    bundle = load_forward_dataset(dataset_path)
    actual_splits = {
        "train": int(len(bundle.idx_train)),
        "val": int(len(bundle.idx_val)),
        "test": int(len(bundle.idx_test)),
    }
    expected_splits = {key: int(value) for key, value in config_mapping(dataset_cfg["expected_split_sizes"]).items()}
    if actual_splits != expected_splits:
        raise ValueError(f"dataset split mismatch: expected={expected_splits}, actual={actual_splits}")

    target_manifest_path = Path(str(dataset_cfg["target_manifest_path"]))
    target_manifest_hash = require_file_hash(
        target_manifest_path,
        str(dataset_cfg["target_manifest_sha256"]),
        label="target manifest",
    )
    target_payload = json.loads(target_manifest_path.read_text(encoding="utf-8"))
    target_indices = _target_indices(cfg)
    if len(target_indices) != int(dataset_cfg["expected_target_count"]) or len(set(target_indices)) != len(target_indices):
        raise ValueError("target manifest count/uniqueness check failed")
    test_set = {int(item) for item in np.asarray(bundle.idx_test, dtype=np.int64)}
    if any(index not in test_set for index in target_indices):
        raise ValueError("target manifest contains an index outside the test split")
    if str(target_payload.get("dataset_sha256", "")).lower() != dataset_hash:
        raise ValueError("target manifest dataset_sha256 does not match the frozen dataset")

    checkpoints = config_mapping(cfg.get("checkpoints"), name="checkpoints")
    checkpoint_lineage: dict[str, Any] = {}
    for key in ("ranking_forward", "diagnostic_query"):
        entry = config_mapping(checkpoints.get(key), name=f"checkpoints.{key}")
        path = Path(str(entry["path"]))
        checkpoint_lineage[key] = {
            "path": str(path),
            "sha256": require_file_hash(path, str(entry["sha256"]), label=f"{key} checkpoint"),
            "model_name": str(entry["model_name"]),
            "seed": int(entry["seed"]),
            "role": str(entry["role"]),
        }
        if int(entry["seed"]) != 0:
            raise ValueError(f"{key} must use seed 0")
    training_cfg = config_mapping(cfg.get("training"), name="training")
    warm_start_lineage: dict[str, Any] = {}
    if is_objective_bridge(cfg):
        methods_to_train = tuple(str(item) for item in training_cfg.get("methods_to_train", ()))
        if methods_to_train != ("single_mode_generator", "mixture_generator"):
            raise ValueError(
                "objective bridge requires methods_to_train: [single_mode_generator, mixture_generator]"
            )
        warm_starts = config_mapping(training_cfg.get("warm_start"), name="training.warm_start")
        for method in (*methods_to_train, "direct_inverse"):
            entry = config_mapping(warm_starts.get(method), name=f"training.warm_start.{method}")
            path = Path(str(entry["path"]))
            warm_start_lineage[method] = {
                "path": str(path),
                "sha256": require_file_hash(path, str(entry["sha256"]), label=f"{method} warm-start checkpoint"),
            }

    baseline = config_mapping(cfg.get("baseline_protocol"), name="baseline_protocol")
    baseline_hash = require_file_hash(
        Path(str(baseline["path"])),
        str(baseline["sha256"]),
        label="baseline protocol",
    )
    parent_protocol_lineage: dict[str, Any] = {}
    parent_path_value = protocol.get("parent_protocol")
    parent_hash_value = protocol.get("parent_protocol_sha256")
    if parent_path_value and parent_hash_value:
        parent_path = Path(str(parent_path_value))
        parent_protocol_lineage = {
            "path": str(parent_path),
            "sha256": require_file_hash(
                parent_path,
                str(parent_hash_value),
                label="parent A2 protocol",
            ),
        }
    if is_objective_bridge(cfg) and not is_objective_bridge_test625(cfg):
        pilot_cfg = config_mapping(cfg.get("pilot"), name="pilot")
        for key in ("baseline_per_target_metrics_path", "baseline_main_table_path"):
            baseline_artifact = Path(str(pilot_cfg[key]))
            if not baseline_artifact.is_file():
                raise FileNotFoundError(f"missing frozen A2 baseline artifact: {baseline_artifact}")
    evaluation_lineage: dict[str, Any] = {}
    if is_objective_bridge_test625(cfg):
        if int(dataset_cfg["expected_target_count"]) != int(actual_splits["test"]):
            raise ValueError("test625 extension must cover the complete frozen test split")
        evaluation_cfg = config_mapping(cfg.get("evaluation"), name="evaluation")
        selected_run = selected_training_run(cfg, run=run)
        if not selected_run.is_dir():
            raise FileNotFoundError(f"selected bridge training run not found: {selected_run}")
        parent_results = Path(str(evaluation_cfg["parent_aggregate_results_path"]))
        parent_results_hash = require_file_hash(
            parent_results,
            str(evaluation_cfg["parent_aggregate_results_sha256"]),
            label="parent bridge aggregate results",
        )
        parent_payload = json.loads(parent_results.read_text(encoding="utf-8"))
        if str(parent_payload.get("status")) != "adjustment_pilot_full_100_completed":
            raise ValueError("test625 extension requires a completed 100-target bridge parent")
        parent_replay_metrics = Path(str(evaluation_cfg["parent_replay_metrics_path"]))
        parent_replay_metrics_hash = require_file_hash(
            parent_replay_metrics,
            str(evaluation_cfg["parent_replay_metrics_sha256"]),
            label="parent bridge replay metrics",
        )
        parent_replay_payload = json.loads(parent_replay_metrics.read_text(encoding="utf-8"))
        if int(parent_replay_payload.get("failed_count", -1)) != 0:
            raise ValueError("test625 cache seed requires a zero-failure parent replay")
        historical_path = Path(str(evaluation_cfg["historical_baseline_per_target_path"]))
        historical_hash = require_file_hash(
            historical_path,
            str(evaluation_cfg["historical_baseline_per_target_sha256"]),
            label="historical test625 baseline",
        )
        selected_checkpoints = config_mapping(
            evaluation_cfg.get("selected_checkpoints"),
            name="evaluation.selected_checkpoints",
        )
        selected_lineage: dict[str, Any] = {}
        for method in [str(item) for item in training_cfg["methods_to_train"]]:
            expected = config_mapping(
                selected_checkpoints.get(method),
                name=f"evaluation.selected_checkpoints.{method}",
            )
            selected_manifest = selected_run / "train" / method / "selected_checkpoint.json"
            if not selected_manifest.is_file():
                raise FileNotFoundError(
                    f"selected bridge checkpoint manifest not found for {method}: {selected_manifest}"
                )
            selected_payload = json.loads(selected_manifest.read_text(encoding="utf-8"))
            checkpoint = Path(str(selected_payload["checkpoint_path"]))
            checkpoint_hash = require_file_hash(
                checkpoint,
                str(expected["sha256"]),
                label=f"{method} selected bridge checkpoint",
            )
            if checkpoint != Path(str(expected["path"])):
                raise ValueError(
                    f"{method} selected checkpoint path mismatch: "
                    f"manifest={checkpoint}, config={expected['path']}"
                )
            selected_lineage[method] = {
                "path": str(checkpoint),
                "sha256": checkpoint_hash,
                "selected_manifest_path": str(selected_manifest),
                "selected_manifest_sha256": sha256_file(selected_manifest),
            }
        evaluation_lineage = {
            "scope": "full_test625_extension",
            "selected_training_run": str(selected_run),
            "selected_checkpoints": selected_lineage,
            "parent_aggregate_results_path": str(parent_results),
            "parent_aggregate_results_sha256": parent_results_hash,
            "parent_replay_metrics_path": str(parent_replay_metrics),
            "parent_replay_metrics_sha256": parent_replay_metrics_hash,
            "historical_baseline_per_target_path": str(historical_path),
            "historical_baseline_per_target_sha256": historical_hash,
        }
    k_path = recover_k_path(bundle)
    if not k_path.is_physical or not k_path.k_path_hash:
        raise ValueError("A2 requires a physically verified k-path with a stable hash")
    if str(dataset_cfg["k_path_sha256"]).lower() != str(k_path.k_path_hash).lower():
        raise ValueError(
            f"k-path hash mismatch: expected={dataset_cfg['k_path_sha256']}, actual={k_path.k_path_hash}"
        )

    solver = solver_config(cfg)
    solver_hash = sha256_json(_solver_payload(solver))
    expected_solver_hash = str(config_mapping(cfg.get("solver"), name="solver")["protocol_sha256"]).lower()
    if solver_hash != expected_solver_hash:
        raise ValueError(f"solver protocol hash mismatch: expected={expected_solver_hash}, actual={solver_hash}")

    lineage = {
        "protocol_config_path": str(config_path),
        "protocol_config_sha256": sha256_file(config_path),
        "baseline_protocol_path": str(baseline["path"]),
        "baseline_protocol_sha256": baseline_hash,
        "parent_protocol": parent_protocol_lineage,
        "dataset_path": str(dataset_path),
        "dataset_sha256": dataset_hash,
        "split_sizes": actual_splits,
        "target_manifest_path": str(target_manifest_path),
        "target_manifest_sha256": target_manifest_hash,
        "target_indices_sha256": sha256_json(target_indices),
        "target_count": len(target_indices),
        "checkpoints": checkpoint_lineage,
        "warm_start_checkpoints": warm_start_lineage,
        "evaluation": evaluation_lineage,
        "k_path_id": k_path.k_path_id,
        "k_path_sha256": k_path.k_path_hash,
        "k_path_source": k_path.source,
        "solver_protocol_sha256": solver_hash,
        "solver": _solver_payload(solver),
        "code_revision": _git_revision(),
        "seed": 0,
        "evidence_status": evidence_status,
        "pino_inverse_status": "blocked_not_in_a2",
    }
    shutil.copyfile(target_manifest_path, run / "target_manifest_copy.json")
    write_json(run / "lineage.json", lineage)
    decision = {
        "status": "pass",
        "next_status": "candidate_sampling"
        if is_objective_bridge_test625(cfg)
        else "a2_0_smoke_required",
        "evidence_status": evidence_status,
        "training_authorized": not is_objective_bridge_test625(cfg),
        "sampling_authorized": True,
        "real_mpb_smoke_authorized": True,
        "formal_replay_authorized_after_smoke": True,
        "cross_seed_claims_authorized": False,
        "pino_or_physics_rerank_authorized": False,
    }
    write_json(run / "preflight_decision.json", decision)
    write_json(run / "metrics.json", {"preflight_pass": True, "target_count": len(target_indices)})
    write_json(run / "results.json", {"status": "preflight_passed", "evidence_status": evidence_status})
    write_json(
        run / "run.meta.json",
        {
            "script": "phc2d inverse benchmark",
            "stage": "preflight",
            "status": "completed",
            "pid": os.getpid(),
            "end_timestamp": datetime.now().astimezone().isoformat(),
        },
    )
    logger.info("A2 preflight passed: %s", run)
    return run

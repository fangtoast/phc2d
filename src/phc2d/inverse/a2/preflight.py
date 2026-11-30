"""Admission checks for the baseline, surrogate ablation, and post-repair A2 protocols.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
import os
import shutil
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import yaml

from phc2d.data import load_forward_dataset, recover_k_path
from phc2d.inverse.a2.artifacts import sha256_json, to_jsonable, write_csv, write_json
from phc2d.inverse.a2.inputs import (
    EVIDENCE_STATUS,
    METHODS,
    SURROGATE_OBJECTIVE_EVIDENCE_STATUS,
    dataset_config,
    evidence_status as _evidence_status,
    is_objective_bridge,
    is_objective_bridge_test625,
    is_postrepair_validation,
    is_surrogate_ablation,
    postrepair_variants,
    protocol_config,
    read_config,
    require_checkpoint_allowed,
    require_file_hash,
    selected_training_run,
    sha256_file,
    solver_config,
    surrogate_variants,
    target_indices as _target_indices,
)
from phc2d.inverse.config import config_mapping
from phc2d.runs import ensure_figures_dir, make_run_dir, setup_logging
from phc2d.solvers.mpb import MpbBandSolverConfig


BRIDGE_EVIDENCE_STATUS = "single_seed_adjustment_pilot"
BRIDGE_TEST625_EVIDENCE_STATUS = "single_seed_adjustment_test625_replay"
SURROGATE_SCREEN_EVIDENCE_STATUS = "config_ready_surrogate_screen"
ALLOWED_EVIDENCE_STATUSES = (
    EVIDENCE_STATUS,
    BRIDGE_EVIDENCE_STATUS,
    BRIDGE_TEST625_EVIDENCE_STATUS,
)
SURROGATE_ABLATION_EVIDENCE_STATUSES = (
    SURROGATE_SCREEN_EVIDENCE_STATUS,
    SURROGATE_OBJECTIVE_EVIDENCE_STATUS,
)


def _output_cfg(cfg: Mapping[str, Any]) -> dict[str, Any]:
    return config_mapping(cfg.get("output"), name="output")


def _solver_payload(value: MpbBandSolverConfig) -> dict[str, Any]:
    payload = {key: item for key, item in asdict(value).items() if item is not None}
    if payload.get("grid_shape") is not None:
        payload["grid_shape"] = list(payload["grid_shape"])
    if payload.get("field_band_indices_one_based") is not None:
        payload["field_band_indices_one_based"] = list(payload["field_band_indices_one_based"])
    return payload


def _resolve_run_dir(cfg: Mapping[str, Any], run_dir: str | Path | None) -> Path:
    if run_dir is not None:
        target = Path(run_dir)
        target.mkdir(parents=True, exist_ok=True)
        return target
    output = _output_cfg(cfg)
    explicit = output.get("run_dir")
    if explicit:
        target = Path(str(explicit))
        target.mkdir(parents=True, exist_ok=True)
        return target
    return make_run_dir(
        str(protocol_config(cfg).get("id", "a2_inverse_single_seed_v1")),
        runs_dir=Path(str(output.get("runs_dir", "runs"))),
    )


def _write_standard_scaffold(run_dir: Path, cfg: Mapping[str, Any], *, stage: str) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    ensure_figures_dir(run_dir)
    (run_dir / "config.resolved.yaml").write_text(
        yaml.safe_dump(to_jsonable(cfg), sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    if not (run_dir / "history.csv").exists():
        write_csv(run_dir / "history.csv", [{"stage": stage, "status": "started"}])


def _git_revision() -> str:
    try:
        import subprocess

        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()
    except Exception:
        return "unknown"


def run_a2_surrogate_preflight(
    config_path: str | Path,
    *,
    run_dir: str | Path | None = None,
) -> Path:
    """Validate the seven-surrogate ablation lineage without training or replay."""

    cfg = read_config(config_path)
    protocol = protocol_config(cfg)
    evidence_status = _evidence_status(cfg)
    if evidence_status not in SURROGATE_ABLATION_EVIDENCE_STATUSES:
        raise ValueError(
            "surrogate ablation protocol.evidence_status must be one of "
            f"{list(SURROGATE_ABLATION_EVIDENCE_STATUSES)!r}"
        )
    if str(protocol.get("selection_split", "")).strip().lower() not in {"val", "validation"}:
        raise ValueError("surrogate ablation selection_split must be val")
    if str(protocol.get("final_evaluation_split", "")).strip().lower() != "test":
        raise ValueError("surrogate ablation final_evaluation_split must be test")
    if not bool(protocol.get("forbid_test_driven_selection", False)):
        raise ValueError("surrogate ablation must set forbid_test_driven_selection=true")

    run = _resolve_run_dir(cfg, run_dir)
    _write_standard_scaffold(run, cfg, stage="surrogate_preflight")
    logger = setup_logging(
        log_file=run / "run.log",
        run_meta={
            "script": "phc2d inverse benchmark",
            "stage": "surrogate_preflight",
            "pid": os.getpid(),
        },
    )

    dataset_cfg = dataset_config(cfg)
    dataset_path = Path(str(dataset_cfg["path"]))
    dataset_hash = require_file_hash(
        dataset_path,
        str(dataset_cfg["expected_sha256"]),
        label="dataset",
    )
    bundle = load_forward_dataset(dataset_path)
    actual_splits = {
        "train": int(len(bundle.idx_train)),
        "val": int(len(bundle.idx_val)),
        "test": int(len(bundle.idx_test)),
    }
    expected_splits = {
        key: int(value)
        for key, value in config_mapping(
            dataset_cfg["expected_split_sizes"],
            name="dataset.expected_split_sizes",
        ).items()
    }
    if actual_splits != expected_splits:
        raise ValueError(f"dataset split mismatch: expected={expected_splits}, actual={actual_splits}")

    target_manifest_path = Path(str(dataset_cfg["target_manifest_path"]))
    target_manifest_hash = require_file_hash(
        target_manifest_path,
        str(dataset_cfg["target_manifest_sha256"]),
        label="validation target manifest",
    )
    target_payload = json.loads(target_manifest_path.read_text(encoding="utf-8"))
    target_indices = _target_indices(cfg)
    expected_target_count = int(dataset_cfg["expected_target_count"])
    if len(target_indices) != expected_target_count or len(set(target_indices)) != len(target_indices):
        raise ValueError("validation target manifest count/uniqueness check failed")
    validation_set = {int(item) for item in np.asarray(bundle.idx_val, dtype=np.int64)}
    if any(int(item) not in validation_set for item in target_indices):
        raise ValueError("surrogate selection manifest contains an index outside the validation split")
    if str(target_payload.get("dataset_split", "")).strip().lower() not in {"val", "validation"}:
        raise ValueError("surrogate selection target manifest must declare dataset_split=val")
    if str(target_payload.get("dataset_sha256", "")).lower() != dataset_hash:
        raise ValueError("validation target manifest dataset_sha256 mismatch")

    pilot_cfg = config_mapping(cfg.get("pilot"), name="pilot")
    pilot_positions = [int(item) for item in pilot_cfg.get("target_positions", ())]
    if len(pilot_positions) != 20 or len(set(pilot_positions)) != len(pilot_positions):
        raise ValueError("pilot.target_positions must contain 20 unique positions")
    if any(item < 0 or item >= len(target_indices) for item in pilot_positions):
        raise ValueError("pilot.target_positions contains an out-of-range position")

    k_path = recover_k_path(bundle)
    expected_k_hash = str(dataset_cfg["k_path_sha256"]).lower()
    if not k_path.is_physical or str(k_path.k_path_hash).lower() != expected_k_hash:
        raise ValueError(
            f"physical k-path mismatch: expected={expected_k_hash}, actual={k_path.k_path_hash}"
        )
    if not k_path.has_segment_metadata:
        raise ValueError("surrogate ablation requires segment-aware physical k-path metadata")
    if not k_path.repeated_endpoint_indices:
        raise ValueError("surrogate ablation requires the preserved repeated endpoint Gamma")
    if int(k_path.repeated_endpoint_indices[-1]) != int(bundle.nk) - 1:
        raise ValueError("the repeated endpoint Gamma must remain the final physical k query")
    if not np.allclose(k_path.coordinates[0], k_path.coordinates[-1]):
        raise ValueError("the first and final physical k coordinates must preserve Gamma repetition")

    variants = surrogate_variants(cfg)
    variant_lineage: list[dict[str, Any]] = []
    for variant in variants:
        variant_id = str(variant["id"])
        checkpoint = Path(str(variant["checkpoint_path"]))
        checkpoint_hash = require_file_hash(
            checkpoint,
            str(variant["sha256"]),
            label=f"{variant_id} checkpoint",
        )
        if str(variant["kind"]) == "query":
            query_k_hash = str(variant.get("k_path_sha256", "")).lower()
            if query_k_hash != expected_k_hash:
                raise ValueError(
                    f"query surrogate {variant_id!r} k-path hash mismatch: "
                    f"expected={expected_k_hash}, actual={query_k_hash}"
                )
        variant_lineage.append(
            {
                "id": variant_id,
                "kind": str(variant["kind"]),
                "model_name": str(variant["model_name"]),
                "input_repr": str(variant["input_repr"]),
                "checkpoint_path": str(checkpoint),
                "checkpoint_sha256": checkpoint_hash,
                "seed": int(variant["seed"]),
                "protocol": variant.get("protocol"),
                "k_path_sha256": variant.get("k_path_sha256"),
                "role_group": str(variant.get("role_group", "")),
            }
        )

    candidate_generation = config_mapping(
        cfg.get("candidate_generation"),
        name="candidate_generation",
    )
    generator = config_mapping(
        candidate_generation.get("generator_checkpoint"),
        name="candidate_generation.generator_checkpoint",
    )
    generator_path = Path(str(generator["path"]))
    generator_hash = require_file_hash(
        generator_path,
        str(generator["sha256"]),
        label="reconstruction-trained mixture generator checkpoint",
    )
    if int(generator.get("seed", -1)) != 0:
        raise ValueError("surrogate screen generator checkpoint must use seed 0")
    if int(candidate_generation.get("n_candidates", 0)) != int(protocol.get("requested_k", 0)):
        raise ValueError("candidate_generation.n_candidates must equal protocol.requested_k")
    if str(candidate_generation.get("source_training_mode", "")).strip() != "reconstruction":
        raise ValueError(
            "candidate generation must use a reconstruction-trained checkpoint, not an objective-tuned one"
        )

    boundaries = config_mapping(cfg.get("boundaries"), name="boundaries")
    for key in ("pino_status", "field_inverse_status", "physics_aware_rerank_status"):
        if str(boundaries.get(key, "")).strip().lower() != "blocked":
            raise ValueError(f"boundaries.{key} must remain blocked")
    if bool(boundaries.get("b4_checkpoint_allowed", False)):
        raise ValueError("B4 field/PINO checkpoints are not allowed in the A2 surrogate ablation")

    solver = solver_config(cfg)
    solver_hash = sha256_json(_solver_payload(solver))
    expected_solver_hash = str(config_mapping(cfg.get("solver"), name="solver")["protocol_sha256"]).lower()
    if solver_hash != expected_solver_hash:
        raise ValueError(f"solver protocol hash mismatch: expected={expected_solver_hash}, actual={solver_hash}")

    surrogate_manifest = {
        "version": 1,
        "status": "frozen",
        "reference_id": "fno2d_band_v2",
        "variant_count": len(variant_lineage),
        "variants": variant_lineage,
        "field_models_excluded": ["unet_field_v2", "fno_field_v2", "adapted_pino"],
        "field_inverse_status": "blocked_not_in_a2_surrogate_matrix",
    }
    lineage = {
        "protocol_config_path": str(config_path),
        "protocol_config_sha256": sha256_file(config_path),
        "dataset_path": str(dataset_path),
        "dataset_sha256": dataset_hash,
        "split_sizes": actual_splits,
        "target_manifest_path": str(target_manifest_path),
        "target_manifest_sha256": target_manifest_hash,
        "target_indices_sha256": sha256_json(target_indices),
        "target_count": len(target_indices),
        "pilot_target_positions": pilot_positions,
        "generator_checkpoint_path": str(generator_path),
        "generator_checkpoint_sha256": generator_hash,
        "surrogate_manifest_sha256": sha256_json(surrogate_manifest),
        "k_path_id": k_path.k_path_id,
        "k_path_sha256": k_path.k_path_hash,
        "k_path_source": k_path.source,
        "k_query_mode": "physical_coordinates_only_no_index_fallback",
        "k_point_count": int(bundle.nk),
        "repeated_endpoint_indices": [int(item) for item in k_path.repeated_endpoint_indices],
        "solver_protocol_sha256": solver_hash,
        "code_revision": _git_revision(),
        "evidence_status": evidence_status,
    }
    shutil.copyfile(target_manifest_path, run / "target_manifest_copy.json")
    write_json(run / "surrogate_manifest.json", surrogate_manifest)
    write_json(run / "lineage.json", lineage)
    write_json(
        run / "preflight_decision.json",
        {
            "status": "pass",
            "next_status": "frozen_candidate_sampling",
            "evidence_status": evidence_status,
            "training_authorized": evidence_status == SURROGATE_OBJECTIVE_EVIDENCE_STATUS,
            "sampling_authorized": True,
            "surrogate_screen_authorized": True,
            "real_mpb_pilot_authorized_after_screen": True,
            "formal_replay_authorized": False,
            "test_split_access_authorized": False,
            "cross_seed_claims_authorized": False,
            "pino_or_physics_rerank_authorized": False,
        },
    )
    write_json(
        run / "metrics.json",
        {
            "preflight_pass": True,
            "target_count": len(target_indices),
            "pilot_target_count": len(pilot_positions),
            "surrogate_variant_count": len(variant_lineage),
        },
    )
    write_json(
        run / "results.json",
        {
            "status": "preflight_passed",
            "evidence_status": evidence_status,
            "validation_boundary": "config_and_lineage_only_no_training_no_mpb",
        },
    )
    write_json(
        run / "run.meta.json",
        {
            "script": "phc2d inverse benchmark",
            "stage": "surrogate_preflight",
            "status": "completed",
            "pid": os.getpid(),
            "end_timestamp": datetime.now().astimezone().isoformat(),
        },
    )
    logger.info("A2 surrogate-ablation preflight passed: %s", run)
    return run


def run_a2_postrepair_preflight(
    config_path: str | Path,
    *,
    run_dir: str | Path | None = None,
) -> Path:
    """Validate frozen post-repair checkpoints, rankers, targets, and physical k lineage."""

    cfg = read_config(config_path)
    if not is_postrepair_validation(cfg):
        raise ValueError("post-repair preflight requires protocol.lane=postrepair_validation")
    protocol = protocol_config(cfg)
    dataset_cfg = dataset_config(cfg)
    run = _resolve_run_dir(cfg, run_dir)
    _write_standard_scaffold(run, cfg, stage="postrepair_preflight")

    dataset_path = Path(str(dataset_cfg["path"]))
    dataset_hash = require_file_hash(
        dataset_path,
        str(dataset_cfg["expected_sha256"]),
        label="post-repair dataset",
    )
    bundle = load_forward_dataset(dataset_path)
    expected_splits = {
        key: int(value)
        for key, value in config_mapping(
            dataset_cfg["expected_split_sizes"],
            name="dataset.expected_split_sizes",
        ).items()
    }
    actual_splits = {
        "train": int(len(bundle.idx_train)),
        "val": int(len(bundle.idx_val)),
        "test": int(len(bundle.idx_test)),
    }
    if actual_splits != expected_splits:
        raise ValueError(f"dataset split mismatch: expected={expected_splits}, actual={actual_splits}")

    target_manifest_path = Path(str(dataset_cfg["target_manifest_path"]))
    target_manifest_hash = require_file_hash(
        target_manifest_path,
        str(dataset_cfg["target_manifest_sha256"]),
        label="post-repair validation target manifest",
    )
    target_payload = json.loads(target_manifest_path.read_text(encoding="utf-8"))
    target_indices = _target_indices(cfg)
    if len(target_indices) != int(dataset_cfg["expected_target_count"]):
        raise ValueError("post-repair target manifest count mismatch")
    if len(set(target_indices)) != len(target_indices):
        raise ValueError("post-repair target manifest contains duplicate target IDs")
    val_set = {int(item) for item in np.asarray(bundle.idx_val, dtype=np.int64)}
    if any(int(item) not in val_set for item in target_indices):
        raise ValueError("post-repair target manifest accesses a non-validation target")
    if str(target_payload.get("dataset_split", "")).strip().lower() not in {"val", "validation"}:
        raise ValueError("post-repair target manifest must declare dataset_split=val")
    if str(target_payload.get("dataset_sha256", "")).lower() != dataset_hash:
        raise ValueError("post-repair target manifest dataset SHA-256 mismatch")

    k_path = recover_k_path(bundle)
    expected_k_hash = str(dataset_cfg["k_path_sha256"]).lower()
    if not k_path.is_physical or str(k_path.k_path_hash).lower() != expected_k_hash:
        raise ValueError(
            f"physical k-path mismatch: expected={expected_k_hash}, actual={k_path.k_path_hash}"
        )
    if not k_path.has_segment_metadata:
        raise ValueError("post-repair query rankers require segment-aware physical k metadata")
    if tuple(k_path.repeated_endpoint_indices) != (int(bundle.nk) - 1,):
        raise ValueError("post-repair k path must preserve exactly the final repeated Gamma endpoint")
    if not np.allclose(k_path.coordinates[0], k_path.coordinates[-1]):
        raise ValueError("post-repair k path must preserve the first/final Gamma coordinates")
    if bool(dataset_cfg.get("allow_index_query_fallback", True)):
        raise ValueError("post-repair validation must explicitly prohibit index-query fallback")

    common = config_mapping(cfg.get("common_diagnostic_ranker"), name="common_diagnostic_ranker")
    common_hash = require_checkpoint_allowed(
        cfg,
        str(common["checkpoint_path"]),
        str(common["sha256"]),
        label="common FNO diagnostic ranker",
    )
    variants_manifest: list[dict[str, Any]] = []
    for variant in postrepair_variants(cfg):
        variant_id = str(variant["id"])
        training_path = Path(str(variant["training_config_path"]))
        training_hash = require_file_hash(
            training_path,
            str(variant["training_config_sha256"]),
            label=f"{variant_id} training config",
        )
        primary = config_mapping(variant["primary_ranker"], name=f"{variant_id}.primary_ranker")
        primary_hash = require_checkpoint_allowed(
            cfg,
            str(primary["checkpoint_path"]),
            str(primary["sha256"]),
            label=f"{variant_id} primary ranker",
        )
        if str(primary.get("kind")) == "query" and str(primary.get("k_path_sha256", "")).lower() != expected_k_hash:
            raise ValueError(f"query primary ranker {variant_id!r} k-path hash mismatch")
        checkpoint_rows: list[dict[str, Any]] = []
        for checkpoint in variant["generator_checkpoints"]:
            entry = config_mapping(checkpoint, name=f"{variant_id}.generator_checkpoint")
            checkpoint_hash = require_checkpoint_allowed(
                cfg,
                str(entry["path"]),
                str(entry["sha256"]),
                label=f"{variant_id} epoch-{int(entry['epoch'])} generator checkpoint",
            )
            checkpoint_rows.append(
                {
                    "epoch": int(entry["epoch"]),
                    "path": str(entry["path"]),
                    "sha256": checkpoint_hash,
                }
            )
        variants_manifest.append(
            {
                "id": variant_id,
                "role_group": str(variant["role_group"]),
                "source_lane": str(variant["source_lane"]),
                "training_config_path": str(training_path),
                "training_config_sha256": training_hash,
                "primary_ranker": {
                    **primary,
                    "sha256": primary_hash,
                },
                "generator_checkpoints": checkpoint_rows,
            }
        )

    manifest = {
        "version": 2,
        "status": "frozen",
        "protocol_id": str(protocol["id"]),
        "comparison_interpretation": "seven_inverse_recipes_not_pure_surrogate_architecture_ablation",
        "dataset_path": str(dataset_path),
        "dataset_sha256": dataset_hash,
        "target_manifest_path": str(target_manifest_path),
        "target_manifest_sha256": target_manifest_hash,
        "target_indices_sha256": sha256_json(target_indices),
        "target_count": len(target_indices),
        "latent_seed": int(config_mapping(cfg["candidate_protocol"], name="candidate_protocol")["latent_seed"]),
        "k_query_mode": "physical_coordinates_only_no_index_fallback",
        "k_path_sha256": expected_k_hash,
        "repeated_gamma_endpoint_indices": [int(item) for item in k_path.repeated_endpoint_indices],
        "common_diagnostic_ranker": {**common, "sha256": common_hash},
        "variants": variants_manifest,
        "withdrawn_checkpoint_denylist": cfg["withdrawn_checkpoint_denylist"],
        "test100_accessed": False,
        "test625_accessed": False,
        "field_pino_accessed": False,
    }
    shutil.copyfile(target_manifest_path, run / "target_manifest_copy.json")
    write_json(run / "postrepair_surrogate_manifest.json", manifest)
    decision = {
        "status": "pass",
        "next_status": "validation_checkpoint_selection",
        "selection_authorized": True,
        "real_mpb_smoke_authorized": False,
        "pilot_replay_authorized": False,
        "formal_or_multiseed_authorized": False,
        "evidence_status": "config_and_lineage_ready_no_candidate_sampling_no_mpb",
    }
    write_json(run / "preflight_decision.json", decision)
    write_json(run / "results.json", decision)
    write_json(
        run / "metrics.json",
        {
            "status": "ok",
            "variant_count": len(variants_manifest),
            "generator_checkpoint_count": sum(
                len(item["generator_checkpoints"]) for item in variants_manifest
            ),
            "target_count": len(target_indices),
            "physical_k_path_verified": True,
            "withdrawn_checkpoint_rejected_by_default": True,
        },
    )
    return run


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

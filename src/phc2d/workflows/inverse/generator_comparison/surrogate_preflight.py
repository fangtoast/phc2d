"""Freeze inputs for the surrogate ablation."""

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
    SURROGATE_ABLATION_EVIDENCE_STATUSES,
    _git_revision,
    _resolve_run_dir,
    _solver_payload,
    _write_standard_scaffold,
)
from phc2d.workflows.inverse.generator_comparison.artifacts import sha256_json, write_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    SURROGATE_OBJECTIVE_EVIDENCE_STATUS,
    dataset_config,
    protocol_config,
    read_config,
    require_file_hash,
    sha256_file,
    solver_config,
    surrogate_variants,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    evidence_status as _evidence_status,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)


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

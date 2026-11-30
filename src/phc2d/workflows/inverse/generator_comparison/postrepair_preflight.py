"""Freeze inputs for the post-repair validation."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.data import load_forward_dataset, recover_k_path
from phc2d.inverse.config import config_mapping
from phc2d.workflows.inverse.generator_comparison.admission import (
    _resolve_run_dir,
    _write_standard_scaffold,
)
from phc2d.workflows.inverse.generator_comparison.artifacts import sha256_json, write_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config,
    is_postrepair_validation,
    postrepair_variants,
    protocol_config,
    read_config,
    require_checkpoint_allowed,
    require_file_hash,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)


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

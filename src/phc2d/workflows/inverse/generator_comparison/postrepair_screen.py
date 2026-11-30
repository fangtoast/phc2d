"""Screen eligible post-repair checkpoints on the validation roster."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.solvers.mpb_parallel import hash_array
from phc2d.workflows.inverse.generator_comparison import stage_configs
from phc2d.workflows.inverse.generator_comparison.artifacts import (
    sha256_json as _sha256_json,
)
from phc2d.workflows.inverse.generator_comparison.artifacts import (
    write_csv as _write_csv,
)
from phc2d.workflows.inverse.generator_comparison.artifacts import (
    write_json as _atomic_json,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config as _dataset_cfg,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    postrepair_variants as _postrepair_variants,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    sha256_file as _sha256_file,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)


def _postrepair_selected_rows(run: Path) -> list[dict[str, Any]]:
    path = run / "validation_selected_checkpoints.json"
    if not path.is_file():
        raise FileNotFoundError("validation_selected_checkpoints.json is required")
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [
        dict(item)
        for item in payload.get("variants", ())
        if str(item.get("selection_status")) == "selected"
    ]


def run_a2_postrepair_screen(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Generate one selected candidate pool per healthy recipe and merge replay lineage."""

    from phc2d.inverse.generative.sampling import run_inverse_sample

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    selected_rows = _postrepair_selected_rows(run)
    if not selected_rows:
        _atomic_json(
            run / "candidate_pool_manifest.json",
            {
                "version": 2,
                "status": "blocked_candidate_health",
                "selected_variant_count": 0,
                "real_mpb_smoke_authorized": False,
            },
        )
        return run
    variants = {str(item["id"]): item for item in _postrepair_variants(cfg)}
    target_indices = _target_indices(cfg)
    arm_payloads: dict[str, dict[str, Any]] = {}
    arm_lineage: list[dict[str, Any]] = []
    for selected in selected_rows:
        variant_id = str(selected["variant_id"])
        variant = variants[variant_id]
        checkpoint = {
            "epoch": int(selected["epoch"]),
            "path": str(selected["selected_checkpoint_path"]),
            "sha256": str(selected["selected_checkpoint_sha256"]),
        }
        arm_dir = run / "candidate_pools" / variant_id
        sample_cfg = stage_configs.postrepair_checkpoint_eval_config(
            cfg,
            variant=variant,
            checkpoint=checkpoint,
            run_dir=arm_dir,
        )
        sample_cfg["experiment"]["stage"] = "postrepair_selected_candidate_sampling"
        sample_cfg["inverse"]["surrogate_top_m"] = int(_protocol(cfg)["replay_top_m"])
        sample_path = run / "candidate_pools" / f"{variant_id}.yaml"
        sample_path.parent.mkdir(parents=True, exist_ok=True)
        sample_path.write_text(
            yaml.safe_dump(sample_cfg, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        if not (arm_dir / "candidates.json").is_file():
            run_inverse_sample(sample_path)
        candidate_path = arm_dir / "candidates.json"
        payload = json.loads(candidate_path.read_text(encoding="utf-8"))
        actual_indices = [int(item["target_index"]) for item in payload.get("targets", ())]
        if actual_indices != target_indices:
            raise ValueError(f"{variant_id} candidate target IDs do not match the frozen manifest")
        arm_payloads[variant_id] = payload
        arm_lineage.append(
            {
                "variant_id": variant_id,
                "selected_epoch": int(selected["epoch"]),
                "generator_checkpoint_path": str(checkpoint["path"]),
                "generator_checkpoint_sha256": str(checkpoint["sha256"]),
                "candidates_path": str(candidate_path),
                "candidates_sha256": _sha256_file(candidate_path),
            }
        )

    merged_targets: list[dict[str, Any]] = []
    lineage_rows: list[dict[str, Any]] = []
    overlap_rows: list[dict[str, Any]] = []
    reference_id = str(_mapping(cfg["surrogate_matrix"], name="surrogate_matrix")["reference_id"])
    for position, target_index in enumerate(target_indices):
        union: list[list[float]] = []
        union_hash_to_index: dict[str, int] = {}
        rankings: dict[str, Any] = {}
        selected_hashes: dict[str, set[str]] = {}
        target_template: dict[str, Any] | None = None
        for selected in selected_rows:
            variant_id = str(selected["variant_id"])
            target = dict(arm_payloads[variant_id]["targets"][position])
            if int(target["target_index"]) != int(target_index):
                raise ValueError("candidate target order drifted across inverse recipes")
            target_template = target_template or target
            candidates = np.asarray(target.get("candidates", ()), dtype=np.float32)
            metadata = list(target.get("metadata", ()))
            if candidates.ndim != 2 or int(candidates.shape[0]) == 0:
                raise ValueError(f"{variant_id} target {target_index} has no valid candidates")
            if metadata and [int(item.get("candidate_index", -1)) for item in metadata] != sorted(
                int(item.get("candidate_index", -1)) for item in metadata
            ):
                raise ValueError(f"{variant_id} latent candidate IDs are not deterministic")
            local_to_union: dict[int, int] = {}
            for local_index, candidate in enumerate(candidates):
                structure_hash = hash_array(np.asarray(candidate, dtype=np.float32))
                union_index = union_hash_to_index.get(structure_hash)
                if union_index is None:
                    union_index = len(union)
                    union_hash_to_index[structure_hash] = union_index
                    union.append(np.asarray(candidate, dtype=np.float32).tolist())
                local_to_union[local_index] = union_index
            selected_local = [int(item) for item in target.get("selected_indices", ())]
            ranked_local = [int(item) for item in target.get("ranked_indices", ())]
            selected_union = [local_to_union[item] for item in selected_local]
            ranked_union = [local_to_union[item] for item in ranked_local]
            selected_hashes[variant_id] = {
                hash_array(np.asarray(candidates[item], dtype=np.float32)) for item in selected_local
            }
            rankings[variant_id] = {
                "strategy_id": variant_id,
                "strategy_kind": str(variants[variant_id]["primary_ranker"]["kind"]),
                "selected_indices": selected_union,
                "ranked_indices": ranked_union,
                "selected_surrogate_predictions": target.get("selected_surrogate_predictions", []),
                "best_surrogate_prediction": target.get("best_surrogate_prediction", []),
                "surrogate_metrics": target.get("surrogate_metrics", {}),
                "generator_checkpoint_sha256": str(selected["selected_checkpoint_sha256"]),
                "selected_epoch": int(selected["epoch"]),
            }
            for local_index, union_index in local_to_union.items():
                lineage_rows.append(
                    {
                        "target_index": int(target_index),
                        "variant_id": variant_id,
                        "candidate_index": int(local_index),
                        "latent_id": f"seed{int(_protocol(cfg)['seed'])}_candidate{int(local_index):03d}",
                        "union_candidate_index": int(union_index),
                        "structure_sha256": hash_array(
                            np.asarray(candidates[local_index], dtype=np.float32)
                        ),
                    }
                )
        assert target_template is not None
        reference_hashes = selected_hashes.get(reference_id, set())
        for variant_id, hashes in selected_hashes.items():
            overlap_rows.append(
                {
                    "target_index": int(target_index),
                    "variant_id": variant_id,
                    "reference_id": reference_id,
                    "top_m_overlap_count": len(reference_hashes & hashes),
                    "top_m_overlap_fraction": float(
                        len(reference_hashes & hashes) / max(len(reference_hashes | hashes), 1)
                    ),
                }
            )
        merged_targets.append(
            {
                "target_id": f"postrepair_val_{int(target_index):05d}",
                "target_index": int(target_index),
                "local_pos": int(position),
                "condition": target_template.get("condition", {}),
                "sample_id": str(target_template.get("sample_id", f"target_{int(target_index)}")),
                "split": "val",
                "dataset_id": Path(str(_dataset_cfg(cfg)["path"])).stem,
                "candidates": union,
                "candidate_union_sha256": _sha256_json(union),
                "strategy_rankings": rankings,
            }
        )

    strategy_payload = {
        "version": 2,
        "kind": "postrepair_inverse_recipe_candidate_union",
        "dataset_path": str(_dataset_cfg(cfg)["path"]),
        "validation_boundary": "postrepair_validation_candidate_pools_no_mpb_meep",
        "top_m": int(_protocol(cfg)["replay_top_m"]),
        "primary_strategy": reference_id,
        "strategies": [
            {
                "strategy_id": str(item["variant_id"]),
                "generator_checkpoint_sha256": str(item["selected_checkpoint_sha256"]),
            }
            for item in selected_rows
        ],
        "targets": merged_targets,
    }
    screen_dir = run / "screen"
    screen_dir.mkdir(parents=True, exist_ok=True)
    strategy_path = screen_dir / "strategy_candidates.json"
    _atomic_json(strategy_path, strategy_payload)
    _write_csv(run / "candidate_lineage.csv", lineage_rows)
    _write_csv(run / "selection_overlap.csv", overlap_rows)
    target_id_hash = _sha256_json([int(item["target_index"]) for item in merged_targets])
    shared_latent_ids = [
        f"target{int(target_index):05d}_seed{int(_protocol(cfg)['seed'])}_candidate{candidate_index:03d}"
        for target_index in target_indices
        for candidate_index in range(int(_protocol(cfg)["requested_k"]))
    ]
    manifest = {
        "version": 2,
        "status": "candidate_pools_ready",
        "validation_boundary": "validation_selected_candidate_pools_no_mpb",
        "target_count": len(merged_targets),
        "selected_variant_count": len(selected_rows),
        "target_indices_sha256": target_id_hash,
        "latent_ids_sha256": _sha256_json(shared_latent_ids),
        "strategy_candidates_path": str(strategy_path),
        "strategy_candidates_sha256": _sha256_file(strategy_path),
        "arms": arm_lineage,
        "joint_structure_deduplication": True,
        "real_mpb_smoke_authorized": True,
        "pilot_replay_authorized": False,
    }
    _atomic_json(run / "candidate_pool_manifest.json", manifest)
    return screen_dir

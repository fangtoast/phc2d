"""Derive follow-up configurations from completed surrogate decisions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.workflows.inverse.generator_comparison import stage_configs
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    SURROGATE_OBJECTIVE_EVIDENCE_STATUS,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    require_file_hash as _require_hash,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    sha256_file as _sha256_file,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    surrogate_variants as _surrogate_variants,
)


def run_a2_surrogate_derive_objective(
    config_path: str | Path,
    *,
    run_dir: str | Path,
) -> Path:
    """Write primary-only objective configs for selected or all frequency surrogates."""

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    selection = _mapping(cfg.get("selection"), name="selection")
    variants = {str(item["id"]): item for item in _surrogate_variants(cfg)}
    selection_mode = str(selection.get("mode", "promoted_three"))
    decision_path: Path | None = None
    if selection_mode == "all_frequency_surrogates":
        promoted_ids = list(variants)
        required_count = int(selection.get("required_promoted_arm_count", 7))
        if len(promoted_ids) != required_count:
            raise ValueError(
                f"all-frequency objective derivation expected {required_count} variants, "
                f"found {len(promoted_ids)}"
            )
    else:
        explicit = str(selection.get("promotion_decision_path", "")).strip()
        decision_path = Path(explicit) if explicit else run / "promotion_decision.json"
        if not decision_path.is_file():
            raise FileNotFoundError(f"promotion decision not found: {decision_path}")
        decision = json.loads(decision_path.read_text(encoding="utf-8"))
        if str(decision.get("status")) != "pass":
            raise RuntimeError("objective config derivation requires a passing promotion decision")
        promoted_ids = [str(item) for item in decision["promoted_surrogate_ids"]]
        if len(promoted_ids) != 3 or promoted_ids[0] != "fno2d_band_v2":
            raise ValueError("promotion decision must contain FNO reference plus two challengers")
    objective_root = run / "objective"
    config_root = objective_root / "configs"
    config_root.mkdir(parents=True, exist_ok=True)
    arm_rows: list[dict[str, Any]] = []
    for variant_id in promoted_ids:
        variant = variants[variant_id]
        arm_dir = objective_root / variant_id
        arm_cfg = stage_configs.surrogate_objective_arm_config(cfg, variant=variant, run_dir=arm_dir)
        arm_config_path = config_root / f"{variant_id}.yaml"
        arm_config_path.write_text(
            yaml.safe_dump(arm_cfg, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        arm_rows.append(
            {
                "surrogate_id": variant_id,
                "kind": str(variant["kind"]),
                "model_name": str(variant["model_name"]),
                "config_path": str(arm_config_path),
                "run_dir": str(arm_dir),
                "seed": 0,
                "cross_surrogate_weight": 0.0,
                "status": "config_ready_not_trained",
            }
        )
    manifest = {
        "version": 1,
        "status": "config_ready_not_trained",
        "evidence_status": SURROGATE_OBJECTIVE_EVIDENCE_STATUS,
        "selection_mode": selection_mode,
        "promotion_decision_path": str(decision_path) if decision_path else None,
        "promotion_decision_sha256": _sha256_file(decision_path) if decision_path else None,
        "arms": arm_rows,
        "historical_dual_surrogate_control_role": "read_only_separate_control",
        "test_accessed_for_selection": False,
    }
    _atomic_json(objective_root / "objective_arm_manifest.json", manifest)
    return objective_root


def run_a2_surrogate_derive_formal(
    config_path: str | Path,
    *,
    run_dir: str | Path,
) -> Path:
    """Write a gated two-model, three-seed formal execution manifest."""

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    formal = _mapping(cfg.get("formal"), name="formal")
    decision_value = str(formal.get("objective_promotion_decision_path", "")).strip()
    decision_path = Path(decision_value) if decision_value else run / "objective_promotion_decision.json"
    if not decision_path.is_file():
        raise FileNotFoundError(
            "formal derivation requires objective_promotion_decision.json from the seed-0 "
            f"validation MPB pilot: {decision_path}"
        )
    decision = json.loads(decision_path.read_text(encoding="utf-8"))
    challenger_id = str(decision.get("best_challenger_id", "")).strip()
    if not challenger_id or challenger_id == "fno2d_band_v2":
        raise ValueError("objective promotion decision must identify one non-FNO challenger")
    variants = {str(item["id"]): item for item in _surrogate_variants(cfg)}
    if challenger_id not in variants:
        raise ValueError(f"unknown formal challenger id: {challenger_id}")
    seeds = [int(item) for item in formal.get("seeds", [0, 1, 2])]
    if seeds != [0, 1, 2]:
        raise ValueError("formal surrogate comparison requires seeds [0, 1, 2]")
    test_manifest = Path(str(formal["test_target_manifest_path"]))
    test_manifest_hash = _require_hash(
        test_manifest,
        str(formal["test_target_manifest_sha256"]),
        label="formal test100 target manifest",
    )
    steps: list[dict[str, Any]] = []
    for surrogate_id in ("fno2d_band_v2", challenger_id):
        for seed in seeds:
            steps.append(
                {
                    "surrogate_id": surrogate_id,
                    "seed": seed,
                    "reconstruction_pretrain_required": seed != 0,
                    "objective_finetune_required": True,
                    "validation_checkpoint_selection_required": True,
                    "test_target_manifest_path": str(test_manifest),
                    "requested_k": int(_protocol(cfg)["requested_k"]),
                    "replay_top_m": int(_protocol(cfg)["replay_top_m"]),
                    "mpb_solve_cap": int(formal.get("mpb_solve_cap_per_arm_seed", 500)),
                    "status": "blocked_pending_seed_specific_checkpoint",
                }
            )
    formal_root = run / "formal"
    _atomic_json(
        formal_root / "formal_execution_manifest.json",
        {
            "version": 1,
            "status": "config_ready_execution_blocked",
            "reference_id": "fno2d_band_v2",
            "challenger_id": challenger_id,
            "seeds": seeds,
            "test_target_manifest_path": str(test_manifest),
            "test_target_manifest_sha256": test_manifest_hash,
            "selection_split": "val",
            "final_evaluation_split": "test",
            "test_accessed_for_selection": False,
            "formal_completed": False,
            "steps": steps,
        },
    )
    return formal_root

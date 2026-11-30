"""Select eligible checkpoints after repair from frozen validation evidence."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

from phc2d.inverse.config import config_mapping as _mapping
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
    postrepair_variants as _postrepair_variants,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)
from phc2d.workflows.inverse.generator_comparison.training import (
    _evaluate_checkpoint,
    _history_row_for_epoch,
)


def _postrepair_gate_failures(
    row: Mapping[str, Any],
    *,
    gates: Mapping[str, Any],
) -> list[str]:
    checks = (
        ("validity_rate", float(row["validity_rate"]), float(gates["validity_rate_min"]), "min"),
        ("effective_unique_k", float(row["effective_unique_k"]), float(gates["effective_k_mean_min"]), "min"),
        ("effective_unique_k_p10", float(row["effective_unique_k_p10"]), float(gates["effective_k_p10_min"]), "min"),
        ("continuous_candidate_std", float(row["continuous_candidate_std"]), float(gates["continuous_candidate_std_min"]), "min"),
        ("threshold_margin_fraction", float(row["threshold_margin_fraction"]), float(gates["threshold_margin_fraction_max"]), "max"),
        ("latent_input_gradient_norm", float(row["latent_input_gradient_norm"]), float(gates["latent_gradient_norm_min"]), "min"),
        ("mode_coverage_fraction", float(row["mode_coverage_fraction"]), float(gates["mode_coverage_fraction_min"]), "min"),
    )
    failures: list[str] = []
    for name, actual, threshold, direction in checks:
        if not math.isfinite(actual):
            failures.append(f"{name}:non_finite")
        elif direction == "min" and actual < threshold:
            failures.append(f"{name}:{actual}<{threshold}")
        elif direction == "max" and actual > threshold:
            failures.append(f"{name}:{actual}>{threshold}")
    if bool(gates.get("require_finite_training_metrics", True)) and not bool(row["training_metrics_finite"]):
        failures.append("training_metrics:non_finite")
    if bool(gates.get("require_cuda_no_fallback", True)):
        if str(row["resolved_device"]).strip().lower().startswith("cuda") is False:
            failures.append(f"resolved_device:{row['resolved_device']}")
        if str(row.get("device_fallback_reason", "")).strip() not in {"", "None", "null"}:
            failures.append(f"device_fallback_reason:{row['device_fallback_reason']}")
    for name in (
        "validation_best_of_k_surrogate_mre",
        "validation_primary_selected_common_fno_mre",
        "candidate_sampling_time_s",
        "primary_surrogate_ranking_time_s",
        "common_fno_diagnostic_ranking_time_s",
    ):
        if not math.isfinite(float(row[name])):
            failures.append(f"{name}:non_finite")
    return failures


def _select_postrepair_checkpoint(
    rows: Sequence[Mapping[str, Any]],
) -> tuple[dict[str, Any], str]:
    """Apply the frozen hierarchical checkpoint rule without accessing test data."""

    if not rows:
        raise ValueError("post-repair checkpoint selection requires at least one row")
    eligible = [dict(row) for row in rows if str(row["gate_status"]) == "pass"]
    if not eligible:
        return min((dict(row) for row in rows), key=lambda row: int(row["epoch"])), (
            "blocked_candidate_health"
        )
    return min(
        eligible,
        key=lambda row: (
            float(row["selection_score_max_primary_common_mre"]),
            float(row["threshold_margin_fraction"]),
            float(row["sampling_plus_ranking_time_s"]),
            int(row["epoch"]),
        ),
    ), "selected"


def run_a2_postrepair_select(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Evaluate epochs 10/30/50 and select one healthy checkpoint per inverse recipe."""

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    preflight_path = run / "preflight_decision.json"
    if not preflight_path.is_file():
        raise FileNotFoundError("preflight_decision.json is required before checkpoint selection")
    preflight = json.loads(preflight_path.read_text(encoding="utf-8"))
    if str(preflight.get("status")) != "pass" or not bool(preflight.get("selection_authorized")):
        raise RuntimeError("post-repair checkpoint selection is not authorized by preflight")

    selection_cfg = _mapping(cfg.get("checkpoint_selection"), name="checkpoint_selection")
    gates = _mapping(selection_cfg.get("hard_gates"), name="checkpoint_selection.hard_gates")
    common = {
        key: value
        for key, value in _mapping(
            cfg.get("common_diagnostic_ranker"),
            name="common_diagnostic_ranker",
        ).items()
        if key not in {"sha256", "read_only", "id", "k_path_sha256"}
    }
    selection_dir = run / "checkpoint_selection"
    selection_dir.mkdir(parents=True, exist_ok=True)
    all_rows: list[dict[str, Any]] = []
    selected_rows: list[dict[str, Any]] = []
    for variant in _postrepair_variants(cfg):
        variant_id = str(variant["id"])
        training_path = Path(str(variant["training_config_path"]))
        history_path = training_path.parent / "history.csv"
        metrics_path = training_path.parent / "metrics.json"
        training_metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        numeric_training_values = [
            float(value)
            for value in training_metrics.values()
            if isinstance(value, (int, float)) and not isinstance(value, bool)
        ]
        training_metrics_finite = bool(numeric_training_values) and all(
            math.isfinite(value) for value in numeric_training_values
        )
        variant_rows: list[dict[str, Any]] = []
        for checkpoint in variant["generator_checkpoints"]:
            entry = _mapping(checkpoint, name=f"{variant_id}.generator_checkpoint")
            epoch = int(entry["epoch"])
            eval_config = stage_configs.postrepair_checkpoint_eval_config(
                cfg,
                variant=variant,
                checkpoint=entry,
                run_dir=selection_dir / variant_id / f"epoch_{epoch}",
            )
            eval_config_path = selection_dir / f"{variant_id}_epoch_{epoch}.yaml"
            eval_config_path.write_text(
                yaml.safe_dump(eval_config, sort_keys=False, allow_unicode=True),
                encoding="utf-8",
            )
            evaluated = _evaluate_checkpoint(
                eval_config_path,
                Path(str(entry["path"])),
                diagnostic_surrogate_cfg=common,
            )
            history = _history_row_for_epoch(history_path, epoch=epoch)
            row: dict[str, Any] = {
                "variant_id": variant_id,
                "role_group": str(variant["role_group"]),
                "source_lane": str(variant["source_lane"]),
                "epoch": epoch,
                **evaluated,
                "latent_input_gradient_norm": float(history.get("latent_input_gradient_norm", 0.0)),
                "mode_coverage_fraction": float(history.get("mode_coverage_fraction", 0.0)),
                "training_objective_total_loss": float(history.get("objective_total_loss", float("nan"))),
                "training_metrics_finite": training_metrics_finite,
                "resolved_device": str(training_metrics.get("resolved_device", "")),
                "device_fallback_reason": training_metrics.get("device_fallback_reason"),
            }
            failures = _postrepair_gate_failures(row, gates=gates)
            row["selection_score_max_primary_common_mre"] = max(
                float(row["validation_best_of_k_surrogate_mre"]),
                float(row["validation_primary_selected_common_fno_mre"]),
            )
            row["sampling_plus_ranking_time_s"] = sum(
                float(row[name])
                for name in (
                    "candidate_sampling_time_s",
                    "primary_surrogate_ranking_time_s",
                    "common_fno_diagnostic_ranking_time_s",
                )
            )
            row["gate_status"] = "pass" if not failures else "blocked_candidate_health"
            row["gate_failures"] = json.dumps(failures, ensure_ascii=False)
            variant_rows.append(row)
            all_rows.append(row)
        chosen, selection_status = _select_postrepair_checkpoint(variant_rows)
        eligible = selection_status == "selected"
        selected = {
            **chosen,
            "selection_status": selection_status,
            "selected_checkpoint_path": str(chosen["checkpoint_path"]) if eligible else "",
            "selected_checkpoint_sha256": str(chosen["checkpoint_sha256"]) if eligible else "",
        }
        selected_rows.append(selected)
        arm_dir = selection_dir / variant_id
        arm_dir.mkdir(parents=True, exist_ok=True)
        _atomic_json(arm_dir / "selected_checkpoint.json", selected)

    _write_csv(run / "candidate_health.csv", all_rows)
    _write_csv(run / "primary_common_diagnostic_metrics.csv", all_rows)
    _write_csv(run / "checkpoint_selection.csv", selected_rows)
    selected_manifest = {
        "version": 2,
        "status": "selection_complete",
        "evidence_status": "validation_checkpoint_selection_no_mpb",
        "selected_variant_count": sum(
            str(row["selection_status"]) == "selected" for row in selected_rows
        ),
        "blocked_variant_count": sum(
            str(row["selection_status"]) != "selected" for row in selected_rows
        ),
        "target_indices_sha256": _sha256_json(_target_indices(cfg)),
        "latent_seed": int(_protocol(cfg)["seed"]),
        "variants": selected_rows,
        "real_mpb_smoke_authorized": any(
            str(row["selection_status"]) == "selected" for row in selected_rows
        ),
        "pilot_replay_authorized": False,
    }
    _atomic_json(run / "validation_selected_checkpoints.json", selected_manifest)
    return run

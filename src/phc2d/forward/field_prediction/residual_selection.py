"""Apply the frozen target-residual candidate and pilot selection rules.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import math
from typing import (
    Any,
    Mapping,
)

import numpy as np


def candidate_decision(
    calibration: list[dict[str, Any]],
    structure_rows: list[dict[str, Any]],
    *,
    candidates: Mapping[str, list[dict[str, Any]]],
    source_decision: Mapping[str, Any],
    thresholds: Mapping[str, Any],
    required_seeds: set[int],
) -> dict[str, Any]:
    source_candidates = dict(source_decision["candidate_decisions"])
    candidate_decisions: dict[str, dict[str, Any]] = {}
    scores: dict[str, float] = {}
    eligible: list[str] = []
    for candidate, cases in sorted(candidates.items()):
        names = {str(case["name"]) for case in cases}
        candidate_calibration = [row for row in calibration if str(row["case"]) in names]
        calibration_by_seed = {int(row["seed"]): row for row in candidate_calibration}
        target_ready = bool(
            set(calibration_by_seed) == required_seeds
            and all(
                str(row["physics_target_residual_64_ready"]) == "pass"
                for row in calibration_by_seed.values()
            )
        )
        frequency_values = [
            float(row["frequency_mre_pct"])
            for row in structure_rows
            if str(row["case"]) in names
        ]
        score = float(np.mean(frequency_values)) if frequency_values else float("inf")
        scores[candidate] = score
        if target_ready and math.isfinite(score):
            eligible.append(candidate)
        source = dict(source_candidates[candidate])
        candidate_decisions[candidate] = {
            "physics_frequency_crosscheck_ready": dict(source["physics_frequency_crosscheck_ready"]),
            "physics_target_residual_64_ready": {
                "status": "pass" if target_ready else "blocked",
                "complete_required_seeds": set(calibration_by_seed) == required_seeds,
                "all_seed_calibrations_pass": target_ready,
                "thresholds": dict(thresholds),
            },
            "cross_resolution_zero_shot_pass": dict(source["cross_resolution_zero_shot_pass"]),
            "pino_inverse_adapter_preflight_ready": {"status": "blocked", "reason": "not_run"},
            "pino_paired_mpb_validation_ready": {"status": "blocked", "reason": "not_run"},
            "pino_inverse_rerank_64_ready": {"status": "blocked", "reason": "later_gates_not_run"},
            "pino_inverse_rerank_multires_ready": {
                "status": "blocked",
                "reason": "outside_fixed_resolution_diagnostic_scope",
            },
            "field_inverse_generation_ready": {
                "status": "blocked",
                "reason": "field_generation_is_out_of_scope",
            },
            "mean_validation_frequency_mre_pct": score,
        }
    selected = min(eligible, key=lambda name: (scores[name], name)) if eligible else None
    return {
        "status": "selected" if selected else "blocked",
        "selection_scope": "fixed_resolution_target_residual_diagnostic",
        "eligible_candidates": sorted(eligible),
        "selected_candidate": selected,
        "selection_rule": "all_three_seed_target_residual_gates_then_lowest_mean_frequency_mre",
        "selection_scores": {
            name: {"mean_validation_frequency_mre_pct": scores[name]}
            for name in sorted(scores)
        },
        "candidate_decisions": candidate_decisions,
        "physics_target_residual_64_ready": {
            "status": "pass" if selected else "blocked",
            "selected_candidate": selected,
        },
        "pino_inverse_adapter_preflight_ready": {"status": "blocked", "reason": "not_run"},
        "pino_paired_mpb_validation_ready": {"status": "blocked", "reason": "not_run"},
        "pino_inverse_rerank_64_ready": {"status": "blocked", "reason": "later_gates_not_run"},
        "pino_inverse_rerank_multires_ready": {
            "status": "blocked",
            "reason": "cross_resolution_gate_is_independent",
        },
        "field_inverse_generation_ready": {
            "status": "blocked",
            "reason": "field_generation_is_out_of_scope",
        },
        "next_required_stage": (
            "pino_inverse_adapter_preflight_64"
            if selected
            else "p6_target_frequency_pde_training"
        ),
        "test_accessed": False,
        "mpb_accessed": False,
    }


def pilot_candidate_decision(
    calibration: list[dict[str, Any]],
    structure_rows: list[dict[str, Any]],
    *,
    candidates: Mapping[str, list[dict[str, Any]]],
    thresholds: Mapping[str, Any],
) -> dict[str, Any]:
    """Apply the user-authorized seed-0 conditional adapter-admission rule."""

    candidate_decisions: dict[str, dict[str, Any]] = {}
    scores: dict[str, float] = {}
    eligible: list[str] = []
    for candidate, cases in sorted(candidates.items()):
        names = {str(case["name"]) for case in cases}
        candidate_calibration = [
            row for row in calibration if str(row["case"]) in names
        ]
        pilot_pass = bool(
            len(candidate_calibration) == 1
            and int(candidate_calibration[0]["seed"]) == 0
            and str(candidate_calibration[0]["physics_target_residual_64_ready"]) == "pass"
        )
        frequency_values = [
            float(row["frequency_mre_pct"])
            for row in structure_rows
            if str(row["case"]) in names
        ]
        score = float(np.mean(frequency_values)) if frequency_values else float("inf")
        scores[candidate] = score
        if pilot_pass and math.isfinite(score):
            eligible.append(candidate)
        candidate_decisions[candidate] = {
            "seed0_target_residual_pilot": {
                "status": "pass" if pilot_pass else "blocked",
                "calibration": candidate_calibration[0] if candidate_calibration else None,
                "thresholds": dict(thresholds),
            },
            "mean_validation_frequency_mre_pct": score,
            "physics_target_residual_64_ready": {
                "status": "pass" if pilot_pass else "blocked",
                "evidence_level": "single_seed_conditional",
                "reason": (
                    "user_authorized_seed0_admission"
                    if pilot_pass
                    else "seed0_target_residual_gate_failed"
                ),
            },
        }
    selected = min(eligible, key=lambda name: (scores[name], name)) if eligible else None
    return {
        "status": "conditional_inverse_admission" if selected else "pilot_blocked",
        "pilot_only": True,
        "evidence_level": "single_seed_conditional",
        "selection_scope": "fixed_resolution_seed0_target_residual_pilot",
        "eligible_candidates": sorted(eligible),
        "selected_candidate": selected,
        "selection_rule": "seed0_target_residual_gate_then_lowest_validation_frequency_mre",
        "selection_scores": {
            name: {"mean_validation_frequency_mre_pct": scores[name]}
            for name in sorted(scores)
        },
        "candidate_decisions": candidate_decisions,
        "physics_target_residual_64_ready": {
            "status": "pass" if selected else "blocked",
            "evidence_level": "single_seed_conditional",
            "selected_candidate": selected,
            "reason": (
                "user_authorized_seed0_admission"
                if selected
                else "seed0_target_residual_gate_failed"
            ),
        },
        "pino_inverse_adapter_preflight_ready": {
            "status": "pass" if selected else "blocked",
            "reason": (
                "seed0_conditional_admission_allows_preflight"
                if selected
                else "target_residual_gate_failed"
            ),
        },
        "pino_paired_mpb_validation_ready": {"status": "blocked", "reason": "not_run"},
        "pino_inverse_rerank_64_ready": {
            "status": "blocked",
            "reason": "adapter_and_paired_mpb_gates_not_run",
        },
        "pino_inverse_rerank_multires_ready": {
            "status": "blocked",
            "reason": "outside_fixed_resolution_pilot_scope",
        },
        "field_inverse_generation_ready": {
            "status": "blocked",
            "reason": "field_generation_is_out_of_scope",
        },
        "next_required_stage": (
            "pino_inverse_adapter_preflight_64"
            if selected
            else "analyze_seed0_pilot_failure"
        ),
        "test_accessed": False,
        "mpb_accessed": False,
    }

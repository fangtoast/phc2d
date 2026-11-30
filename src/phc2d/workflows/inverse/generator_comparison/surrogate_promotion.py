"""Decide whether a screened surrogate is eligible for further replay."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.workflows.inverse.generator_comparison.artifacts import read_csv as _read_csv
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
    SURROGATE_ABLATION_MODELS,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    surrogate_variants as _surrogate_variants,
)
from phc2d.workflows.inverse.generator_comparison.statistics import _mean_ci


def _promotion_choice(candidates: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    if not candidates:
        raise ValueError("promotion group has no candidates")
    ordered = sorted(
        (dict(item) for item in candidates),
        key=lambda item: float(item["best_of_k_replay_mre_bands_2_10_pct"]),
    )
    best = ordered[0]
    overlap_group = [
        item
        for item in ordered
        if float(item["ci_low_pct"]) <= float(best["ci_high_pct"])
        and float(item["ci_high_pct"]) >= float(best["ci_low_pct"])
    ]
    return min(
        overlap_group,
        key=lambda item: (
            abs(float(item["surrogate_replay_gap_bands_2_10_pct"])),
            float(item["inference_time_per_sample_ms"]),
            str(item["strategy_id"]),
        ),
    )


def run_a2_surrogate_promote(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Promote the FNO reference plus one forward and one query challenger."""

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    replay_dir = run / "pilot_replay"
    replay_metrics_path = replay_dir / "metrics.json"
    if not replay_metrics_path.is_file():
        raise FileNotFoundError("pilot_replay/metrics.json is required before promotion")
    replay_metrics = json.loads(replay_metrics_path.read_text(encoding="utf-8"))
    if str(replay_metrics.get("replay_backend")) != "real_mpb":
        raise RuntimeError("surrogate promotion requires replay_backend=real_mpb")
    if str(replay_metrics.get("validation_boundary")) != "formal_inverse_candidate_mpb_replay":
        raise RuntimeError("surrogate promotion requires a formal real-MPB validation boundary")
    if int(replay_metrics.get("targets", 0)) != 20:
        raise RuntimeError("surrogate promotion requires complete coverage of 20 pilot targets")
    if int(replay_metrics.get("strategy_count", 0)) != len(SURROGATE_ABLATION_MODELS):
        raise RuntimeError("surrogate promotion requires all seven ranking strategies")
    if float(replay_metrics.get("mpb_replay_success_rate", 0.0)) != 1.0:
        raise RuntimeError("surrogate promotion requires mpb_replay_success_rate=1.0")

    target_rows = _read_csv(replay_dir / "per_target_replay_metrics.csv")
    replay_rows = _read_csv(replay_dir / "per_strategy_replay_metrics.csv")
    if len(target_rows) != 20 * len(SURROGATE_ABLATION_MODELS):
        raise RuntimeError("surrogate promotion requires 20 target rows for each strategy")
    if any(int(row["target_count"]) != 20 for row in replay_rows):
        raise RuntimeError("surrogate promotion requires target_count=20 for every strategy")
    screen_rows = {
        str(row["strategy_id"]): row
        for row in _read_csv(run / "screen" / "strategy_metrics.csv")
    }
    statistics = _mapping(cfg.get("statistics"), name="statistics")
    iterations = int(statistics.get("bootstrap_iterations", 10_000))
    seed = int(statistics.get("bootstrap_seed", 0))
    enriched: list[dict[str, Any]] = []
    for row in replay_rows:
        strategy_id = str(row["strategy_id"])
        values = [
            float(item["best_of_k_replay_mre_bands_2_10_pct"])
            for item in target_rows
            if str(item["strategy_id"]) == strategy_id
        ]
        ci_low, ci_high = _mean_ci(values, seed=seed, iterations=iterations)
        screen = screen_rows[strategy_id]
        enriched.append(
            {
                **row,
                "ci_low_pct": ci_low,
                "ci_high_pct": ci_high,
                "inference_time_per_sample_ms": float(screen["inference_time_per_sample_ms"]),
                "surrogate_ranking_time_s": float(screen["surrogate_ranking_time_s"]),
            }
        )

    variants = _surrogate_variants(cfg)
    roles = {str(item["id"]): str(item.get("role_group", "")) for item in variants}
    reference_id = str(_mapping(cfg["surrogate_matrix"], name="surrogate_matrix")["reference_id"])
    reference = next(item for item in enriched if str(item["strategy_id"]) == reference_id)
    forward = _promotion_choice(
        [
            item
            for item in enriched
            if roles.get(str(item["strategy_id"])) == "forward_challenger"
        ]
    )
    query = _promotion_choice(
        [
            item
            for item in enriched
            if roles.get(str(item["strategy_id"])) == "query_challenger"
        ]
    )
    promoted_ids = [reference_id, str(forward["strategy_id"]), str(query["strategy_id"])]
    decision = {
        "version": 1,
        "status": "pass",
        "evidence_status": "validation_real_mpb_pilot",
        "selection_split": "val",
        "test_accessed_for_selection": False,
        "reference_id": reference_id,
        "promoted_surrogate_ids": promoted_ids,
        "reference": reference,
        "best_forward_challenger": forward,
        "best_query_challenger": query,
        "tie_break_policy": [
            "overlapping_bootstrap_ci",
            "minimum_absolute_surrogate_replay_gap",
            "minimum_inference_time",
            "lexical_strategy_id",
        ],
        "formal_claims_authorized": False,
        "cross_seed_claims_authorized": False,
    }
    _write_csv(run / "pilot_replay_metrics.csv", enriched)
    _atomic_json(run / "promotion_decision.json", decision)
    _atomic_json(
        run / "objective_arm_manifest.json",
        {
            "version": 1,
            "status": "selected_from_validation_pilot",
            "surrogate_ids": promoted_ids,
            "promotion_decision_sha256": _sha256_json(decision),
        },
    )
    return run

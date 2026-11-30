"""Aggregate the fixed-budget pilot replay by method and target."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.workflows.inverse.generator_comparison.artifacts import write_csv as _write_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_objective_bridge as _is_objective_bridge,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)


def _best_replay_by_method_target(path: Path) -> dict[tuple[str, int], float]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    grouped: dict[tuple[str, int], list[float]] = {}
    for row in rows:
        if str(row.get("status")) not in {"computed", "completed"} or not row.get("mpb_replay_mre"):
            continue
        key = (str(row["method"]), int(row["target_index"]))
        grouped.setdefault(key, []).append(float(row["mpb_replay_mre"]))
    return {key: min(values) for key, values in grouped.items()}


def run_a2_pilot_aggregate(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Evaluate the 20-target objective-bridge replay and freeze its promotion decision."""

    cfg = _read_yaml(config_path)
    if not _is_objective_bridge(cfg):
        raise ValueError("pilot aggregate is available only for objective-bridge protocols")
    run = Path(run_dir)
    pilot_cfg = _mapping(cfg.get("pilot"), name="pilot")
    replay_dir = run / "replay_pilot"
    best = _best_replay_by_method_target(replay_dir / "replay_candidates.csv")
    worker_metrics = json.loads((replay_dir / "metrics.json").read_text(encoding="utf-8"))
    baseline_path = Path(str(pilot_cfg["baseline_per_target_metrics_path"]))
    with baseline_path.open("r", encoding="utf-8", newline="") as handle:
        baseline_rows = list(csv.DictReader(handle))
    baseline = {
        (str(row["method"]), int(row["target_index"])): float(row["best_of_k_replay_mre"])
        for row in baseline_rows
    }
    candidate_manifest = json.loads(
        (run / "candidates" / "candidate_manifest.frozen.json").read_text(encoding="utf-8")
    )
    surrogate = {
        (str(record["method"]), int(record["target_index"])): float(
            record["best_of_k_surrogate_mre"]
        )
        for record in candidate_manifest["records"]
    }
    positions = {int(item) for item in pilot_cfg["target_positions"]}
    target_by_position = {
        int(record["target_position"]): int(record["target_index"])
        for record in candidate_manifest["records"]
    }
    target_indices = [target_by_position[position] for position in sorted(positions)]
    promotion_cfg = _mapping(pilot_cfg.get("promotion"), name="pilot.promotion")
    method_rows: list[dict[str, Any]] = []
    for method in [str(item) for item in _mapping(cfg.get("replay"), name="replay")["methods"]]:
        new_values = np.asarray([best[(method, index)] for index in target_indices], dtype=np.float64)
        old_values = np.asarray([baseline[(method, index)] for index in target_indices], dtype=np.float64)
        gap_values = np.asarray(
            [
                abs(best[(method, index)] - surrogate[(method, index)])
                for index in target_indices
            ],
            dtype=np.float64,
        )
        method_gate = _mapping(promotion_cfg[method], name=f"pilot.promotion.{method}")
        relative_improvement = float(1.0 - float(np.mean(new_values)) / float(np.mean(old_values)))
        wins = int(np.sum(new_values < old_values))
        mean_gap = float(np.mean(gap_values))
        failures = []
        if relative_improvement < float(method_gate["relative_mean_improvement_min"]):
            failures.append("relative_mean_improvement_below_gate")
        if wins < int(method_gate["wins_min"]):
            failures.append("paired_win_count_below_gate")
        if mean_gap > float(method_gate["surrogate_replay_gap_max"]):
            failures.append("surrogate_replay_gap_above_gate")
        method_rows.append(
            {
                "method": method,
                "target_count": len(target_indices),
                "new_replay_mean": float(np.mean(new_values)),
                "baseline_replay_mean": float(np.mean(old_values)),
                "relative_mean_improvement": relative_improvement,
                "paired_wins": wins,
                "surrogate_replay_gap_mean": mean_gap,
                "pass": not failures,
                "failures": failures,
            }
        )
    mixture_pass = next(
        bool(row["pass"]) for row in method_rows if row["method"] == "mixture_generator"
    )
    solver_failure_count = int(worker_metrics.get("failed_count", 0))
    decision = {
        "status": "promote_full_100"
        if mixture_pass and solver_failure_count == 0
        else "pilot_completed_no_promotion",
        "mixture_promotion_pass": mixture_pass,
        "solver_failure_count": solver_failure_count,
        "target_indices": target_indices,
        "method_rows": method_rows,
        "evidence_status": "single_seed_adjustment_pilot_replay",
    }
    out = run / "pilot"
    out.mkdir(parents=True, exist_ok=True)
    _atomic_json(out / "promotion_decision.json", decision)
    _write_csv(out / "method_metrics.csv", method_rows)
    _atomic_json(out / "metrics.json", decision)
    _atomic_json(out / "results.json", {"status": decision["status"]})
    report = [
        "# A2 objective bridge 20-target pilot",
        "",
        f"- status: `{decision['status']}`",
        f"- solver failures: `{decision['solver_failure_count']}`",
        "",
        "| method | new mean | baseline mean | relative improvement | wins | replay gap | pass |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in method_rows:
        report.append(
            f"| {row['method']} | {row['new_replay_mean'] * 100:.3f}% | "
            f"{row['baseline_replay_mean'] * 100:.3f}% | "
            f"{row['relative_mean_improvement'] * 100:.1f}% | {row['paired_wins']}/"
            f"{row['target_count']} | {row['surrogate_replay_gap_mean'] * 100:.3f} pp | "
            f"{row['pass']} |"
        )
    (out / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    return out

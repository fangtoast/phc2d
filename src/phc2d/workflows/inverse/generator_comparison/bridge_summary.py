"""Aggregate objective-bridge evaluations on the development roster."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.workflows.inverse.generator_comparison.artifacts import write_csv as _write_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config as _dataset_cfg,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    evidence_status as _evidence_status,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.pilot_summary import (
    _best_replay_by_method_target,
)
from phc2d.workflows.inverse.generator_comparison.statistics import (
    _bootstrap_ci,
    _percentile,
    _sign_test_paired,
)


def _run_a2_objective_bridge_aggregate(
    cfg: Mapping[str, Any],
    *,
    run: Path,
) -> Path:
    """Aggregate the promoted 100-target bridge replay without rewriting frozen baselines."""

    aggregate_dir = run / "aggregate"
    aggregate_dir.mkdir(parents=True, exist_ok=True)
    replay_path = run / "replay" / "replay_candidates.csv"
    with replay_path.open("r", encoding="utf-8", newline="") as handle:
        replay_rows = list(csv.DictReader(handle))
    if any(str(row.get("status")) not in {"computed", "completed"} for row in replay_rows):
        raise ValueError("objective-bridge aggregation requires every replay candidate to be computed")
    best = _best_replay_by_method_target(replay_path)
    manifest = json.loads(
        (run / "candidates" / "candidate_manifest.frozen.json").read_text(encoding="utf-8")
    )
    records = {
        (str(record["method"]), int(record["target_index"])): record
        for record in manifest["records"]
    }
    replay_methods = [str(item) for item in _mapping(cfg.get("replay"), name="replay")["methods"]]
    expected_targets = int(_dataset_cfg(cfg)["expected_target_count"])
    target_indices = sorted(
        {
            int(record["target_index"])
            for record in manifest["records"]
            if str(record["method"]) == replay_methods[0]
        }
    )
    if len(target_indices) != expected_targets:
        raise ValueError(
            f"objective-bridge aggregate has {len(target_indices)} paired targets; expected {expected_targets}"
        )

    pilot_cfg = _mapping(cfg.get("pilot"), name="pilot")
    baseline_per_target_path = Path(str(pilot_cfg["baseline_per_target_metrics_path"]))
    baseline_main_table_path = Path(str(pilot_cfg["baseline_main_table_path"]))
    with baseline_per_target_path.open("r", encoding="utf-8", newline="") as handle:
        baseline_target_rows = list(csv.DictReader(handle))
    with baseline_main_table_path.open("r", encoding="utf-8", newline="") as handle:
        baseline_main_rows = list(csv.DictReader(handle))
    baseline_target = {
        (str(row["method"]), int(row["target_index"])): float(row["best_of_k_replay_mre"])
        for row in baseline_target_rows
    }
    baseline_main = {str(row["method"]): dict(row) for row in baseline_main_rows}

    per_target: list[dict[str, Any]] = []
    per_method: dict[str, dict[int, float]] = {}
    method_rows: list[dict[str, Any]] = []
    for frozen_method in ("retrieval", "direct_inverse"):
        row = dict(baseline_main[frozen_method])
        row["source"] = "frozen_a2_single_seed_v1"
        method_rows.append(row)
        per_method[frozen_method] = {
            int(target_index): float(value)
            for (method, target_index), value in baseline_target.items()
            if method == frozen_method
        }

    for method in replay_methods:
        method_target: dict[int, float] = {}
        for target_index in target_indices:
            key = (method, target_index)
            if key not in best:
                raise ValueError(f"missing bridge replay result for {method} target {target_index}")
            record = records[key]
            value = float(best[key])
            method_target[target_index] = value
            per_target.append(
                {
                    "method": method,
                    "target_index": target_index,
                    "best_of_k_replay_mre": value,
                    "best_of_k_surrogate_mre": float(record["best_of_k_surrogate_mre"]),
                    "surrogate_replay_gap": value - float(record["best_of_k_surrogate_mre"]),
                    "best_of_k_diagnostic_query_mre": float(
                        record["best_of_k_diagnostic_query_mre"]
                    ),
                    "best_of_k_cross_surrogate_gap": float(
                        record["best_of_k_cross_surrogate_gap"]
                    ),
                    "effective_k": int(record["effective_unique_k"]),
                    "effective_m": min(
                        int(_protocol(cfg)["replay_top_m"]),
                        int(record["effective_unique_k"]),
                    ),
                    "continuous_candidate_std": float(record["continuous_candidate_std"]),
                    "threshold_margin_fraction": float(record["threshold_margin_fraction"]),
                    "candidate_sampling_time_s": float(record["sampling_time_s"]),
                    "surrogate_ranking_time_s": float(record["ranking_time_s"]),
                }
            )
        per_method[method] = method_target
        rows = [row for row in per_target if row["method"] == method]
        values = [float(row["best_of_k_replay_mre"]) for row in rows]
        ci_low, ci_high = _bootstrap_ci(values, seed=0)
        selection = json.loads(
            (run / "train" / method / "selected_checkpoint.json").read_text(encoding="utf-8")
        )
        method_rows.append(
            {
                "method": method,
                "source": "objective_bridge_seed0_v1",
                "selected_learning_rate": float(selection["learning_rate"]),
                "selected_epoch": int(selection["epoch"]),
                "replay_mean": float(np.mean(values)),
                "replay_mean_pct": float(np.mean(values) * 100.0),
                "replay_median": float(np.median(values)),
                "replay_median_pct": float(np.median(values) * 100.0),
                "replay_p10": _percentile(values, 10),
                "replay_p10_pct": _percentile(values, 10) * 100.0,
                "replay_p90": _percentile(values, 90),
                "replay_p90_pct": _percentile(values, 90) * 100.0,
                "paired_bootstrap_95_ci_low": ci_low,
                "paired_bootstrap_95_ci_high": ci_high,
                "paired_bootstrap_95_ci_low_pct": ci_low * 100.0,
                "paired_bootstrap_95_ci_high_pct": ci_high * 100.0,
                "surrogate_mre_mean": float(
                    np.mean([float(row["best_of_k_surrogate_mre"]) for row in rows])
                ),
                "surrogate_mre_mean_pct": float(
                    np.mean([float(row["best_of_k_surrogate_mre"]) for row in rows]) * 100.0
                ),
                "surrogate_replay_gap_mean": float(
                    np.mean([float(row["surrogate_replay_gap"]) for row in rows])
                ),
                "surrogate_replay_gap_mean_pct": float(
                    np.mean([float(row["surrogate_replay_gap"]) for row in rows]) * 100.0
                ),
                "diagnostic_query_mre_mean_pct": float(
                    np.mean([float(row["best_of_k_diagnostic_query_mre"]) for row in rows])
                    * 100.0
                ),
                "cross_surrogate_gap_mean_pct": float(
                    np.mean([float(row["best_of_k_cross_surrogate_gap"]) for row in rows])
                    * 100.0
                ),
                "effective_k_mean": float(
                    np.mean([float(row["effective_k"]) for row in rows])
                ),
                "effective_m_mean": float(
                    np.mean([float(row["effective_m"]) for row in rows])
                ),
                "continuous_candidate_std_mean": float(
                    np.mean([float(row["continuous_candidate_std"]) for row in rows])
                ),
                "threshold_margin_fraction_mean": float(
                    np.mean([float(row["threshold_margin_fraction"]) for row in rows])
                ),
                "parameter_count": int(selection["parameter_count"]),
                "candidate_sampling_time_s": float(
                    sum(float(row["candidate_sampling_time_s"]) for row in rows)
                ),
                "surrogate_ranking_time_s": float(
                    sum(float(row["surrogate_ranking_time_s"]) for row in rows)
                ),
            }
        )

    comparisons: list[dict[str, Any]] = []
    for method in replay_methods:
        new_values = np.asarray(
            [per_method[method][index] for index in target_indices],
            dtype=np.float64,
        )
        old_values = np.asarray(
            [baseline_target[(method, index)] for index in target_indices],
            dtype=np.float64,
        )
        delta = new_values - old_values
        ci_low, ci_high = _bootstrap_ci(delta, seed=0)
        comparisons.append(
            {
                "comparison": f"{method}_bridge_vs_original_a2",
                "target_count": expected_targets,
                "bridge_mean": float(np.mean(new_values)),
                "original_a2_mean": float(np.mean(old_values)),
                "relative_mean_improvement": float(
                    1.0 - float(np.mean(new_values)) / float(np.mean(old_values))
                ),
                "paired_wins": int(np.sum(new_values < old_values)),
                "paired_mean_delta": float(np.mean(delta)),
                "paired_bootstrap_95_ci_low": ci_low,
                "paired_bootstrap_95_ci_high": ci_high,
                "sign_test_p": _sign_test_paired(new_values, old_values),
            }
        )
    mixture = per_method["mixture_generator"]
    for baseline_method in ("retrieval", "direct_inverse", "single_mode_generator"):
        left = np.asarray([mixture[index] for index in target_indices], dtype=np.float64)
        right = np.asarray(
            [
                (
                    per_method["single_mode_generator"][index]
                    if baseline_method == "single_mode_generator"
                    else per_method[baseline_method][index]
                )
                for index in target_indices
            ],
            dtype=np.float64,
        )
        delta = left - right
        ci_low, ci_high = _bootstrap_ci(delta, seed=0)
        comparisons.append(
            {
                "comparison": f"bridge_mixture_vs_{baseline_method}",
                "target_count": expected_targets,
                "paired_mean_delta": float(np.mean(delta)),
                "paired_bootstrap_95_ci_low": ci_low,
                "paired_bootstrap_95_ci_high": ci_high,
                "sign_test_p": _sign_test_paired(left, right),
            }
        )

    _write_csv(aggregate_dir / "main_table.csv", method_rows)
    _write_csv(aggregate_dir / "per_target_metrics.csv", per_target)
    _write_csv(aggregate_dir / "paired_comparisons.csv", comparisons)
    metrics = {
        "status": "adjustment_pilot_full_100_completed",
        "evidence_status": _evidence_status(cfg),
        "seed": 0,
        "target_count": expected_targets,
        "original_a1_a2_history_preserved": True,
        "cross_seed_stability_claim_authorized": False,
        "pino_or_physics_rerank_included": False,
        "method_rows": method_rows,
        "comparisons": comparisons,
    }
    _atomic_json(aggregate_dir / "metrics.json", metrics)
    _atomic_json(aggregate_dir / "results.json", metrics)
    report = [
        "# A2 objective-bridge seed0 full replay",
        "",
        "- status: `adjustment_pilot_full_100_completed`",
        f"- evidence_status: `{_evidence_status(cfg)}`",
        "- A1 checkpoints、retrieval 和 direct 均冻结；这里只替换 single/mixture。",
        "- 这是单 seed 调整证据，不提供跨 seed 稳定性结论。",
        "",
        "| method | source | replay mean (%) | median (%) | p10/p90 (%) | effective K/M |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for row in method_rows:
        report.append(
            f"| {row['method']} | {row.get('source', '-')} | "
            f"{float(row['replay_mean_pct']):.3f} | "
            f"{float(row['replay_median_pct']):.3f} | "
            f"{float(row['replay_p10_pct']):.3f}/{float(row['replay_p90_pct']):.3f} | "
            f"{float(row['effective_k_mean']):.2f}/{float(row['effective_m_mean']):.2f} |"
        )
    report.extend(
        [
            "",
            "## Paired comparisons",
            "",
            "| comparison | mean delta | bootstrap 95% CI | sign p |",
            "|---|---:|---|---:|",
        ]
    )
    for row in comparisons:
        report.append(
            f"| {row['comparison']} | {float(row['paired_mean_delta']):.6f} | "
            f"[{float(row['paired_bootstrap_95_ci_low']):.6f}, "
            f"{float(row['paired_bootstrap_95_ci_high']):.6f}] | "
            f"{float(row['sign_test_p']):.6g} |"
        )
    (aggregate_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    return aggregate_dir

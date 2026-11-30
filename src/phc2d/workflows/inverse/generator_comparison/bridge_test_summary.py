"""Compare frozen objective-bridge methods on the test roster."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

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
from phc2d.workflows.inverse.generator_comparison.inputs import (
    require_file_hash as _require_hash,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    selected_training_run as _selected_training_run,
)
from phc2d.workflows.inverse.generator_comparison.pilot_summary import (
    _best_replay_by_method_target,
)
from phc2d.workflows.inverse.generator_comparison.statistics import (
    _bootstrap_ci,
    _percentile,
    _sign_test_paired,
)


def _run_a2_objective_bridge_test625_aggregate(
    cfg: Mapping[str, Any],
    *,
    run: Path,
) -> Path:
    """Aggregate the evaluation-only bridge replay against the historical test625 mixture."""

    aggregate_dir = run / "aggregate"
    aggregate_dir.mkdir(parents=True, exist_ok=True)
    replay_path = run / "replay" / "replay_candidates.csv"
    with replay_path.open("r", encoding="utf-8", newline="") as handle:
        replay_rows = list(csv.DictReader(handle))
    if any(str(row.get("status")) not in {"computed", "completed"} for row in replay_rows):
        raise ValueError("test625 bridge aggregation requires every replay candidate to be computed")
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
            f"objective-bridge test625 aggregate has {len(target_indices)} paired targets; "
            f"expected {expected_targets}"
        )

    evaluation_cfg = _mapping(cfg.get("evaluation"), name="evaluation")
    historical_path = Path(str(evaluation_cfg["historical_baseline_per_target_path"]))
    _require_hash(
        historical_path,
        str(evaluation_cfg["historical_baseline_per_target_sha256"]),
        label="historical test625 baseline",
    )
    with historical_path.open("r", encoding="utf-8", newline="") as handle:
        historical_rows = list(csv.DictReader(handle))
    historical = {
        int(row["target_index"]): float(row["best_of_k_replay_mre_bands_2_10_pct"]) / 100.0
        for row in historical_rows
    }
    historical_surrogate = {
        int(row["target_index"]): float(row["best_of_k_surrogate_mre_bands_2_10_pct"]) / 100.0
        for row in historical_rows
    }
    if set(target_indices) != set(historical):
        raise ValueError("historical test625 baseline target set does not match current manifest")

    per_target: list[dict[str, Any]] = []
    per_method: dict[str, dict[int, float]] = {}
    method_rows: list[dict[str, Any]] = []
    historical_values = [historical[index] for index in target_indices]
    historical_ci_low, historical_ci_high = _bootstrap_ci(historical_values, seed=0)
    method_rows.append(
        {
            "method": "historical_objective_mixture",
            "source": "inverse_mixture_generator_v2_10000_test625_seed2",
            "selected_learning_rate": 0.0001,
            "selected_epoch": "",
            "replay_mean": float(np.mean(historical_values)),
            "replay_mean_pct": float(np.mean(historical_values) * 100.0),
            "replay_median": float(np.median(historical_values)),
            "replay_median_pct": float(np.median(historical_values) * 100.0),
            "replay_p10": _percentile(historical_values, 10),
            "replay_p10_pct": _percentile(historical_values, 10) * 100.0,
            "replay_p90": _percentile(historical_values, 90),
            "replay_p90_pct": _percentile(historical_values, 90) * 100.0,
            "paired_bootstrap_95_ci_low": historical_ci_low,
            "paired_bootstrap_95_ci_high": historical_ci_high,
            "paired_bootstrap_95_ci_low_pct": historical_ci_low * 100.0,
            "paired_bootstrap_95_ci_high_pct": historical_ci_high * 100.0,
            "surrogate_mre_mean": float(
                np.mean([historical_surrogate[index] for index in target_indices])
            ),
            "surrogate_mre_mean_pct": float(
                np.mean([historical_surrogate[index] for index in target_indices]) * 100.0
            ),
            "surrogate_replay_gap_mean": float(
                np.mean(
                    [
                        historical[index] - historical_surrogate[index]
                        for index in target_indices
                    ]
                )
            ),
            "surrogate_replay_gap_mean_pct": float(
                np.mean(
                    [
                        historical[index] - historical_surrogate[index]
                        for index in target_indices
                    ]
                )
                * 100.0
            ),
            "effective_k_mean": float(evaluation_cfg.get("historical_effective_k_mean", 0.0)),
            "effective_m_mean": int(_protocol(cfg)["replay_top_m"]),
        }
    )

    selected_run = _selected_training_run(cfg, run=run)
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
            (
                selected_run / "train" / method / "selected_checkpoint.json"
            ).read_text(encoding="utf-8")
        )
        method_rows.append(
            {
                "method": method,
                "source": "objective_bridge_seed0_v1_frozen_test625",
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

    comparisons = paired_bridge_comparisons(
        historical_values=historical_values,
        replay_methods=replay_methods,
        target_indices=target_indices,
        per_method=per_method,
    )
    _write_csv(aggregate_dir / "main_table.csv", method_rows)
    _write_csv(aggregate_dir / "per_target_metrics.csv", per_target)
    _write_csv(aggregate_dir / "paired_comparisons.csv", comparisons)
    metrics = {
        "status": "adjustment_test625_completed",
        "evidence_status": _evidence_status(cfg),
        "seed": 0,
        "target_count": expected_targets,
        "evaluation_scope": "complete_test_split",
        "training_reused_without_update": True,
        "historical_baseline_protocol_matched": False,
        "cross_seed_stability_claim_authorized": False,
        "pino_or_physics_rerank_included": False,
        "method_rows": method_rows,
        "comparisons": comparisons,
    }
    _atomic_json(aggregate_dir / "metrics.json", metrics)
    _atomic_json(aggregate_dir / "results.json", metrics)
    report = [
        "# A2 objective-bridge seed0 test625 replay",
        "",
        "- status: `adjustment_test625_completed`",
        f"- evidence_status: `{_evidence_status(cfg)}`",
        "- 当前 bridge checkpoint、A1 ranker 与候选规则均冻结，未重新训练。",
        "- 历史 mixture 使用 seed2 与旧 ranker；相同 625 targets 支持性能配对比较，"
        "但不能把差异归因于单一因素。",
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
            f"{float(row.get('effective_k_mean', 0.0)):.2f}/"
            f"{float(row.get('effective_m_mean', 0.0)):.2f} |"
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


def paired_bridge_comparisons(
    *,
    historical_values: Sequence[float],
    replay_methods: Sequence[str],
    target_indices: Sequence[int],
    per_method: Mapping[str, Mapping[int, float]],
) -> list[dict[str, Any]]:
    """Compare each bridge to its matched historical targets and the two generators to one another."""
    comparisons: list[dict[str, Any]] = []
    historical_array = np.asarray(historical_values, dtype=np.float64)
    for method in replay_methods:
        current = np.asarray(
            [per_method[method][index] for index in target_indices],
            dtype=np.float64,
        )
        delta = current - historical_array
        ci_low, ci_high = _bootstrap_ci(delta, seed=0)
        comparisons.append(
            {
                "comparison": f"{method}_bridge_seed0_vs_historical_mixture_seed2",
                "target_count": len(target_indices),
                "bridge_mean": float(np.mean(current)),
                "historical_mean": float(np.mean(historical_array)),
                "relative_mean_improvement": float(
                    1.0 - float(np.mean(current)) / float(np.mean(historical_array))
                ),
                "paired_wins": int(np.sum(current < historical_array)),
                "paired_mean_delta": float(np.mean(delta)),
                "paired_bootstrap_95_ci_low": ci_low,
                "paired_bootstrap_95_ci_high": ci_high,
                "sign_test_p": _sign_test_paired(current, historical_array),
            }
        )
    single = np.asarray(
        [per_method["single_mode_generator"][index] for index in target_indices],
        dtype=np.float64,
    )
    mixture = np.asarray(
        [per_method["mixture_generator"][index] for index in target_indices],
        dtype=np.float64,
    )
    delta = mixture - single
    ci_low, ci_high = _bootstrap_ci(delta, seed=0)
    comparisons.append(
        {
            "comparison": "bridge_mixture_vs_single_mode_generator",
            "target_count": len(target_indices),
            "paired_mean_delta": float(np.mean(delta)),
            "paired_bootstrap_95_ci_low": ci_low,
            "paired_bootstrap_95_ci_high": ci_high,
            "sign_test_p": _sign_test_paired(mixture, single),
        }
    )
    return comparisons

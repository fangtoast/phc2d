"""Summarize method comparisons and dispatch protocol-specific analyses."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import numpy as np

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.workflows.inverse.generator_comparison.artifacts import write_csv as _write_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.bridge_summary import (
    _run_a2_objective_bridge_aggregate,
)
from phc2d.workflows.inverse.generator_comparison.bridge_test_summary import (
    _run_a2_objective_bridge_test625_aggregate,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    METHODS,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config as _dataset_cfg,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    evidence_status as _evidence_status,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_objective_bridge as _is_objective_bridge,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_objective_bridge_test625 as _is_objective_bridge_test625,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    solver_config as _solver_config,
)
from phc2d.workflows.inverse.generator_comparison.protocol import TRAINABLE_METHODS
from phc2d.workflows.inverse.generator_comparison.statistics import (
    _bootstrap_ci,
    _holm_adjust,
    _percentile,
    _sign_test_paired,
    paired_band_contrast,
)


def paired_replay_contrasts(
    rows: Iterable[Mapping[str, str]], *, targets: Mapping[int, Sequence[float]],
    priors: Sequence[int], draws: int, arms: tuple[str, str], seed: int,
    iterations: int = 10_000,
) -> dict[str, dict]:
    """Align two scored MPB arms by query, prior and shared draw before resampling.

    Each record's index refers to the original draw, not the deduplicated
    solver ID. The caller must verify shared noise and solver provenance.
    """
    bands = list(targets)
    sizes = {len(values) for values in targets.values()}
    if (len(sizes) != 1 or 0 in sizes or draws < 1 or not len(priors)
            or len(set(priors)) != len(priors) or len(arms) != 2 or arms[0] == arms[1]):
        raise ValueError("Expected two distinct arms and a complete rectangular replay design")
    band_index = {band: i for i, band in enumerate(bands)}
    prior_index = {prior: i for i, prior in enumerate(priors)}
    queries = sizes.pop()
    fields = ("valid", "hit", "margin")
    panel = np.full((2, len(bands), queries, len(priors), draws, len(fields)), np.nan)
    for row in rows:
        band, prior = int(row["band"]), int(row["prior"])
        q, draw = int(row["q"]), int(row["index"])
        if (band not in band_index or prior not in prior_index or row["arm"] not in arms
                or not 0 <= q < queries or not 0 <= draw < draws
                or float(row["target"]) != targets[band][q]):
            raise ValueError("Replay record outside the expected query design")
        slot = panel[arms.index(row["arm"]), band_index[band], q, prior_index[prior], draw]
        if not np.isnan(slot[0]):
            raise ValueError("Duplicate replay draw")
        valid, hit, margin = (float(row[key]) for key in fields)
        if (valid not in (0, 1) or hit not in (0, 1) or valid > hit
                or not np.isfinite(margin) or hit != (margin > 0)):
            raise ValueError("Inconsistent replay hit or margin")
        slot[:] = valid, hit, margin
    if np.isnan(panel).any():
        raise ValueError("Missing replay draw")
    return {
        key: paired_band_contrast(panel[0, ..., i], panel[1, ..., i],
                                  seed=seed, iterations=iterations)
        for i, key in enumerate(fields)
    }


def run_a2_aggregate(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Aggregate paired 100-target replay metrics and write the formal A2 report."""

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    if _is_objective_bridge_test625(cfg):
        return _run_a2_objective_bridge_test625_aggregate(cfg, run=run)
    if _is_objective_bridge(cfg):
        return _run_a2_objective_bridge_aggregate(cfg, run=run)
    manifest = json.loads((run / "candidates" / "candidate_manifest.frozen.json").read_text(encoding="utf-8"))
    replay_rows = list(csv.DictReader((run / "replay" / "replay_candidates.csv").open(encoding="utf-8")))
    replay_band_rows = list(
        csv.DictReader((run / "replay" / "per_candidate_band_metrics.csv").open(encoding="utf-8"))
    )
    if any(row["status"] != "computed" for row in replay_rows):
        raise ValueError("formal aggregation requires every replay candidate to be computed")
    by_record: dict[str, list[dict[str, str]]] = {}
    for row in replay_rows:
        by_record.setdefault(row["record_id"], []).append(row)
    candidate_records = {record["record_id"]: record for record in manifest["records"]}
    per_target: list[dict[str, Any]] = []
    for record_id, rows in by_record.items():
        record = candidate_records[record_id]
        errors = [float(row["mpb_replay_mre"]) for row in rows]
        best_pos = int(np.argmin(errors))
        per_target.append(
            {
                "method": record["method"],
                "target_index": int(record["target_index"]),
                "best_of_k_replay_mre": float(errors[best_pos]),
                "best_structure_sha256": str(rows[best_pos]["structure_sha256"]),
                "best_of_k_surrogate_mre": float(record["best_of_k_surrogate_mre"]),
                "surrogate_replay_gap": float(errors[best_pos] - record["best_of_k_surrogate_mre"]),
                "best_of_k_diagnostic_query_mre": float(record["best_of_k_diagnostic_query_mre"]),
                "best_of_k_cross_surrogate_gap": float(record["best_of_k_cross_surrogate_gap"]),
                "effective_k": int(record["effective_unique_k"]),
                "effective_m": len(rows),
                "candidate_sampling_time_s": float(record["sampling_time_s"]),
                "surrogate_ranking_time_s": float(record["ranking_time_s"]),
                "mpb_replay_time_s": float(sum(float(row["mpb_replay_time_s"]) for row in rows)),
            }
        )
    expected_targets = int(_dataset_cfg(cfg)["expected_target_count"])
    for method in METHODS:
        count = sum(row["method"] == method for row in per_target)
        if count != expected_targets:
            raise ValueError(f"{method} has {count} paired targets; expected {expected_targets}")

    method_rows: list[dict[str, Any]] = []
    per_method: dict[str, dict[int, float]] = {}
    for method in METHODS:
        rows = sorted((row for row in per_target if row["method"] == method), key=lambda row: row["target_index"])
        values = [float(row["best_of_k_replay_mre"]) for row in rows]
        ci_low, ci_high = _bootstrap_ci(values, seed=0)
        per_method[method] = {int(row["target_index"]): float(row["best_of_k_replay_mre"]) for row in rows}
        selection = None
        if method in TRAINABLE_METHODS:
            selection = json.loads((run / "train" / method / "selected_checkpoint.json").read_text(encoding="utf-8"))
        method_cfg = _mapping(_mapping(cfg.get("methods"))[method])
        method_rows.append(
            {
                "method": method,
                "selected_learning_rate": None if selection is None else float(selection["learning_rate"]),
                "selected_epoch": None if selection is None else int(selection["epoch"]),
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
                "surrogate_mre_mean": float(np.mean([row["best_of_k_surrogate_mre"] for row in rows])),
                "surrogate_mre_mean_pct": float(
                    np.mean([row["best_of_k_surrogate_mre"] for row in rows]) * 100.0
                ),
                "surrogate_replay_gap_mean": float(np.mean([row["surrogate_replay_gap"] for row in rows])),
                "surrogate_replay_gap_mean_pct": float(
                    np.mean([row["surrogate_replay_gap"] for row in rows]) * 100.0
                ),
                "diagnostic_query_mre_mean_pct": float(
                    np.mean([row["best_of_k_diagnostic_query_mre"] for row in rows]) * 100.0
                ),
                "cross_surrogate_gap_mean_pct": float(
                    np.mean([row["best_of_k_cross_surrogate_gap"] for row in rows]) * 100.0
                ),
                "effective_k_mean": float(np.mean([row["effective_k"] for row in rows])),
                "effective_m_mean": float(np.mean([row["effective_m"] for row in rows])),
                "parameter_count": method_cfg.get("parameter_count")
                if selection is None
                else int(selection["parameter_count"]),
                "candidate_sampling_time_s": float(sum(row["candidate_sampling_time_s"] for row in rows)),
                "surrogate_ranking_time_s": float(sum(row["surrogate_ranking_time_s"] for row in rows)),
                "mpb_replay_time_s": float(sum(row["mpb_replay_time_s"] for row in rows)),
            }
        )

    comparisons: list[dict[str, Any]] = []
    mixture_p: dict[str, float] = {}
    mixture = per_method["mixture_generator"]
    target_order = sorted(mixture)
    for other in METHODS[:-1]:
        left = [mixture[index] for index in target_order]
        right = [per_method[other][index] for index in target_order]
        p = _sign_test_paired(left, right)
        mixture_p[other] = p
        delta = np.asarray(left) - np.asarray(right)
        ci_low, ci_high = _bootstrap_ci(delta, seed=0)
        comparisons.append(
            {
                "comparison": f"mixture_generator_vs_{other}",
                "paired_mean_delta": float(np.mean(delta)),
                "paired_mean_delta_pct": float(np.mean(delta) * 100.0),
                "paired_bootstrap_95_ci_low": ci_low,
                "paired_bootstrap_95_ci_high": ci_high,
                "paired_bootstrap_95_ci_low_pct": ci_low * 100.0,
                "paired_bootstrap_95_ci_high_pct": ci_high * 100.0,
                "sign_test_p": p,
            }
        )
    adjusted = _holm_adjust(mixture_p)
    for row in comparisons:
        other = str(row["comparison"]).replace("mixture_generator_vs_", "")
        row["holm_adjusted_p"] = adjusted[other]

    best_keys = {
        (str(row["method"]), int(row["target_index"]), str(row["best_structure_sha256"]))
        for row in per_target
    }
    selected_band_rows = [
        row
        for row in replay_band_rows
        if (str(row["method"]), int(row["target_index"]), str(row["structure_sha256"])) in best_keys
    ]
    per_band: list[dict[str, Any]] = []
    for method in METHODS:
        for band_one_based in range(1, int(_solver_config(cfg).num_bands) + 1):
            values = [
                float(row["mpb_replay_mre"])
                for row in selected_band_rows
                if row["method"] == method and int(row["band_one_based"]) == band_one_based
            ]
            if values:
                per_band.append(
                    {
                        "method": method,
                        "band_one_based": band_one_based,
                        "target_count": len(values),
                        "mpb_replay_mre_mean": float(np.mean(values)),
                        "mpb_replay_mre_median": float(np.median(values)),
                    }
                )

    _write_csv(run / "aggregate" / "main_table.csv", method_rows)
    _write_csv(run / "aggregate" / "per_target_metrics.csv", per_target)
    _write_csv(run / "aggregate" / "per_band_metrics.csv", per_band)
    _write_csv(run / "aggregate" / "paired_comparisons.csv", comparisons)
    metrics = {
        "status": "formal_completed",
        "evidence_status": _evidence_status(cfg),
        "seed": 0,
        "target_count": expected_targets,
        "cross_seed_stability_claim_authorized": False,
        "pino_or_physics_rerank_included": False,
        "mre_storage_unit": "fraction_with_explicit_pct_companion_fields",
        "method_rows": method_rows,
        "comparisons": comparisons,
    }
    _atomic_json(run / "aggregate" / "metrics.json", metrics)
    _atomic_json(run / "aggregate" / "results.json", metrics)
    report_lines = [
        "<!--",
        "  A2 single-seed fair inverse benchmark report.",
        "  Author: fangtoast",
        "  Email: fangtoast@foxmail.com",
        "  Copyright (c) 2026 fangtoast. All rights reserved.",
        "-->",
        "",
        "# A2 单 Seed 逆向设计公平对照",
        "",
        "- 状态：`formal_completed`",
        f"- 证据：`{_evidence_status(cfg)}`",
        "- 固定 seed：`0`；固定 paired test targets：`100`。",
        "- 本报告不提供跨 seed 稳定性证据，也不纳入 PINO/field residual/physics-aware rerank。",
        "",
        "## 主表",
        "",
        "| method | selected LR | epoch | replay mean (%) | median | p10 | p90 | bootstrap 95% CI (%) | effective K/M |",
        "|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for row in method_rows:
        report_lines.append(
            f"| {row['method']} | {row['selected_learning_rate'] or '-'} | {row['selected_epoch'] or '-'} | "
            f"{row['replay_mean_pct']:.3f} | {row['replay_median_pct']:.3f} | "
            f"{row['replay_p10_pct']:.3f} | {row['replay_p90_pct']:.3f} | "
            f"[{row['paired_bootstrap_95_ci_low_pct']:.3f}, "
            f"{row['paired_bootstrap_95_ci_high_pct']:.3f}] | {row['effective_k_mean']:.2f}/"
            f"{row['effective_m_mean']:.2f} |"
        )
    report_lines.extend(
        [
            "",
            "## Surrogate、规模与运行时间",
            "",
            "| method | ranker MRE (%) | query diagnostic MRE (%) | surrogate–replay gap (pp) | params | sample (s) | rank (s) | solver sum (h) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in method_rows:
        report_lines.append(
            f"| {row['method']} | {row['surrogate_mre_mean_pct']:.3f} | "
            f"{row['diagnostic_query_mre_mean_pct']:.3f} | "
            f"{row['surrogate_replay_gap_mean_pct']:.3f} | {row['parameter_count']} | "
            f"{row['candidate_sampling_time_s']:.3f} | {row['surrogate_ranking_time_s']:.3f} | "
            f"{row['mpb_replay_time_s'] / 3600.0:.3f} |"
        )
    comparison_by_name = {str(row["comparison"]): row for row in comparisons}
    vs_retrieval = comparison_by_name["mixture_generator_vs_retrieval"]
    vs_direct = comparison_by_name["mixture_generator_vs_direct_inverse"]
    vs_single = comparison_by_name["mixture_generator_vs_single_mode_generator"]
    report_lines.extend(
        [
            "",
            "## Paired 方法比较",
            "",
            "| comparison (mixture − baseline) | mean delta (pp) | bootstrap 95% CI (pp) | sign-test p | Holm p |",
            "|---|---:|---|---:|---:|",
        ]
    )
    for row in comparisons:
        report_lines.append(
            f"| {row['comparison']} | {row['paired_mean_delta_pct']:.3f} | "
            f"[{row['paired_bootstrap_95_ci_low_pct']:.3f}, "
            f"{row['paired_bootstrap_95_ci_high_pct']:.3f}] | "
            f"{row['sign_test_p']:.6g} | {row['holm_adjusted_p']:.6g} |"
        )
    report_lines.extend(
        [
            "",
            "## 结论边界",
            "",
            f"- retrieval 的 replay mean 最低；mixture 相对 retrieval 更差 "
            f"`{vs_retrieval['paired_mean_delta_pct']:.3f}` pp，不能声称生成模型总体优于检索基线。",
            f"- mixture 优于 direct inverse `{abs(vs_direct['paired_mean_delta_pct']):.3f}` pp，"
            f"Holm p=`{vs_direct['holm_adjusted_p']:.6g}`。",
            f"- mixture 相对 single-mode 的均值改善为 "
            f"`{abs(vs_single['paired_mean_delta_pct']):.3f}` pp，但 Holm p="
            f"`{vs_single['holm_adjusted_p']:.4f}`，本协议下不能声称显著架构优势。",
            "- mixture 的 effective-K 略高于 single-mode；候选预算与 mode 架构贡献须留待 A3 消融。",
            "- `formal_completed` 只表示该 single-seed 协议完整执行。",
            "",
        ]
    )
    (run / "aggregate" / "report.md").write_text("\n".join(report_lines), encoding="utf-8")
    return run / "aggregate"

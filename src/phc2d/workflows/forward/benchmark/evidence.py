"""Assemble the frozen benchmark tables, case evidence and report.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

from phc2d.forward.config import ForwardRunConfig
from phc2d.workflows.forward.benchmark.protocol import canonical_json


def serialize_for_csv(value: Any) -> Any:
    if isinstance(value, (dict, list, tuple)):
        return canonical_json(value)
    return value


def collect_case_meta(case_row: dict[str, Any]) -> dict[str, Any]:
    train_meta = safe_load_json(Path(case_row["train_run"]) / "run.meta.json")
    eval_meta = safe_load_json(Path(case_row["eval_run"]) / "run.meta.json")
    return {
        "seed": int(case_row["seed"]),
        "train_run": case_row["train_run"],
        "eval_run": case_row["eval_run"],
        "train_case_log_exists": (Path(case_row["train_run"]) / "run.log").is_file(),
        "eval_case_log_exists": (Path(case_row["eval_run"]) / "run.log").is_file(),
        "train_run_has_pid": "pid" in train_meta,
        "train_run_has_start_timestamp": "start_timestamp" in train_meta,
        "train_run_has_end_timestamp": "end_timestamp" in train_meta,
        "train_run_pid": train_meta.get("pid"),
        "eval_run_has_pid": "pid" in eval_meta,
        "eval_run_has_start_timestamp": "start_timestamp" in eval_meta,
        "eval_run_has_end_timestamp": "end_timestamp" in eval_meta,
        "eval_run_pid": eval_meta.get("pid"),
        "train_run_git_commit": train_meta.get("git_commit"),
        "eval_run_git_commit": eval_meta.get("git_commit"),
        "train_run_has_wall_time_total_s": "wall_time_total_s" in train_meta,
        "eval_run_has_wall_time_total_s": "wall_time_total_s" in eval_meta,
        "train_run_utc": train_meta.get("utc"),
        "eval_run_utc": eval_meta.get("utc"),
        "train_run_start_timestamp": train_meta.get("start_timestamp"),
        "train_run_end_timestamp": train_meta.get("end_timestamp"),
        "eval_run_start_timestamp": eval_meta.get("start_timestamp"),
        "eval_run_end_timestamp": eval_meta.get("end_timestamp"),
    }


def write_case_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def safe_load_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return load_json_payload(path)
    except Exception:
        return {}


def merge_json_file(path: Path, payload: Mapping[str, Any]) -> None:
    current = safe_load_json(path)
    current.update(dict(payload))
    write_case_json(path, current)


def write_rows_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("case_id\n", encoding="utf-8")
        return
    columns: list[str] = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: serialize_for_csv(row.get(key)) for key in columns})


def load_json_payload(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_benchmark_report(
    config: ForwardRunConfig,
    case_rows: list[dict[str, Any]],
    per_band_rows: list[dict[str, Any]],
    *,
    completed_at: datetime,
) -> Path:
    report_dir = Path("docs/results")
    report_path = Path(config.report_path) if config.report_path else report_dir / f"representation_benchmark_{completed_at.strftime('%Y%m%d')}.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    best_mse = min(case_rows, key=lambda row: float(row.get("mse", float("inf"))) if row.get("mse") is not None else float("inf"))
    ranking_rows = case_rows[:]
    ranking_rows.sort(key=lambda row: float(row.get("mse", float("inf"))))
    content = [
        "# Representation Benchmark",
        "",
        f"- experiment_id: {config.experiment_id}",
        f"- completed_at: {completed_at.isoformat()}",
        f"- dataset: {config.dataset_path}",
        "",
        "## Case leaderboard",
        "",
        "| case_id | input_repr | model | mse | mae | rmse | avg_MRE_bands_2_10_pct |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in ranking_rows:
        content.append(
            "| {case_id} | {input_repr} | {model} | {mse:.6f} | {mae:.6f} | {rmse:.6f} | {mre} |".format(
                case_id=row["case_id"],
                input_repr=row["input_repr"],
                model=row["model"],
                mse=float(row.get("mse", 0.0)),
                mae=float(row.get("mae", 0.0)),
                rmse=float(row.get("rmse", 0.0)),
                mre=(
                    "n/a"
                    if row.get("avg_MRE_bands_2_10_pct") is None
                    else f"{float(row['avg_MRE_bands_2_10_pct']):.6f}"
                ),
            )
        )
    content.extend(
        [
            "",
            f"Best by MSE: **{best_mse['case_id']}**",
            "",
            f"Per-band rows: {len(per_band_rows)}",
            "",
        ]
    )
    report_path.write_text("\n".join(content), encoding="utf-8")
    return report_path

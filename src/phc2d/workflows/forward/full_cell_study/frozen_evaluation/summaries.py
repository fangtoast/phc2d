"""Summarize paired and cross-resolution scale-study metrics."""

from __future__ import annotations

import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.workflows.forward.full_cell_study.aggregate_wave import MODELS


def _summary(rows: Sequence[Mapping[str, Any]], group_fields: Sequence[str]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, ...], list[Mapping[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[tuple(str(row[field]) for field in group_fields)].append(row)
    output: list[dict[str, Any]] = []
    for key, values in sorted(grouped.items()):
        record: dict[str, Any] = dict(zip(group_fields, key, strict=True))
        for metric in ("bands_2_10_mre_pct", "mae", "rmse"):
            numbers = [float(row[metric]) for row in values]
            record[f"{metric}_mean"] = statistics.mean(numbers)
            record[f"{metric}_std"] = statistics.stdev(numbers) if len(numbers) > 1 else 0.0
        record["cell_count"] = len(values)
        output.append(record)
    return output


def _bootstrap_pair(
    left: tuple[np.ndarray, np.ndarray, np.ndarray],
    right: tuple[np.ndarray, np.ndarray, np.ndarray],
    *,
    replicates: int,
    seed: int,
) -> dict[str, float]:
    if any(a.shape != b.shape for a, b in zip(left, right, strict=True)):
        raise ValueError("paired arrays do not have identical shapes")
    count = int(left[0].size)
    rng = np.random.default_rng(seed)
    distributions = {"mre": [], "mae": [], "rmse": []}
    remaining = int(replicates)
    while remaining:
        chunk = min(50, remaining)
        indices = rng.integers(0, count, size=(chunk, count))
        distributions["mre"].extend(np.mean(right[0][indices], axis=1) - np.mean(left[0][indices], axis=1))
        distributions["mae"].extend(np.mean(right[1][indices], axis=1) - np.mean(left[1][indices], axis=1))
        distributions["rmse"].extend(
            np.sqrt(np.mean(right[2][indices], axis=1)) - np.sqrt(np.mean(left[2][indices], axis=1))
        )
        remaining -= chunk
    result: dict[str, float] = {}
    points = {
        "mre": float(np.mean(right[0]) - np.mean(left[0])),
        "mae": float(np.mean(right[1]) - np.mean(left[1])),
        "rmse": float(np.sqrt(np.mean(right[2])) - np.sqrt(np.mean(left[2]))),
    }
    for metric, values in distributions.items():
        array = np.asarray(values, dtype=float)
        result[f"{metric}_delta"] = points[metric]
        result[f"{metric}_ci_low"] = float(np.quantile(array, 0.025))
        result[f"{metric}_ci_high"] = float(np.quantile(array, 0.975))
    return result


def _plot_evaluation_summary(out: Path, current_summary: Sequence[Mapping[str, Any]], resolution_summary: Sequence[Mapping[str, Any]]) -> None:
    import matplotlib.pyplot as plt

    figures = out / "figures"
    figures.mkdir(exist_ok=True)
    figure, axis = plt.subplots(figsize=(10, 5))
    rows = [row for row in current_summary if row["source_representation"] != row["target_representation"]]
    for model in MODELS:
        selected = sorted(
            (row for row in rows if row["model"] == model),
            key=lambda row: (row["source_representation"], int(row["epoch_budget"])),
        )
        axis.plot(
            range(len(selected)),
            [float(row["bands_2_10_mre_pct_mean"]) for row in selected],
            marker="o",
            label=model,
        )
    axis.set_ylabel("Cross-lane test MRE (%)")
    axis.set_xlabel("Direction and epoch-budget cells")
    axis.grid(alpha=0.2)
    axis.legend(fontsize=8)
    figure.tight_layout()
    figure.savefig(figures / "current_40k_cross_evaluation.png", dpi=180)
    figure.savefig(figures / "current_40k_cross_evaluation.pdf")
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(10, 5))
    for resolution in (32, 64, 128):
        values = [
            float(row["bands_2_10_mre_pct_mean"])
            for row in resolution_summary
            if int(row["evaluation_resolution"]) == resolution
        ]
        axis.boxplot(values, positions=[resolution], widths=10)
    axis.set_xticks([32, 64, 128])
    axis.set_xlabel("Input resolution")
    axis.set_ylabel("Test MRE across compatible frozen checkpoints (%)")
    axis.grid(axis="y", alpha=0.2)
    figure.tight_layout()
    figure.savefig(figures / "zero_shot_resolution_transfer.png", dpi=180)
    figure.savefig(figures / "zero_shot_resolution_transfer.pdf")
    plt.close(figure)

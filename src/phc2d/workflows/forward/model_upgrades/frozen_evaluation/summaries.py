"""Summarize and plot matched model-upgrade evaluations."""

from __future__ import annotations

import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np


def _summary(rows: Sequence[Mapping[str, Any]], fields: Sequence[str]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, ...], list[Mapping[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[tuple(str(row[field]) for field in fields)].append(row)
    output: list[dict[str, Any]] = []
    for key, members in sorted(grouped.items()):
        members = sorted(members, key=lambda row: int(row["seed"]))
        seeds = [int(row["seed"]) for row in members]
        if seeds != [0, 1, 2]:
            raise RuntimeError(f"summary group {key} lacks exactly seeds 0,1,2: {seeds}")
        values = [float(row["test_bands_2_10_mre_pct"]) for row in members]
        record: dict[str, Any] = dict(zip(fields, key, strict=True))
        record.update(
            {
                "seed_0": values[0],
                "seed_1": values[1],
                "seed_2": values[2],
                "mean_mre_pct": statistics.fmean(values),
                "std_mre_pct": statistics.stdev(values),
                "worst_seed_mre_pct": max(values),
                "mean_full_matrix_mre_pct": statistics.fmean(
                    float(row["test_full_matrix_mre_pct"]) for row in members
                ),
                "mean_mae": statistics.fmean(float(row["test_mae"]) for row in members),
                "mean_rmse": statistics.fmean(float(row["test_rmse"]) for row in members),
                "mean_ordering_violation_rate": statistics.fmean(
                    float(row["test_ordering_violation_rate"]) for row in members
                ),
                "parameter_count": int(members[0]["parameter_count"]),
                "checkpoint_bytes_mean": statistics.fmean(float(row["checkpoint_bytes"]) for row in members),
                "actual_stop_epoch_0": int(members[0]["actual_stop_epoch"]),
                "actual_stop_epoch_1": int(members[1]["actual_stop_epoch"]),
                "actual_stop_epoch_2": int(members[2]["actual_stop_epoch"]),
                "best_validation_epoch_0": members[0]["best_validation_epoch"],
                "best_validation_epoch_1": members[1]["best_validation_epoch"],
                "best_validation_epoch_2": members[2]["best_validation_epoch"],
                "epoch_100_decision_0": members[0]["epoch_100_decision"],
                "epoch_100_decision_1": members[1]["epoch_100_decision"],
                "epoch_100_decision_2": members[2]["epoch_100_decision"],
                "train_time_s_mean": statistics.fmean(float(row["train_time_s"]) for row in members)
                if all(str(row["train_time_s"]) not in {"", "nan"} for row in members)
                else "",
                "training_peak_gpu_memory_mib_max": max(
                    float(row["training_peak_gpu_memory_mib"]) for row in members
                )
                if all(str(row["training_peak_gpu_memory_mib"]) not in {"", "nan"} for row in members)
                else "",
                "eval_time_s_mean": statistics.fmean(float(row["eval_time_s"]) for row in members),
                "inference_time_per_sample_ms_mean": statistics.fmean(
                    float(row["inference_time_per_sample_ms"]) for row in members
                ),
                "throughput_samples_per_s_mean": statistics.fmean(
                    float(row["throughput_samples_per_s"]) for row in members
                ),
                "evaluation_peak_gpu_memory_mb_max": max(
                    float(row["evaluation_peak_gpu_memory_mb"]) for row in members
                ),
            }
        )
        output.append(record)
    return output


def _paired_bootstrap(
    delta: np.ndarray,
    *,
    seed: int,
    replicates: int,
) -> tuple[float, float, float]:
    values = np.asarray(delta, dtype=np.float64)
    if values.ndim != 1 or values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("paired bootstrap requires a finite non-empty vector")
    rng = np.random.default_rng(seed)
    estimates = np.empty(int(replicates), dtype=np.float64)
    chunk = 200
    for start in range(0, int(replicates), chunk):
        stop = min(start + chunk, int(replicates))
        indices = rng.integers(0, values.size, size=(stop - start, values.size))
        estimates[start:stop] = np.mean(values[indices], axis=1)
    return float(np.mean(values)), float(np.quantile(estimates, 0.025)), float(np.quantile(estimates, 0.975))


def _plot_summaries(
    out: Path,
    native: Sequence[Mapping[str, Any]],
    cross: Sequence[Mapping[str, Any]],
    resolution: Sequence[Mapping[str, Any]],
) -> None:
    import matplotlib.pyplot as plt

    figures = out / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    def bar_plot(rows: Sequence[Mapping[str, Any]], *, title: str, name: str, label_key: Any) -> None:
        labels = [label_key(row) for row in rows]
        values = [float(row["mean_mre_pct"]) for row in rows]
        figure, axis = plt.subplots(figsize=(max(9.0, 0.45 * len(rows)), 5.2))
        axis.bar(range(len(values)), values, color="#3B6FB6")
        axis.set_xticks(range(len(values)), labels, rotation=55, ha="right", fontsize=8)
        axis.set_ylabel("Bands 2–10 MRE (%)")
        axis.set_title(title)
        axis.grid(axis="y", alpha=0.25)
        figure.tight_layout()
        figure.savefig(figures / f"{name}.png", dpi=180)
        figure.savefig(figures / f"{name}.pdf")
        plt.close(figure)

    bar_plot(
        native,
        title="Frozen 50k held-out native evaluation",
        name="native_test_comparison",
        label_key=lambda row: f"{row['model']}:{row['target_lane']}",
    )
    bar_plot(
        cross,
        title="Cross-lane domain-shift diagnostic",
        name="cross_lane_diagnostic",
        label_key=lambda row: f"{row['model']}:{row['source_lane']}→{row['target_lane']}",
    )
    bar_plot(
        resolution,
        title="Zero-shot input-resolution diagnostic",
        name="zero_shot_resolution_diagnostic",
        label_key=lambda row: f"{row['model']}:{row['target_lane']}@{row['evaluation_resolution']}",
    )


def _native_per_band_summary(
    band_rows: Sequence[Mapping[str, Any]],
    completed: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    cells = {str(row["evaluation_id"]): row for row in completed}
    grouped: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    for row in band_rows:
        cell = cells[str(row["evaluation_id"])]
        if cell["source_group"] != "upgrade50k" or not str(cell["contract"]).startswith("native"):
            continue
        key = (
            str(cell["model"]),
            str(cell["head"]),
            str(cell["target_lane"]),
            int(row["band_one_based"]),
        )
        grouped[key].append(float(row["mre_pct"]))
    output: list[dict[str, Any]] = []
    for key, values in sorted(grouped.items()):
        if len(values) != 3:
            raise RuntimeError(f"native per-band group lacks three seeds: {key}")
        output.append(
            {
                "model": key[0],
                "head": key[1],
                "lane": key[2],
                "band_one_based": key[3],
                "mean_mre_pct": statistics.fmean(values),
                "std_mre_pct": statistics.stdev(values),
            }
        )
    if len(output) != 100:
        raise RuntimeError(f"native upgrade per-band summary must contain 100 rows, got {len(output)}")
    return output

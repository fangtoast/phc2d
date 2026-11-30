"""Per-structure residual calibration and bootstrap rank uncertainty.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from collections import defaultdict
from typing import (
    Any,
    Mapping,
)

import numpy as np


def rank(values: np.ndarray) -> np.ndarray:
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values), dtype=np.float64)
    ranks[order] = np.arange(len(values), dtype=np.float64)
    _, inverse, counts = np.unique(values, return_inverse=True, return_counts=True)
    for group in np.flatnonzero(counts > 1):
        indices = np.flatnonzero(inverse == group)
        ranks[indices] = ranks[indices].mean()
    return ranks


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    finite = np.isfinite(x) & np.isfinite(y)
    if int(finite.sum()) < 3:
        return float("nan")
    x_rank = rank(x[finite])
    y_rank = rank(y[finite])
    if float(np.std(x_rank)) == 0.0 or float(np.std(y_rank)) == 0.0:
        return float("nan")
    return float(np.corrcoef(x_rank, y_rank)[0, 1])


def structure_scores(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str, int, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[
            (
                str(row["case"]),
                str(row["candidate"]),
                int(row["seed"]),
                str(row["source_sample_id"]),
                str(row["source_sample_hash"]),
            )
        ].append(row)
    output: list[dict[str, Any]] = []
    for key, values in sorted(grouped.items()):
        target_components = np.asarray(
            [float(row["target_residual_score_component"]) for row in values],
            dtype=np.float64,
        )
        self_components = np.log1p(
            np.square(
                np.asarray([float(row["self_relative_residual"]) for row in values], dtype=np.float64)
            )
        )
        frequency_errors = np.asarray(
            [float(row["frequency_mre_pct"]) for row in values],
            dtype=np.float64,
        )
        rayleigh_errors = np.asarray(
            [float(row["rayleigh_target_log_error"]) for row in values],
            dtype=np.float64,
        )
        all_finite = bool(
            np.isfinite(target_components).all()
            and np.isfinite(self_components).all()
            and np.isfinite(frequency_errors).all()
        )
        output.append(
            {
                "case": key[0],
                "candidate": key[1],
                "kind": "pino",
                "seed": key[2],
                "source_sample_id": key[3],
                "source_sample_hash": key[4],
                "condition_count": len(values),
                "target_residual_score": float(np.median(target_components)),
                "self_residual_score": float(np.median(self_components)),
                "frequency_mre_pct": float(np.mean(frequency_errors)),
                "rayleigh_target_log_error_median": (
                    float(np.nanmedian(rayleigh_errors))
                    if bool(np.isfinite(rayleigh_errors).any())
                    else float("nan")
                ),
                "all_finite": all_finite,
            }
        )
    return output


def bootstrap_structure_ci(
    rows: list[dict[str, Any]],
    *,
    seed: int,
    repeats: int,
) -> tuple[float, float, float]:
    residual = np.asarray([float(row["target_residual_score"]) for row in rows], dtype=np.float64)
    frequency = np.asarray([float(row["frequency_mre_pct"]) for row in rows], dtype=np.float64)
    if len(rows) < 3:
        return float("nan"), float("nan"), float("nan")
    generator = np.random.default_rng(seed)
    bootstrapped: list[float] = []
    for _ in range(repeats):
        sampled = generator.integers(0, len(rows), size=len(rows))
        bootstrapped.append(spearman(residual[sampled], frequency[sampled]))
    finite = np.asarray([value for value in bootstrapped if np.isfinite(value)], dtype=np.float64)
    if len(finite) == 0:
        return spearman(residual, frequency), float("nan"), float("nan")
    return (
        spearman(residual, frequency),
        float(np.quantile(finite, 0.025)),
        float(np.quantile(finite, 0.975)),
    )


def calibration_rows(
    structure_rows: list[dict[str, Any]],
    *,
    bootstrap_seed: int,
    bootstrap_repeats: int,
    thresholds: Mapping[str, Any],
) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str, int], list[dict[str, Any]]] = defaultdict(list)
    for row in structure_rows:
        grouped[(str(row["case"]), str(row["candidate"]), int(row["seed"]))].append(row)
    output: list[dict[str, Any]] = []
    for key, values in sorted(grouped.items()):
        residual = np.asarray([float(row["target_residual_score"]) for row in values], dtype=np.float64)
        frequency = np.asarray([float(row["frequency_mre_pct"]) for row in values], dtype=np.float64)
        all_finite = bool(
            all(bool(row["all_finite"]) for row in values)
            and np.isfinite(residual).all()
            and np.isfinite(frequency).all()
        )
        correlation, lower, upper = bootstrap_structure_ci(
            values,
            seed=bootstrap_seed + int(key[2]),
            repeats=bootstrap_repeats,
        )
        if all_finite:
            low_threshold, high_threshold = np.quantile(residual, [0.25, 0.75])
            low_mre = float(np.mean(frequency[residual <= low_threshold]))
            high_mre = float(np.mean(frequency[residual >= high_threshold]))
            reduction = 100.0 * (high_mre - low_mre) / max(high_mre, 1.0e-12)
        else:
            low_mre = high_mre = reduction = float("nan")
        passed = bool(
            all_finite
            and np.isfinite(lower)
            and lower > float(thresholds["spearman_ci_lower_min_exclusive"])
            and np.isfinite(reduction)
            and reduction >= float(thresholds["quartile_frequency_mre_reduction_min_pct"])
        )
        output.append(
            {
                "case": key[0],
                "candidate": key[1],
                "kind": "pino",
                "seed": key[2],
                "structure_count": len(values),
                "all_finite": all_finite,
                "spearman_target_residual_frequency_error": correlation,
                "spearman_bootstrap_ci_lower": lower,
                "spearman_bootstrap_ci_upper": upper,
                "lowest_residual_quartile_frequency_mre_pct": low_mre,
                "highest_residual_quartile_frequency_mre_pct": high_mre,
                "quartile_frequency_mre_reduction_pct": reduction,
                "physics_target_residual_64_ready": "pass" if passed else "blocked",
            }
        )
    return output

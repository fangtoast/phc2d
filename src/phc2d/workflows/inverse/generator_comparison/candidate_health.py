"""Decide whether each frozen candidate population clears its configured sampling gates."""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.inverse.config import config_mapping


def assess_frozen_candidates(
    records: Sequence[Mapping[str, Any]],
    training_cfg: Mapping[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    """Aggregate candidates by method in the admitted training roster and record failed gates."""
    candidate_health: dict[str, Any] = {}
    candidate_blocked_methods: list[str] = []
    gates = config_mapping(
        training_cfg.get("candidate_health_gates"),
        name="training.candidate_health_gates",
    )
    for method in [str(item) for item in training_cfg["methods_to_train"]]:
        method_records = [record for record in records if record["method"] == method]
        effective = np.asarray(
            [float(record["effective_unique_k"]) for record in method_records],
            dtype=np.float64,
        )
        health_row = {
            "method": method,
            "target_count": len(method_records),
            "validity_rate": float(
                np.mean(
                    [
                        float(record["valid_k"]) / max(float(record["raw_k"]), 1.0)
                        for record in method_records
                    ]
                )
            ),
            "effective_k_mean": float(np.mean(effective)),
            "effective_k_p10": float(np.percentile(effective, 10.0)),
            "continuous_candidate_std": float(
                np.mean([float(record["continuous_candidate_std"]) for record in method_records])
            ),
            "threshold_margin_fraction": float(
                np.mean([float(record["threshold_margin_fraction"]) for record in method_records])
            ),
        }
        failures = []
        for name, value, threshold_value, direction in (
            (
                "validity_rate",
                health_row["validity_rate"],
                float(gates["validity_rate_min"]),
                "min",
            ),
            (
                "effective_k_mean",
                health_row["effective_k_mean"],
                float(gates["effective_k_mean_min"]),
                "min",
            ),
            (
                "effective_k_p10",
                health_row["effective_k_p10"],
                float(gates["effective_k_p10_min"]),
                "min",
            ),
            (
                "continuous_candidate_std",
                health_row["continuous_candidate_std"],
                float(gates["continuous_candidate_std_min"]),
                "min",
            ),
            (
                "threshold_margin_fraction",
                health_row["threshold_margin_fraction"],
                float(gates["threshold_margin_fraction_max"]),
                "max",
            ),
        ):
            if direction == "min" and value < threshold_value:
                failures.append(f"{name}: {value} < {threshold_value}")
            elif direction == "max" and value > threshold_value:
                failures.append(f"{name}: {value} > {threshold_value}")
        health_row["pass"] = not failures
        health_row["failures"] = failures
        candidate_health[method] = health_row
        if failures:
            candidate_blocked_methods.append(method)
    return candidate_health, candidate_blocked_methods

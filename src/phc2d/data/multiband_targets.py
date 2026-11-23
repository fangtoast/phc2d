"""Development-only target selection and support accounting.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import numpy as np


def sampled_edge_bounds(bands: np.ndarray, edge_bounds: tuple[np.ndarray, np.ndarray] | None = None
                        ) -> tuple[np.ndarray, np.ndarray]:
    """Validate that additional sampled k points only tighten the 81-point bounds."""
    values = np.asarray(bands)
    if values.ndim != 3 or values.shape[1] == 0 or values.shape[2] < 2:
        raise ValueError("bands must have shape [samples,k,bands]")
    original_lower, original_upper = values[:, :, :-1].max(axis=1), values[:, :, 1:].min(axis=1)
    if edge_bounds is None:
        return original_lower, original_upper
    lower, upper = edge_bounds
    if (lower.shape != original_lower.shape or upper.shape != original_upper.shape
            or not np.isfinite(lower).all() or not np.isfinite(upper).all()
            or np.any(lower < original_lower - 1e-6) or np.any(upper > original_upper + 1e-6)):
        raise ValueError("additional sampled k points cannot widen the original bounds")
    return lower, upper


def target_support(bands: np.ndarray, split: np.ndarray, targets: list[float], *,
                   margin: float = .0005, min_width: float = 0.,
                   min_train: int = 20, min_val: int = 5,
                   edge_bounds: tuple[np.ndarray, np.ndarray] | None = None) -> list[dict]:
    """Count distinct development structures covering each frozen target."""
    values = np.asarray(bands)
    if min_train <= 0 or min_val <= 0 or margin < 0 or min_width < 0:
        raise ValueError("support thresholds must be positive and margins non-negative")
    if values.ndim != 3 or len(targets) != values.shape[-1] - 1 or len(split) != len(values):
        raise ValueError("target manifest and data dimensions do not match")
    lower, upper = sampled_edge_bounds(values, edge_bounds)
    rows = []
    for pair, frequency in enumerate(targets):
        coverage = ((lower[:, pair] + margin < frequency)
                    & (upper[:, pair] - margin > frequency)
                    & (upper[:, pair] - lower[:, pair] >= min_width))
        counts = {name: int(np.sum(coverage & (split == name))) for name in ("train", "val")}
        rows.append({"lower_band": pair + 1, "target_frequency": float(frequency),
                     **counts, "support_gate": counts["train"] >= min_train and counts["val"] >= min_val})
    return rows


def choose_development_targets(bands: np.ndarray, split: np.ndarray, *,
                               margin: float = .0005, min_width: float = 0.,
                               fixed_targets: dict[int, float] | None = None,
                               min_train: int = 20, min_val: int = 5,
                               edge_bounds: tuple[np.ndarray, np.ndarray] | None = None) -> list[float | None]:
    """Choose targets by training/validation support, never consulting test."""
    values = np.asarray(bands)
    if min_train <= 0 or min_val <= 0 or margin < 0 or min_width < 0:
        raise ValueError("support thresholds must be positive and margins non-negative")
    lower, upper = sampled_edge_bounds(values, edge_bounds)
    targets: list[float | None] = []
    fixed_targets = fixed_targets or {}
    for pair in range(values.shape[-1] - 1):
        if pair + 1 in fixed_targets:
            targets.append(fixed_targets[pair + 1])
            continue
        events = []
        for i, membership in enumerate(split):
            if (membership not in ("train", "val")
                    or upper[i, pair] - lower[i, pair] < min_width
                    or upper[i, pair] - lower[i, pair] <= 2 * margin):
                continue
            column = 0 if membership == "train" else 1
            events.append((float(lower[i, pair] + margin), column, 1))
            events.append((float(upper[i, pair] - margin), column, -1))
        events.sort()
        active = [0, 0]
        best, selected = (-1., -1), None
        for i, (point, column, delta) in enumerate(events):
            active[column] += delta
            if i + 1 == len(events) or events[i + 1][0] <= point:
                continue
            score = (min(active[0] / min_train, active[1] / min_val), active[0] + active[1])
            if score > best:
                best, selected = score, (point + events[i + 1][0]) / 2
        targets.append(selected)
    return targets


def add_support_group_counts(support: list[dict], bands: np.ndarray, splits: np.ndarray,
                             targets: list[float], rows: list[dict], *, margin: float = .0005,
                             edge_bounds: tuple[np.ndarray, np.ndarray] | None = None) -> None:
    """Annotate seed neighborhoods separately from individual structure counts."""
    lower, upper = sampled_edge_bounds(bands, edge_bounds)
    for pair, row in enumerate(support):
        cover = ((lower[:, pair] + margin < targets[pair])
                 & (upper[:, pair] - margin > targets[pair])
                 & (upper[:, pair] > lower[:, pair]))
        for membership in ("train", "val"):
            groups = set()
            for index in np.flatnonzero(cover & (splits == membership)):
                item = rows[int(index)]
                groups.add(("seed", item["seed_index"]) if "seed_index" in item
                           else ("sample", item["sample_id"]))
            row[f"{membership}_seed_or_sample_groups"] = len(groups)


def add_dense_support_counts(support: list[dict], splits: np.ndarray, targets: list[float],
                             rows: list[dict], edge_bounds: tuple[np.ndarray, np.ndarray], *,
                             margin: float = .0005) -> None:
    """Expose how many supported structures have denser sampled-BZ edges."""
    lower, upper = edge_bounds
    dense = np.asarray([any(item.get("k_point_count", 0) >= 625
                            for item in row.get("dense_edge_source", [])) for row in rows])
    for pair, record in enumerate(support):
        cover = ((lower[:, pair] + margin < targets[pair])
                 & (upper[:, pair] - margin > targets[pair]) & dense)
        for membership in ("train", "val"):
            record[f"{membership}_dense_grid_structures"] = int(np.sum(cover & (splits == membership)))

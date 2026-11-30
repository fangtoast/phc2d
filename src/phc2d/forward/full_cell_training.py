"""Full-cell band training epochs and validation-window convergence decisions.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any, NamedTuple

import numpy as np


class EpochTrainingResult(NamedTuple):
    """Sample-weighted loss and counters for this epoch alone."""

    mean_loss: float
    samples_seen: int
    optimizer_steps: int


def train_full_cell_epoch(
    model: Any,
    loader: Any,
    optimizer: Any,
    *,
    predict_batch: Callable[[Any, Any], Any],
    loss_fn: Callable[[Any, Any], Any],
    device: Any,
    torch: Any,
    epoch: int,
    accumulation: int,
    require_finite_gradients: bool,
    max_batches: int | None,
) -> EpochTrainingResult:
    """Train on normalized bands and flush the final accumulation at the batch limit."""
    model.train()
    optimizer.zero_grad(set_to_none=True)
    loss_sum = 0.0
    sample_count = 0
    optimizer_steps = 0
    for batch_index, (inputs, targets) in enumerate(loader, start=1):
        inputs = inputs.to(device, non_blocking=True)
        targets = targets.to(device, non_blocking=True)
        prediction = predict_batch(model, inputs)
        loss = loss_fn(prediction, targets)
        if not bool(torch.isfinite(loss).item()):
            raise RuntimeError(f"non-finite training loss at epoch {epoch}, batch {batch_index}")
        (loss / accumulation).backward()
        if require_finite_gradients and any(
            parameter.grad is not None and not bool(torch.isfinite(parameter.grad).all().item())
            for parameter in model.parameters()
        ):
            raise RuntimeError(f"non-finite training gradient at epoch {epoch}, batch {batch_index}")

        reached_limit = max_batches is not None and batch_index >= int(max_batches)
        if batch_index % accumulation == 0 or batch_index == len(loader) or reached_limit:
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
            optimizer_steps += 1

        batch_size = int(inputs.shape[0])
        loss_sum += float(loss.detach().cpu()) * batch_size
        sample_count += batch_size
        if reached_limit:
            break

    return EpochTrainingResult(loss_sum / max(sample_count, 1), sample_count, optimizer_steps)


def epoch_100_continue_decision(
    history: Sequence[Mapping[str, Any]],
    *,
    threshold: float = 0.005,
) -> dict[str, Any]:
    """Apply the preregistered epoch-100 validation-improvement gate."""

    by_epoch = {int(row["epoch"]): float(row["val_bands_2_10_mre_pct"]) for row in history}
    required = set(range(81, 101))
    if not required.issubset(by_epoch):
        raise ValueError("epoch-100 continuation gate requires finite epochs 81 through 100")
    first = np.asarray([by_epoch[epoch] for epoch in range(81, 91)], dtype=np.float64)
    second = np.asarray([by_epoch[epoch] for epoch in range(91, 101)], dtype=np.float64)
    if not np.all(np.isfinite(first)) or not np.all(np.isfinite(second)):
        raise ValueError("epoch-100 continuation gate received non-finite validation values")
    mean_81_90 = float(np.mean(first))
    mean_91_100 = float(np.mean(second))
    if mean_81_90 <= 0.0:
        raise ValueError("epoch-100 continuation reference mean must be positive")
    relative_improvement = (mean_81_90 - mean_91_100) / mean_81_90
    return {
        "mean_epoch_81_90": mean_81_90,
        "mean_epoch_91_100": mean_91_100,
        "relative_improvement": relative_improvement,
        "threshold": float(threshold),
        "decision": "continue_to_max_200" if relative_improvement >= threshold else "stop_at_100",
    }


def terminal_convergence_record(
    history: Sequence[Mapping[str, Any]],
    *,
    metric: str = "val_bands_2_10_mre_pct",
    first_window: tuple[int, int] = (181, 190),
    second_window: tuple[int, int] = (191, 200),
    threshold: float = 0.005,
) -> dict[str, Any]:
    """Evaluate the fixed terminal-window relative-change convergence gate."""

    by_epoch = {int(row["epoch"]): float(row[metric]) for row in history}
    required = set(range(first_window[0], first_window[1] + 1)) | set(range(second_window[0], second_window[1] + 1))
    if not required.issubset(by_epoch):
        missing = sorted(required.difference(by_epoch))
        raise ValueError(f"convergence gate requires complete terminal windows; missing epochs: {missing}")
    first = np.asarray([by_epoch[epoch] for epoch in range(first_window[0], first_window[1] + 1)], dtype=np.float64)
    second = np.asarray([by_epoch[epoch] for epoch in range(second_window[0], second_window[1] + 1)], dtype=np.float64)
    if not np.isfinite(first).all() or not np.isfinite(second).all():
        raise ValueError("convergence gate received non-finite validation values")
    mean_first = float(np.mean(first))
    mean_second = float(np.mean(second))
    denominator = max(abs(mean_first), 1.0e-12)
    relative_change = abs(mean_second - mean_first) / denominator
    return {
        "metric": metric,
        "first_window": list(first_window),
        "second_window": list(second_window),
        "mean_first_window": mean_first,
        "mean_second_window": mean_second,
        "relative_change": relative_change,
        "threshold": float(threshold),
        "passed": bool(relative_change <= float(threshold)),
    }

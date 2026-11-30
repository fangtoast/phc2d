"""Training curves for full-cell inverse generators.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path
from typing import (
    Any,
    Mapping,
    Sequence,
)

import numpy as np


def plot_stage_a_history(run_dir: Path, history: Sequence[Mapping[str, Any]]) -> None:
    if not history:
        return
    import matplotlib.pyplot as plt

    epochs = np.asarray([int(row["epoch"]) for row in history], dtype=np.int64)
    figure, axes = plt.subplots(1, 2, figsize=(10.0, 4.0), constrained_layout=True)
    for split, style in (("train", "-"), ("val", "--")):
        axes[0].plot(
            epochs,
            [float(row[f"{split}_total_loss"]) for row in history],
            style,
            label=f"{split} total",
        )
        axes[1].plot(
            epochs,
            [float(row[f"{split}_raster_loss"]) for row in history],
            style,
            label=f"{split} raster",
        )
    best_rows = [row for row in history if str(row.get("is_best", "")).lower() == "true"]
    if best_rows:
        best = best_rows[-1]
        axes[0].scatter(
            [int(best["epoch"])],
            [float(best["val_total_loss"])],
            marker="*",
            s=80,
            label="best",
        )
    axes[0].set_title("Stage-A composite loss")
    axes[1].set_title("Decoded-raster loss")
    for axis in axes:
        axis.set_xlabel("epoch")
        axis.set_yscale("log")
        axis.grid(alpha=0.25)
        axis.legend()
    for suffix in ("png", "pdf"):
        figure.savefig(run_dir / "figures" / f"training_curve.{suffix}", dpi=180)
    plt.close(figure)

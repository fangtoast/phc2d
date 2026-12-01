"""Publish epoch history, learning curves and the deployed revision."""

from __future__ import annotations

import csv
import os
import subprocess
from pathlib import Path
from typing import Any, Mapping


def write_history(path: Path, rows: list[Mapping[str, Any]]) -> None:
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(str(key))
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def plot_history(
    run_dir: Path,
    history: list[Mapping[str, Any]],
    *,
    monitor_label: str = "validation",
    training_label: str = "training objective",
) -> None:
    import matplotlib.pyplot as plt

    epochs = [int(row["epoch"]) for row in history]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(
        epochs, [float(row["train_loss"]) for row in history], label=training_label
    )
    axes[0].plot(
        epochs,
        [float(row["val_loss"]) for row in history],
        label=f"{monitor_label} normalized MSE",
    )
    axes[0].set_yscale("log")
    axes[0].set_xlabel("epoch")
    axes[0].legend()
    axes[1].plot(epochs, [float(row["val_bands_2_10_mre_pct"]) for row in history])
    axes[1].set_xlabel("epoch")
    axes[1].set_ylabel(f"{monitor_label} bands 2-10 MRE (%)")
    fig.tight_layout()
    for suffix in ("png", "pdf"):
        fig.savefig(run_dir / "figures" / f"training_curve.{suffix}", dpi=180)
    plt.close(fig)


def git_commit() -> str | None:
    deployed = os.environ.get("PHC2D_DEPLOYED_GIT_COMMIT")
    if deployed:
        return deployed.strip()
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None

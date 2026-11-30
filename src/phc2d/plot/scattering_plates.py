"""Render previously computed scattering plates."""

from __future__ import annotations

import logging

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any
import numpy as np


def normalize_response_for_display(
    electric_energy: np.ndarray,
    far_radial_flux: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Normalize near and far response magnitudes independently for visualization."""

    near = np.asarray(electric_energy, dtype=np.float64)
    far = np.asarray(far_radial_flux, dtype=np.float64)
    if np.any(~np.isfinite(near)) or np.any(~np.isfinite(far)) or np.any(near < 0.0) or np.any(far < 0.0):
        raise ValueError("near/far response arrays must be finite and non-negative")
    near_max, far_max = float(np.max(near)), float(np.max(far))
    if near_max <= 0.0 or far_max <= 0.0:
        raise ValueError("near/far response arrays must contain positive values")
    return (near / near_max).astype(np.float32), (far / far_max).astype(np.float32)

def poynting_quiver_samples(
    x: np.ndarray,
    y: np.ndarray,
    sx: np.ndarray,
    sy: np.ndarray,
    *,
    target_count: int,
    relative_threshold: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Downsample and globally scale time-averaged Poynting vectors for arrows."""

    x_values, y_values = np.asarray(x), np.asarray(y)
    sx_values, sy_values = np.asarray(sx), np.asarray(sy)
    if sx_values.shape != (y_values.size, x_values.size) or sy_values.shape != sx_values.shape:
        raise ValueError("Poynting arrays must have shape [len(y), len(x)]")
    stride_x = max(1, int(np.ceil(x_values.size / int(target_count))))
    stride_y = max(1, int(np.ceil(y_values.size / int(target_count))))
    xs, ys = x_values[::stride_x], y_values[::stride_y]
    u, v = sx_values[::stride_y, ::stride_x], sy_values[::stride_y, ::stride_x]
    magnitude = np.hypot(u, v)
    maximum = float(np.max(magnitude))
    if not np.isfinite(maximum) or maximum <= 0.0:
        raise ValueError("Poynting field has no finite positive magnitude")
    mask = magnitude >= float(relative_threshold) * maximum
    u = np.where(mask, u / maximum, np.nan)
    v = np.where(mask, v / maximum, np.nan)
    grid_x, grid_y = np.meshgrid(xs, ys)
    return grid_x, grid_y, u, v

def _configure_matplotlib() -> Any:
    import matplotlib as mpl
    import matplotlib.pyplot as plt

    logging.getLogger("fontTools").setLevel(logging.WARNING)
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "font.size": 6.5,
            "axes.titlesize": 6.3,
            "axes.labelsize": 6.0,
            "xtick.labelsize": 5.3,
            "ytick.labelsize": 5.3,
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
        }
    )
    return plt

def _grid(count: int) -> tuple[int, int]:
    cols = min(4, max(1, int(np.ceil(np.sqrt(count)))))
    return int(np.ceil(count / cols)), cols

def _save(fig: Any, stem: Path, formats: Sequence[str], dpi: int) -> list[Path]:
    outputs: list[Path] = []
    for suffix in formats:
        path = stem.with_suffix(f".{suffix}")
        fig.savefig(path, facecolor="white", **({"dpi": int(dpi)} if suffix == "png" else {}))
        outputs.append(path)
    return outputs

def render_near_field(
    records: Sequence[Mapping[str, Any]],
    *,
    lane: str,
    figures_dir: Path,
    formats: Sequence[str],
    dpi: int,
    arrow_count: int,
    arrow_threshold: float,
) -> list[Path]:
    plt = _configure_matplotlib()
    rows, cols = _grid(len(records))
    fig, axes = plt.subplots(rows, cols, figsize=(183 / 25.4, 183 / 25.4), squeeze=False)
    image = None
    for position, ax in enumerate(axes.flat):
        if position >= len(records):
            ax.axis("off")
            continue
        row = records[position]
        result = row["result"]
        extent = (result.x[0], result.x[-1], result.y[0], result.y[-1])
        image = ax.imshow(row["near_normalized"], origin="lower", extent=extent, cmap="magma", vmin=0.0, vmax=1.0)
        ax.contour(result.x, result.y, result.epsilon, levels=[0.5 * (1.0 + 8.9)], colors="#7FDBFF", linewidths=0.35, alpha=0.75)
        qx, qy, qu, qv = poynting_quiver_samples(
            result.x,
            result.y,
            result.poynting_x,
            result.poynting_y,
            target_count=arrow_count,
            relative_threshold=arrow_threshold,
        )
        ax.quiver(qx, qy, qu, qv, color="white", pivot="mid", angles="xy", scale_units="xy", scale=1.9, width=0.004)
        ax.annotate(
            r"$k_{inc}$",
            xy=(0.20, 0.91),
            xytext=(0.04, 0.91),
            xycoords="axes fraction",
            arrowprops={"arrowstyle": "->", "color": "#00d4ff", "lw": 1.0},
            color="#00d4ff",
            fontsize=5.2,
            va="center",
        )
        ax.set_title(f"{row['sample_label']} · f={result.frequency:.3f} · {row['gap'].status.replace('_', ' ')}")
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
    if image is not None:
        cax = fig.add_axes([0.925, 0.25, 0.016, 0.50])
        colorbar = fig.colorbar(image, cax=cax)
        colorbar.set_label(r"Normalized electric energy $\varepsilon|E|^2$")
    fig.suptitle(
        f"{lane.replace('_', ' ')} · Meep driven near field with time-averaged Poynting arrows",
        fontsize=8,
        fontweight="bold",
    )
    fig.subplots_adjust(left=0.03, right=0.90, bottom=0.03, top=0.93, wspace=0.10, hspace=0.18)
    paths = _save(fig, figures_dir / f"{lane}_meep_near_field", formats, dpi)
    plt.close(fig)
    return paths

def render_far_field(
    records: Sequence[Mapping[str, Any]], *, lane: str, figures_dir: Path, formats: Sequence[str], dpi: int
) -> list[Path]:
    plt = _configure_matplotlib()
    rows, cols = _grid(len(records))
    fig, axes = plt.subplots(rows, cols, figsize=(183 / 25.4, 220 / 25.4), subplot_kw={"projection": "polar"}, squeeze=False)
    for position, ax in enumerate(axes.flat):
        if position >= len(records):
            ax.axis("off")
            continue
        row = records[position]
        result = row["result"]
        angles = np.r_[result.far_angles_rad, result.far_angles_rad[0] + 2.0 * np.pi]
        radial = np.r_[row["far_normalized"], row["far_normalized"][0]]
        ax.plot(angles, radial, color="#225ea8", linewidth=0.9)
        ax.fill(angles, radial, color="#9ecae1", alpha=0.45)
        ax.set_theta_zero_location("E")
        ax.set_theta_direction(1)
        ax.set_rlim(0.0, 1.0)
        ax.set_rticks([0.5, 1.0])
        ax.set_thetagrids([0, 90, 180, 270], labels=["+x", "+y", "−x", "−y"])
        ax.tick_params(labelsize=5.0)
        ax.set_title(f"{row['sample_label']} · f={result.frequency:.3f}", pad=8)
    fig.suptitle(
        f"{lane.replace('_', ' ')} · normalized angular far-field radial Poynting flux",
        fontsize=8,
        fontweight="bold",
        y=0.985,
    )
    fig.subplots_adjust(left=0.04, right=0.98, bottom=0.035, top=0.91, wspace=0.55, hspace=0.62)
    paths = _save(fig, figures_dir / f"{lane}_meep_far_field", formats, dpi)
    plt.close(fig)
    return paths

def render_integrated_response(
    records: Sequence[Mapping[str, Any]],
    *,
    figures_dir: Path,
    formats: Sequence[str],
    dpi: int,
    arrow_count: int,
    arrow_threshold: float,
) -> list[Path]:
    """Place both material lanes and both response views in one comparison plate."""

    plt = _configure_matplotlib()
    by_lane = {lane: [row for row in records if row["lane"] == lane] for lane in ("graded_medium", "binary_air_holes")}
    graded, binary = by_lane["graded_medium"], by_lane["binary_air_holes"]
    if len(graded) != len(binary) or any(g["sample_label"] != b["sample_label"] for g, b in zip(graded, binary)):
        raise ValueError("integrated response figure requires aligned sample labels across both lanes")
    sample_rows = int(np.ceil(len(graded) / 2))
    fig = plt.figure(figsize=(366 / 25.4, 366 / 25.4))
    grid = fig.add_gridspec(sample_rows, 8, wspace=0.42, hspace=0.34)
    for index, (graded_row, binary_row) in enumerate(zip(graded, binary)):
        row_index, column_group = divmod(index, 2)
        for panel_offset, (record, view, lane_short) in enumerate(
            (
                (graded_row, "near", "G"),
                (graded_row, "far", "G"),
                (binary_row, "near", "B"),
                (binary_row, "far", "B"),
            )
        ):
            column_index = 4 * column_group + panel_offset
            result = record["result"]
            if view == "near":
                ax = fig.add_subplot(grid[row_index, column_index])
                extent = (result.x[0], result.x[-1], result.y[0], result.y[-1])
                ax.imshow(record["near_normalized"], origin="lower", extent=extent, cmap="magma", vmin=0.0, vmax=1.0)
                ax.contour(result.x, result.y, result.epsilon, levels=[0.5 * (1.0 + 8.9)], colors="#7FDBFF", linewidths=0.30, alpha=0.75)
                qx, qy, qu, qv = poynting_quiver_samples(
                    result.x,
                    result.y,
                    result.poynting_x,
                    result.poynting_y,
                    target_count=max(5, arrow_count - 3),
                    relative_threshold=arrow_threshold,
                )
                ax.quiver(qx, qy, qu, qv, color="white", pivot="mid", angles="xy", scale_units="xy", scale=1.9, width=0.006)
                ax.annotate("", xy=(0.20, 0.91), xytext=(0.04, 0.91), xycoords="axes fraction", arrowprops={"arrowstyle": "->", "color": "#00d4ff", "lw": 0.8})
                ax.set_aspect("equal")
                ax.set_xticks([])
                ax.set_yticks([])
            else:
                ax = fig.add_subplot(grid[row_index, column_index], projection="polar")
                angles = np.r_[result.far_angles_rad, result.far_angles_rad[0] + 2.0 * np.pi]
                radial = np.r_[record["far_normalized"], record["far_normalized"][0]]
                ax.plot(angles, radial, color="#225ea8", linewidth=0.75)
                ax.fill(angles, radial, color="#9ecae1", alpha=0.45)
                ax.set_theta_zero_location("E")
                ax.set_theta_direction(1)
                ax.set_rlim(0.0, 1.0)
                ax.set_rticks([1.0])
                ax.set_thetagrids([0, 90, 180, 270], labels=["+x", "+y", "−x", "−y"])
                ax.tick_params(labelsize=4.0, pad=1)
            ax.set_title(f"{record['sample_label']} {lane_short}-{view} · f={result.frequency:.3f}", fontsize=5.0, pad=4)
    fig.suptitle(
        "Meep finite-array responses · G=graded · B=binary · near: energy + Poynting arrows · far: radial flux",
        fontsize=8,
        fontweight="bold",
        y=0.995,
    )
    fig.subplots_adjust(left=0.018, right=0.99, bottom=0.018, top=0.95)
    paths = _save(fig, figures_dir / "full_cell_dual_lane_meep_response_overview", formats, dpi)
    plt.close(fig)
    return paths

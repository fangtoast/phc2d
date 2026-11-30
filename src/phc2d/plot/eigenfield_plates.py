"""Render previously computed eigenfield plates."""

from __future__ import annotations

import logging
import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.data.field_eigen import canonicalize_eigenfields


def _figure_grid(count: int) -> tuple[int, int]:
    square = int(math.isqrt(count))
    if square * square == count:
        return square, square
    cols = min(4, max(1, int(math.ceil(math.sqrt(count)))))
    return int(math.ceil(count / cols)), cols

def _save_figure(fig: Any, stem: Path, formats: Sequence[str], dpi: int) -> list[Path]:
    paths: list[Path] = []
    for suffix in formats:
        path = stem.with_suffix(f".{suffix}")
        kwargs = {"dpi": int(dpi)} if suffix == "png" else {}
        # Preserve the configured physical canvas size. ``bbox_inches="tight"``
        # would trim each plate by a different amount and break the frozen
        # 183 mm double-column-width contract.
        fig.savefig(path, facecolor="white", **kwargs)
        paths.append(path)
    return paths

def _configure_matplotlib() -> Any:
    import matplotlib as mpl
    import matplotlib.pyplot as plt

    logging.getLogger("fontTools").setLevel(logging.WARNING)

    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "font.size": 6.5,
            "axes.titlesize": 6.5,
            "axes.labelsize": 6.2,
            "xtick.labelsize": 5.5,
            "ytick.labelsize": 5.5,
            "axes.linewidth": 0.65,
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "legend.frameon": False,
        }
    )
    return plt

def _medium_colormap() -> Any:
    """Map air to white and increasing permittivity to progressively darker blue."""

    import matplotlib as mpl

    return mpl.colors.LinearSegmentedColormap.from_list(
        "air_white_material_blue",
        ["#ffffff", "#deebf7", "#9ecae1", "#4292c6", "#084594"],
    )

def render_medium_plate(
    records: Sequence[Mapping[str, Any]], *, lane: str, figures_dir: Path, formats: Sequence[str], dpi: int
) -> list[Path]:
    plt = _configure_matplotlib()
    rows, cols = _figure_grid(len(records))
    fig, axes = plt.subplots(rows, cols, figsize=(183 / 25.4, 183 / 25.4), squeeze=False)
    image = None
    for pos, ax in enumerate(axes.flat):
        if pos >= len(records):
            ax.axis("off")
            continue
        row = records[pos]
        image = ax.imshow(
            row["epsilon_128"],
            origin="lower",
            cmap=_medium_colormap(),
            vmin=1.0,
            vmax=8.9,
            interpolation="nearest",
        )
        short_stratum = str(row["stratum"]).replace("graded_", "").replace("polar_", "").replace("_", " ")
        ax.set_title(f"{row['sample_label']} · {short_stratum}", fontsize=5.7, pad=2.0)
        ax.set_xticks([])
        ax.set_yticks([])
    if image is not None:
        colorbar_ax = fig.add_axes([0.925, 0.25, 0.016, 0.50])
        colorbar = fig.colorbar(image, cax=colorbar_ax)
        colorbar.set_label(r"Relative permittivity $\varepsilon_r$")
    fig.suptitle(f"{lane.replace('_', ' ')} · test-split dielectric maps (n={len(records)})", fontsize=8, fontweight="bold")
    fig.subplots_adjust(left=0.03, right=0.90, bottom=0.03, top=0.94, wspace=0.10, hspace=0.17)
    paths = _save_figure(fig, figures_dir / f"{lane}_medium_4x4", formats, dpi)
    plt.close(fig)
    return paths

def render_band_plate(
    records: Sequence[Mapping[str, Any]],
    *,
    lane: str,
    path_indices: np.ndarray,
    ticks: Sequence[int],
    tick_labels: Sequence[str],
    frequency_limits: tuple[float, float],
    figures_dir: Path,
    formats: Sequence[str],
    dpi: int,
) -> list[Path]:
    plt = _configure_matplotlib()
    rows, cols = _figure_grid(len(records))
    fig, axes = plt.subplots(rows, cols, figsize=(183 / 25.4, 155 / 25.4), squeeze=False, sharex=True, sharey=True)
    n_bands = int(np.asarray(records[0]["Wh"]).shape[1])
    colors = plt.cm.Blues(np.linspace(0.35, 0.95, n_bands))
    x = np.arange(len(path_indices))
    for pos, ax in enumerate(axes.flat):
        if pos >= len(records):
            ax.axis("off")
            continue
        row = records[pos]
        path_bands = np.asarray(row["Wh"])[path_indices]
        for band_index in range(path_bands.shape[1]):
            ax.plot(x, path_bands[:, band_index], color=colors[band_index], linewidth=0.65)
        ax.axhline(float(row["gap_edge"].frequency), color="#a23b72", linewidth=0.65, linestyle=(0, (2, 1)))
        ax.set_title(
            f"{row['sample_label']} · b{row['gap_edge'].upper_band_one_based} edge · "
            f"Δ={row['gap_edge'].gap:.3f}"
        )
        ax.set_xticks(ticks, tick_labels)
        ax.set_xlim(0, len(path_indices) - 1)
        ax.set_ylim(*frequency_limits)
        ax.grid(axis="x", color="#d9d9d9", linewidth=0.4)
        if pos % cols == 0:
            ax.set_ylabel(r"Frequency $a/\lambda$")
    fig.suptitle(
        f"{lane.replace('_', ' ')} · sampled TE bands "
        r"$\Gamma$–$X_9$–$M_9$–$\Gamma$ "
        r"($X_9$=(4/9,0), $M_9$=(4/9,4/9); no interpolation)",
        fontsize=8,
        fontweight="bold",
    )
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.07, top=0.92, wspace=0.12, hspace=0.30)
    paths = _save_figure(fig, figures_dir / f"{lane}_bands_4x4", formats, dpi)
    plt.close(fig)
    return paths

def render_field_plate(
    records: Sequence[Mapping[str, Any]], *, lane: str, figures_dir: Path, formats: Sequence[str], dpi: int
) -> list[Path]:
    plt = _configure_matplotlib()
    rows, cols = _figure_grid(len(records))
    fig, axes = plt.subplots(rows, cols, figsize=(183 / 25.4, 183 / 25.4), squeeze=False)
    image = None
    for pos, ax in enumerate(axes.flat):
        if pos >= len(records):
            ax.axis("off")
            continue
        row = records[pos]
        image = ax.imshow(row["energy"], origin="lower", cmap="magma", vmin=0.0, vmax=1.0, interpolation="nearest")
        kx_index, ky_index = (int(round(9.0 * float(value))) for value in row["k_point"])
        gap = row["gap_edge"]
        tag = "gap" if gap.status == "complete_gap" else "pseudo"
        ax.set_title(
            f"{row['sample_label']} · b{gap.upper_band_one_based} · {tag}\n"
            f"k=({kx_index},{ky_index})/9",
            fontsize=5.0,
            pad=2.0,
        )
        ax.set_xticks([])
        ax.set_yticks([])
    if image is not None:
        colorbar_ax = fig.add_axes([0.925, 0.25, 0.016, 0.50])
        colorbar = fig.colorbar(image, cax=colorbar_ax)
        colorbar.set_label(r"Normalized electric energy $\varepsilon|E|^2 / \max$")
    fig.suptitle(
        f"{lane.replace('_', ' ')} · real-MPB upper-gap-edge TE eigenfields (n={len(records)})",
        fontsize=8,
        fontweight="bold",
    )
    fig.text(0.5, 0.012, "Each panel is normalized independently; color does not encode absolute cross-sample field strength.", ha="center", fontsize=5.5)
    fig.subplots_adjust(left=0.03, right=0.90, bottom=0.04, top=0.93, wspace=0.10, hspace=0.24)
    paths = _save_figure(fig, figures_dir / f"{lane}_near_field_4x4", formats, dpi)
    plt.close(fig)
    return paths

def render_integrated_overview(
    records: Sequence[Mapping[str, Any]],
    *,
    lanes: Sequence[str],
    path_indices: np.ndarray,
    ticks: Sequence[int],
    tick_labels: Sequence[str],
    frequency_limits: tuple[float, float],
    figures_dir: Path,
    formats: Sequence[str],
    dpi: int,
    width_mm: float,
    height_mm: float,
) -> list[Path]:
    """Render all six 4x4 plates as one large, traceable overview figure."""

    if len(lanes) != 2:
        raise ValueError("the integrated overview requires exactly two dataset lanes")
    plt = _configure_matplotlib()
    fig = plt.figure(figsize=(float(width_mm) / 25.4, float(height_mm) / 25.4), facecolor="white")
    subfigures = fig.subfigures(3, 2, height_ratios=(183, 155, 183), wspace=0.025, hspace=0.025)
    medium_cmap = _medium_colormap()

    for column, lane in enumerate(lanes):
        lane_records = [row for row in records if row["lane"] == lane]
        rows, cols = _figure_grid(len(lane_records))

        medium_subfigure = subfigures[0, column]
        medium_axes = medium_subfigure.subplots(rows, cols, squeeze=False)
        medium_image = None
        for position, ax in enumerate(medium_axes.flat):
            if position >= len(lane_records):
                ax.axis("off")
                continue
            row = lane_records[position]
            medium_image = ax.imshow(
                row["epsilon_128"],
                origin="lower",
                cmap=medium_cmap,
                vmin=1.0,
                vmax=8.9,
                interpolation="nearest",
            )
            short_stratum = str(row["stratum"]).replace("graded_", "").replace("polar_", "").replace("_", " ")
            ax.set_title(f"{row['sample_label']} · {short_stratum}", fontsize=5.0, pad=1.5)
            ax.set_xticks([])
            ax.set_yticks([])
        if medium_image is not None:
            colorbar = medium_subfigure.colorbar(
                medium_image,
                ax=medium_axes.ravel().tolist(),
                fraction=0.022,
                pad=0.018,
                aspect=35,
            )
            colorbar.set_label(r"Relative permittivity $\varepsilon_r$", fontsize=5.5)
        medium_subfigure.suptitle(
            f"{'a' if column == 0 else 'b'}  {lane.replace('_', ' ')} dielectric maps",
            fontsize=8,
            fontweight="bold",
            x=0.02,
            ha="left",
        )
        medium_subfigure.subplots_adjust(left=0.025, right=0.91, bottom=0.025, top=0.92, wspace=0.10, hspace=0.17)

        band_subfigure = subfigures[1, column]
        band_axes = band_subfigure.subplots(rows, cols, squeeze=False, sharex=True, sharey=True)
        n_bands = int(np.asarray(lane_records[0]["Wh"]).shape[1])
        colors = plt.cm.Blues(np.linspace(0.35, 0.95, n_bands))
        x = np.arange(len(path_indices))
        for position, ax in enumerate(band_axes.flat):
            if position >= len(lane_records):
                ax.axis("off")
                continue
            row = lane_records[position]
            path_bands = np.asarray(row["Wh"])[path_indices]
            for band_index in range(path_bands.shape[1]):
                ax.plot(x, path_bands[:, band_index], color=colors[band_index], linewidth=0.55)
            ax.axhline(float(row["gap_edge"].frequency), color="#a23b72", linewidth=0.6, linestyle=(0, (2, 1)))
            ax.set_title(
                f"{row['sample_label']} · b{row['gap_edge'].upper_band_one_based} · "
                f"Δ={row['gap_edge'].gap:.3f}",
                fontsize=5.0,
                pad=1.5,
            )
            ax.set_xticks(ticks, tick_labels)
            ax.set_xlim(0, len(path_indices) - 1)
            ax.set_ylim(*frequency_limits)
            ax.grid(axis="x", color="#d9d9d9", linewidth=0.35)
            if position % cols == 0:
                ax.set_ylabel(r"Frequency $a/\lambda$", fontsize=5.0)
        band_subfigure.suptitle(
            f"{'c' if column == 0 else 'd'}  {lane.replace('_', ' ')} sampled TE bands",
            fontsize=8,
            fontweight="bold",
            x=0.02,
            ha="left",
        )
        band_subfigure.subplots_adjust(left=0.07, right=0.985, bottom=0.07, top=0.90, wspace=0.12, hspace=0.30)

        field_subfigure = subfigures[2, column]
        field_axes = field_subfigure.subplots(rows, cols, squeeze=False)
        field_image = None
        for position, ax in enumerate(field_axes.flat):
            if position >= len(lane_records):
                ax.axis("off")
                continue
            row = lane_records[position]
            field_image = ax.imshow(
                row["energy"],
                origin="lower",
                cmap="magma",
                vmin=0.0,
                vmax=1.0,
                interpolation="nearest",
            )
            gap = row["gap_edge"]
            tag = "gap" if gap.status == "complete_gap" else "pseudo"
            kx_index, ky_index = (int(round(9.0 * float(value))) for value in row["k_point"])
            ax.set_title(
                f"{row['sample_label']} · b{gap.upper_band_one_based} · {tag}\n"
                f"k=({kx_index},{ky_index})/9",
                fontsize=4.7,
                pad=1.5,
            )
            ax.set_xticks([])
            ax.set_yticks([])
        if field_image is not None:
            colorbar = field_subfigure.colorbar(
                field_image,
                ax=field_axes.ravel().tolist(),
                fraction=0.022,
                pad=0.018,
                aspect=35,
            )
            colorbar.set_label(r"Normalized $\varepsilon|E|^2 / \max$", fontsize=5.5)
        field_subfigure.suptitle(
            f"{'e' if column == 0 else 'f'}  {lane.replace('_', ' ')} upper-gap-edge TE eigenfields",
            fontsize=8,
            fontweight="bold",
            x=0.02,
            ha="left",
        )
        field_subfigure.subplots_adjust(left=0.025, right=0.91, bottom=0.045, top=0.90, wspace=0.10, hspace=0.24)
        field_subfigure.text(
            0.47,
            0.012,
            "Per-sample normalization; colors do not compare absolute field strength.",
            ha="center",
            fontsize=5.0,
        )

    paths = _save_figure(fig, figures_dir / "full_cell_dual_lane_overview", formats, dpi)
    plt.close(fig)
    return paths


def sampled_gxm_path(k_grid_index: np.ndarray) -> tuple[np.ndarray, tuple[int, ...], tuple[str, ...]]:
    """Return the exact 13-point Gamma-X9-M9-Gamma path from a square 9x9 grid."""

    indices = np.asarray(k_grid_index, dtype=np.int64)
    if indices.ndim != 2 or indices.shape[1] != 2:
        raise ValueError("k_grid_index must have shape [n_k_points, 2]")
    lookup = {tuple(int(value) for value in row): pos for pos, row in enumerate(indices)}
    edge = max(value[0] for value in lookup)
    if edge != 4 or min(value[0] for value in lookup) != -4:
        raise ValueError("sampled Gamma-X9-M9-Gamma path requires the frozen 9x9 full-BZ index grid")
    targets = (
        [(value, 0) for value in range(0, edge + 1)]
        + [(edge, value) for value in range(1, edge + 1)]
        + [(value, value) for value in range(edge - 1, -1, -1)]
    )
    try:
        path = np.asarray([lookup[target] for target in targets], dtype=np.int64)
    except KeyError as exc:
        raise ValueError(f"full-BZ grid is missing sampled path coordinate {exc.args[0]}") from exc
    return path, (0, edge, 2 * edge, 3 * edge), (r"$\Gamma$", r"$X_9$", r"$M_9$", r"$\Gamma$")


def normalized_electric_energy_density(
    efield: np.ndarray,
    hfield: np.ndarray,
    *,
    epsilon: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict[str, Any]]:
    """Return canonical E/H fields and per-sample-normalized epsilon times |E| squared."""

    e_normalized, h_normalized, normalization = canonicalize_eigenfields(
        efield,
        hfield,
        epsilon=np.asarray(epsilon, dtype=np.float64),
        domain_extent=(1.0, 1.0),
    )
    nx, ny = int(e_normalized.shape[0]), int(e_normalized.shape[1])
    eps = np.asarray(epsilon, dtype=np.float64)
    if nx % eps.shape[0] or ny % eps.shape[1]:
        raise ValueError(f"epsilon grid {eps.shape} cannot be lifted to field grid {(nx, ny)}")
    eps_field = np.repeat(np.repeat(eps, nx // eps.shape[0], axis=0), ny // eps.shape[1], axis=1)
    axes = tuple(range(2, e_normalized.ndim))
    magnitude = np.sum(np.abs(e_normalized) ** 2, axis=axes) if axes else np.abs(e_normalized) ** 2
    energy = eps_field * np.asarray(magnitude, dtype=np.float64)
    maximum = float(np.max(energy))
    if not np.isfinite(maximum) or maximum <= 0.0 or np.any(~np.isfinite(energy)):
        raise ValueError("electric energy density is zero or non-finite")
    normalized = (energy / maximum).astype(np.float32)
    return e_normalized, h_normalized, normalized, {
        **normalization,
        "visual_quantity": "epsilon_times_sum_abs_E_components_squared",
        "visual_normalization": "per_sample_max_equals_one",
        "energy_density_max_before_visual_normalization": maximum,
    }


def render_eigenfield_gallery(
    all_records: Sequence[Mapping[str, Any]],
    *,
    lanes: Sequence[str],
    path_indices: np.ndarray,
    path_ticks: Sequence[int],
    path_labels: Sequence[str],
    figures_dir: Path,
    output_cfg: Mapping[str, Any],
) -> list[Path]:
    """Render each lane on a shared frequency scale, followed by the integrated overview."""

    formats = [str(item) for item in output_cfg["formats"]]
    dpi = int(output_cfg["dpi"])
    figure_paths: list[Path] = []
    global_frequency_min = min(float(np.min(row["Wh"])) for row in all_records)
    global_frequency_max = max(float(np.max(row["Wh"])) for row in all_records)
    padding = 0.02 * max(global_frequency_max - global_frequency_min, 1.0e-3)
    for lane in lanes:
        lane_records = [row for row in all_records if row["lane"] == lane]
        figure_paths.extend(
            render_medium_plate(lane_records, lane=lane, figures_dir=figures_dir, formats=formats, dpi=dpi)
        )
        figure_paths.extend(
            render_band_plate(
                lane_records,
                lane=lane,
                path_indices=path_indices,
                ticks=path_ticks,
                tick_labels=path_labels,
                frequency_limits=(global_frequency_min - padding, global_frequency_max + padding),
                figures_dir=figures_dir,
                formats=formats,
                dpi=dpi,
            )
        )
        figure_paths.extend(
            render_field_plate(lane_records, lane=lane, figures_dir=figures_dir, formats=formats, dpi=dpi)
        )
    figure_paths.extend(
        render_integrated_overview(
            all_records,
            lanes=lanes,
            path_indices=path_indices,
            ticks=path_ticks,
            tick_labels=path_labels,
            frequency_limits=(global_frequency_min - padding, global_frequency_max + padding),
            figures_dir=figures_dir,
            formats=formats,
            dpi=dpi,
            width_mm=float(output_cfg.get("integrated_width_mm", 366.0)),
            height_mm=float(output_cfg.get("integrated_height_mm", 521.0)),
        )
    )
    return figure_paths

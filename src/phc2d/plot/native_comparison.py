"""Render native-domain model comparisons from their curated CSV files.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path


_DISPLAY_NAMES = {
    "ResMLP-Wide": "ResMLP-\nWide", "Lifted CNN": "Lifted\nCNN",
    "MLP-Mixer": "MLP-\nMixer", "Gated ResMLP": "Gated\nResMLP",
    "TFNO-style v3": "TFNO-\nstyle", "Global–Local": "Global–\nLocal",
}
_NETWORK_MODELS = {"MLP", "ResMLP-Wide", "Lifted CNN", "MLP-Mixer", "Gated ResMLP", "ConvNeXt"}
_DOMAIN_COLORS = {
    "K5": ("#aeb5e8", "#4255c8"),
    "K20": ("#b5f2a5", "#4aa33b"),
    "F50": ("#e9a5a0", "#c83c32"),
}
_HIGHLIGHT = ("#f01828", "#8e0b16")
_STYLE = {
    "font.family": ["Times New Roman", "SimSun"], "font.weight": "bold",
    "axes.labelweight": "bold", "axes.titleweight": "bold",
    "xtick.labelsize": 28, "ytick.labelsize": 32, "legend.fontsize": 27, "axes.labelsize": 32,
}


def _bars(axis, positions, values, width, colors, star_offset=None):
    """Label each bar and highlight the final Global–Local model in the source table."""
    for index, (position, value) in enumerate(zip(positions, values)):
        last = index == len(values) - 1
        fill, edge = _HIGHLIGHT if last else colors
        axis.bar(position, value, width, color=fill, edgecolor=edge, linewidth=1.2, zorder=3)
        label_y = value + (0.10 if value < 0.15 else 0.06)
        label = f"{value:.2f}" if value >= 1 else f"{value:.3f}"
        axis.text(position, label_y, label, ha="center", va="bottom", fontsize=28,
                  fontweight="bold", color=_HIGHLIGHT[0] if last else "#32156e", zorder=4)
        if last and star_offset is not None:
            axis.plot(position, label_y + star_offset, marker="*", color=_HIGHLIGHT[0],
                      markersize=16, markeredgecolor=_HIGHLIGHT[1], markeredgewidth=1.5,
                      zorder=5, clip_on=False)


def _panels(fig, rows, network_end):
    import numpy as np
    from matplotlib.patches import Rectangle

    positions = np.arange(len(rows)) * 1.12
    labels = [_DISPLAY_NAMES.get(row["model"], row["model"]) for row in rows]
    grouped = fig.add_axes([0.04, 0.22, 0.59, 0.68])
    mean = fig.add_axes([0.69, 0.22, 0.27, 0.68])

    for axis in (grouped, mean):
        half_step = (positions[1] - positions[0]) / 2
        split = positions[network_end] + half_step + 0.15
        axis.axvspan(positions[0] - half_step - 0.15, split, color="#e8f0fe", alpha=0.55, zorder=0)
        axis.axvspan(split, positions[-1] + half_step + 0.15, color="#fef3e2", alpha=0.55, zorder=0)
        axis.yaxis.grid(True, color="#d0d7e2", linewidth=0.8, zorder=0)
        axis.set_axisbelow(True)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)

    width, gap = 0.22, 0.04
    offset = -(3 * width + 2 * gap) / 2 + width / 2
    handles = []
    for metric, colors in _DOMAIN_COLORS.items():
        values = [float(row[metric]) for row in rows]
        _bars(grouped, positions + offset, values, width, colors, 0.10 if metric == "F50" else None)
        handles.append(Rectangle((0, 0), 1, 1, fc=colors[0], ec=colors[1], label=metric))
        offset = offset + width + gap
    grouped.set_xticks(positions)
    grouped.set_xticklabels(labels, rotation=0, ha="center", fontsize=28, linespacing=0.95)
    grouped.set_ylabel("Bands 2–10 MRE (%)", fontsize=16, fontweight="bold")
    grouped.legend(handles=handles, loc="upper right", fontsize=27, frameon=False, ncol=3)

    _bars(mean, positions, [float(row["mean"]) for row in rows], 0.62, ("#7254c4", "#4b2e91"), 0.12)
    mean.set_xticks(positions)
    mean.set_xticklabels(labels, rotation=28, ha="right", fontsize=26, linespacing=0.95)
    mean.set_ylabel("Mean MRE (%)", fontsize=16, fontweight="bold")


def render_native_comparison(
    csv_path: str | Path, output_stem: str | Path, *, archived_layout: bool = False
) -> list[Path]:
    """Render the curated CSV as PNG, SVG and PDF; archived_layout reproduces the old _regen exports."""
    import matplotlib
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    with Path(csv_path).open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))

    # The archived scripts placed ConvNeXt on the operator side of the divider.
    network_models = _NETWORK_MODELS - {"ConvNeXt"} if archived_layout else _NETWORK_MODELS
    network_end = sum(row["model"] in network_models for row in rows) - 1
    vector_style = {"svg.fonttype": "path", "pdf.fonttype": 3} if archived_layout else {
        "svg.fonttype": "none", "pdf.fonttype": 42,
    }
    output = Path(output_stem)
    output.parent.mkdir(parents=True, exist_ok=True)
    paths = [output.with_suffix("." + extension) for extension in ("png", "svg", "pdf")]
    with matplotlib.rc_context({**_STYLE, **vector_style}):
        fig = Figure(figsize=(40, 12.70))
        FigureCanvasAgg(fig)
        _panels(fig, rows, network_end)
        for path in paths:
            fig.savefig(path, dpi=200 if path.suffix == ".png" else None, bbox_inches="tight")
    return paths


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Render the curated native-domain model comparisons.")
    parser.add_argument("csv", type=Path, nargs="+", help="Source CSV with model, K5, K20, F50 and mean columns.")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--archived-layout", action="store_true", help="Reproduce the historical _regen exports.")
    args = parser.parse_args(argv)
    for source in args.csv:
        name = source.stem.removesuffix("_source")
        if args.archived_layout:
            name += "_regen"
        for path in render_native_comparison(source, args.output_dir / name, archived_layout=args.archived_layout):
            print(path)


if __name__ == "__main__":
    main()

"""Create traceable generated-cell MPB figures and compact reports.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.k_path import build_square_gxm_reduced_spec, generate_k_points_from_spec
from phc2d.replay.generated_masks import _dataset_hash, _freeze_identity, solve_mask_stage


def summarize_labels(labels_path: Path, output: Path) -> dict:
    """Summarize all successful and failed physical labels by geometry family."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    identity = {"schema": "inv_gen_label_summary_v1", "labels_sha256": _dataset_hash(labels_path)}
    _freeze_identity(output, identity)
    rows = json.loads(labels_path.read_text(encoding="utf-8"))
    families: dict[str, dict] = {}
    for family in sorted({row["family_id"] for row in rows}):
        group = [row for row in rows if row["family_id"] == family]
        computed = [row for row in group if row.get("status") == "computed" and "gap" in row]
        margins = [float(row["gap"]["target_margin"]) for row in computed]
        widths = [float(row["gap"]["signed_width"]) for row in computed]
        families[family] = {"registered": len(group), "computed": len(computed),
                            "failed": len(group) - len(computed),
                            "positive_gap": sum(row["gap"]["signed_width"] > 0 for row in computed),
                            "target_hit": sum(bool(row["gap"]["sampled_target_hit"]) for row in computed),
                            "gap_width_quantiles": np.quantile(widths, [.05, .5, .95]).tolist() if widths else [],
                            "target_margin_quantiles": np.quantile(margins, [.05, .5, .95]).tolist() if margins else []}
    fig, axis = plt.subplots(figsize=(7, 4))
    names = list(families)
    positions = np.arange(len(names))
    axis.bar(positions - .2, [families[name]["positive_gap"] for name in names], .4, label="Positive gap")
    axis.bar(positions + .2, [families[name]["target_hit"] for name in names], .4, label="Target hit")
    axis.set_xticks(positions, names, rotation=15, ha="right")
    axis.set_ylabel("Cases")
    axis.set_title("81-point MPB labels")
    axis.legend()
    fig.tight_layout()
    fig.savefig(output / "family_gap_counts.png", dpi=160)
    plt.close(fig)
    summary = {"sources": identity, "families": families, "evidence": "sampled_81_point_bz"}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def render_report(mask_path: Path, refinement_dir: Path, output: Path, *,
                  selection_path: Path | None = None, scores_path: Path | None = None) -> dict:
    """Render a real-MPB path spectrum and sampled-BZ convergence for a locked mask."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    mask = np.load(mask_path, allow_pickle=False)
    refinement_path = refinement_dir / "refinement.json"
    refinement = json.loads(refinement_path.read_text(encoding="utf-8"))
    identity = {"schema": "inv_gen_physics_report_v1", "mask_sha256": _dataset_hash(mask_path),
                "refinement_sha256": _dataset_hash(refinement_path),
                "selection_sha256": _dataset_hash(selection_path) if selection_path else None,
                "scores_sha256": _dataset_hash(scores_path) if scores_path else None}
    _freeze_identity(output, identity)
    spec = build_square_gxm_reduced_spec(n_total=31)
    points = generate_k_points_from_spec(spec)
    bands, path_meta = solve_mask_stage(mask, points, output / "path_31", resolution=64,
                                        stage="path_31")
    fig, axis = plt.subplots(figsize=(3.5, 3.5))
    axis.imshow(mask, cmap="gray", vmin=0, vmax=1, origin="lower")
    axis.set_title("Binary material weight")
    axis.set_axis_off()
    fig.tight_layout()
    fig.savefig(output / "unit_cell.png", dpi=160)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(6.5, 4))
    for band in range(bands.shape[1]):
        axis.plot(spec.path_s, bands[:, band], color="navy", linewidth=0.8)
    indices = [spec.node_indices[key] for key in ("Gamma", "X", "M", "Gamma_end")]
    axis.set_xticks([spec.path_s[i] for i in indices], ["Γ", "X", "M", "Γ"])
    axis.set_ylabel("Frequency a/λ")
    axis.set_title("MPB TE bands along Γ–X–M–Γ")
    for i in indices[1:-1]:
        axis.axvline(spec.path_s[i], color="0.8", linewidth=0.6)
    fig.tight_layout()
    fig.savefig(output / "band_path.png", dpi=160)
    plt.close(fig)

    records = refinement["sampled_grids_and_refinement"]
    fig, axis = plt.subplots(figsize=(6, 4))
    stages = ["9×9", "17×17", "25×25", "local 1", "local 2"]
    axis.plot(stages, [row["lower_edge_frequency"] for row in records], "o-", label="Lower edge")
    axis.plot(stages, [row["upper_edge_frequency"] for row in records], "o-", label="Upper edge")
    target_frequency = refinement.get("frequency")
    if target_frequency is None:
        target_frequency = json.loads((refinement_dir / "identity.json").read_text(encoding="utf-8"))["frequency"]
    axis.axhline(float(target_frequency), color="black", linestyle="--", label="Target")
    axis.set_ylabel("Frequency a/λ")
    axis.set_title("Sampled full-BZ band edges")
    axis.legend()
    fig.tight_layout()
    fig.savefig(output / "gap_convergence.png", dpi=160)
    plt.close(fig)

    failures = None
    if scores_path:
        scores = json.loads(scores_path.read_text(encoding="utf-8"))
        failures = {"total": len(scores), "solver_failed": sum(row.get("status") != "computed" for row in scores),
                    "coarse_target_hit": sum(bool(row.get("gap", {}).get("sampled_target_hit")) for row in scores)}
    if selection_path:
        with np.load(selection_path, allow_pickle=False) as data:
            masks = np.asarray(data["binary_mask"])
        columns = min(5, len(masks))
        rows = (len(masks) + columns - 1) // columns
        fig, axes = plt.subplots(rows, columns, figsize=(columns * 2, rows * 2), squeeze=False)
        for index, axis in enumerate(axes.flat):
            axis.set_axis_off()
            if index < len(masks):
                axis.imshow(masks[index], cmap="gray", vmin=0, vmax=1, origin="lower")
                axis.set_title(str(index))
        fig.tight_layout()
        fig.savefig(output / "candidate_gallery.png", dpi=150)
        plt.close(fig)
    summary = {"sources": identity, "path_solver": path_meta, "refinement": refinement,
               "coarse_statistics": failures, "path_plot_role": "display_only_not_full_bz_gap"}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mask", type=Path)
    parser.add_argument("--refinement-dir", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--scores", type=Path)
    parser.add_argument("--labels", type=Path)
    args = parser.parse_args()
    if args.labels:
        result = summarize_labels(args.labels, args.output)
    else:
        if not args.mask or not args.refinement_dir:
            parser.error("--mask and --refinement-dir are required without --labels")
        result = render_report(args.mask, args.refinement_dir, args.output,
                               selection_path=args.selection, scores_path=args.scores)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

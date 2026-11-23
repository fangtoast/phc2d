"""Summarize pilot candidates, MPB outcomes and reproducibility evidence.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


def _read(path: Path | None) -> Any:
    if path is None or not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _method(selection_dir: Path | None, coarse: Path | None, refinements: list[Path], refinement_selection: Path | None) -> dict[str, Any]:
    selection = _read(selection_dir / "selection.json" if selection_dir else None)
    scores = _read(coarse)
    results = [_read(path) for path in refinements]
    rows = selection["candidates"] if selection else []
    nearest = [float(row["nearest_training_hamming"]) for row in rows]
    solved = [row for row in scores or [] if row.get("status") == "computed" and "gap" in row]
    refined = [row for row in results if row is not None]
    refine_lock = _read(refinement_selection)
    refine_count = len(refine_lock["selected"]) if refine_lock is not None else (len(refinements) if refinements else None)
    return {
        "generated": selection["candidate_count"] if selection else None,
        "valid": sum(bool(row["valid"]) for row in rows) if selection else None,
        "unique_valid": sum(bool(row["valid"]) and row["duplicate_of"] is None for row in rows) if selection else None,
        "selected_for_mpb": selection["selected_count"] if selection else None,
        "coarse_registered": len(scores) if scores is not None else None,
        "coarse_computed": len(solved) if scores is not None else None,
        "coarse_failed": len(scores) - len(solved) if scores is not None else None,
        "coarse_target_hits": sum(bool(row["gap"]["sampled_target_hit"]) for row in solved) if solved else None,
        "coarse_best_margin": max((row["gap"]["target_margin"] for row in solved), default=None),
        "refinement_requested": refine_count,
        "refinement_completed": len(refined) if refine_count is not None else None,
        "refinement_target_hits": sum(bool(row["target_hit"]) for row in refined) if refined else None,
        "nearest_train_hamming_min": min(nearest) if nearest else None,
        "nearest_train_exact_matches": sum(value == 0 for value in nearest) if nearest else None,
        "nearest_metric": selection.get("nearest_training_metric") if selection else None,
        "coarse_solver_seconds_sum": sum(float(row.get("solve_time_s", 0)) for row in scores) if scores is not None else None,
        "selection_source_sha256": selection.get("source_sha256") if selection else None,
        "training_dataset_sha256": selection.get("training_sha256") if selection else None,
        "source_paths": {"selection": str(selection_dir) if selection_dir else None, "coarse": str(coarse) if coarse else None,
                         "refinements": [str(path) for path in refinements]},
    }


def _gallery(selection_dirs: dict[str, Path | None], output: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    available = []
    for name, directory in selection_dirs.items():
        if directory and (directory / "selected.npz").is_file():
            with np.load(directory / "selected.npz", allow_pickle=False) as data:
                available.append((name, np.asarray(data["binary_mask"])))
    if not available:
        return
    columns = 5
    max_count = max(len(masks) for _, masks in available)
    rows_per_method = max(1, (max_count + columns - 1) // columns)
    fig, axes = plt.subplots(len(available) * rows_per_method, columns,
                             figsize=(10, 2 * len(available) * rows_per_method), squeeze=False)
    for group, (name, masks) in enumerate(available):
        for index in range(rows_per_method * columns):
            axis = axes[group * rows_per_method + index // columns, index % columns]
            axis.axis("off")
            if index < len(masks):
                axis.imshow(masks[index], cmap="gray", vmin=0, vmax=1, origin="lower")
                axis.set_title(f"{name} {index}", fontsize=8)
    fig.tight_layout()
    fig.savefig(output / "candidate_gallery.png", dpi=140)
    plt.close(fig)


def build_summary(output: Path, *, ddpm_selection: Path | None = None,
                  ddpm_coarse: Path | None = None, ddpm_refinements: list[Path] | None = None,
                  random_selection: Path | None = None, random_coarse: Path | None = None,
                  random_refinements: list[Path] | None = None, checkpoint: Path | None = None,
                  training_dir: Path | None = None, resource_ledger: Path | None = None,
                  labels: Path | None = None, geometry_audit: Path | None = None,
                  reference_refinement: Path | None = None,
                  ddpm_refinement_selection: Path | None = None,
                  random_refinement_selection: Path | None = None) -> dict[str, Any]:
    """Write a partial-aware report; unresolved observations are JSON null."""
    output.mkdir(parents=True, exist_ok=True)
    methods = {
        "ddpm": _method(ddpm_selection, ddpm_coarse, ddpm_refinements or [], ddpm_refinement_selection),
        "random": _method(random_selection, random_coarse, random_refinements or [], random_refinement_selection),
    }
    checkpoint_hash = hashlib.sha256(checkpoint.read_bytes()).hexdigest() if checkpoint and checkpoint.is_file() else None
    training_metadata = _read(training_dir / "run.meta.json" if training_dir else None)
    training_metrics = _read(training_dir / "metrics.json" if training_dir else None)
    ledger = _read(resource_ledger)
    label_rows = _read(labels)
    label_statistics = None
    if label_rows is not None:
        computed = [row for row in label_rows if row.get("status") == "computed" and "gap" in row]
        label_statistics = {"registered": len(label_rows), "computed": len(computed),
                            "failed": len(label_rows) - len(computed),
                            "sampled_target_hits": sum(bool(row["gap"]["sampled_target_hit"]) for row in computed),
                            "solver_seconds_sum": sum(float(row.get("solve_time_s", 0)) for row in label_rows)}
    complete = bool(checkpoint_hash and training_metadata and training_metrics and label_statistics
                    and label_statistics["failed"] == 0 and _read(reference_refinement)) and all(
        method["coarse_computed"] == method["selected_for_mpb"] and bool(method["selected_for_mpb"])
        and bool(method["refinement_requested"])
        and method["refinement_completed"] == method["refinement_requested"]
        for method in methods.values()
    )
    result = {"status": "completed_measurements" if complete else "partial", "methods": methods,
              "checkpoint": {"path": str(checkpoint) if checkpoint else None, "sha256": checkpoint_hash,
                             "training_metadata": training_metadata, "training_metrics": training_metrics},
              "geometry_split_audit": _read(geometry_audit), "physical_labels": label_statistics,
              "reference_refinement": _read(reference_refinement),
              "resource_ledger": ledger, "cost_note": "coarse solver seconds are summed per worker; wall time and allocated CPU/GPU hours require a separate ledger",
              "physical_scope": "finite BZ grid and local refinement; target hits require numerical gate"}
    _gallery({"DDPM": ddpm_selection, "Random": random_selection}, output)
    temporary = output / "summary.tmp"
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output / "summary.json")
    lines = ["# INV-GEN-001 Demo 结果", "", f"状态：{result['status']}。缺失数据以 null 保留。", "",
             "| 方法 | 生成 | 合法 | 去重后合法 | MPB 已计算/选定 | 粗网格目标命中 | 加密目标命中 | 最近训练距离最小值 |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, values in methods.items():
        lines.append(f"| {name} | {values['generated']} | {values['valid']} | {values['unique_valid']} | {values['coarse_computed']}/{values['selected_for_mpb']} | {values['coarse_target_hits']} | {values['refinement_target_hits']} | {values['nearest_train_hamming_min']} |")
    lines.extend(["", "最近邻使用对齐栅格 Hamming 距离。物理复核只覆盖实际选定的结构，有限网格及局部加密结果与连续全 BZ 证明分开。", "", "训练身份、失败分母、逐方法求解耗时和资源账本见同目录 summary.json。"])
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    for method in ("ddpm", "random"):
        parser.add_argument(f"--{method}-selection", type=Path)
        parser.add_argument(f"--{method}-coarse", type=Path)
        parser.add_argument(f"--{method}-refinement", type=Path, action="append", default=[])
        parser.add_argument(f"--{method}-refinement-dir", type=Path)
        parser.add_argument(f"--{method}-refinement-selection", type=Path)
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--training-dir", type=Path)
    parser.add_argument("--resource-ledger", type=Path)
    parser.add_argument("--labels", type=Path)
    parser.add_argument("--geometry-audit", type=Path)
    parser.add_argument("--reference-refinement", type=Path)
    args = parser.parse_args()
    ddpm_refinements = args.ddpm_refinement + (sorted(args.ddpm_refinement_dir.glob("*/refinement.json")) if args.ddpm_refinement_dir and args.ddpm_refinement_dir.is_dir() else [])
    random_refinements = args.random_refinement + (sorted(args.random_refinement_dir.glob("*/refinement.json")) if args.random_refinement_dir and args.random_refinement_dir.is_dir() else [])
    result = build_summary(args.output, ddpm_selection=args.ddpm_selection, ddpm_coarse=args.ddpm_coarse,
                           ddpm_refinements=ddpm_refinements, random_selection=args.random_selection,
                           random_coarse=args.random_coarse, random_refinements=random_refinements,
                           checkpoint=args.checkpoint, training_dir=args.training_dir, resource_ledger=args.resource_ledger,
                           labels=args.labels, geometry_audit=args.geometry_audit,
                           reference_refinement=args.reference_refinement,
                           ddpm_refinement_selection=args.ddpm_refinement_selection,
                           random_refinement_selection=args.random_refinement_selection)
    print(json.dumps({"status": result["status"], "output": str(args.output)}))


if __name__ == "__main__":
    main()

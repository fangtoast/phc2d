"""Replace selected analytic labels with traceable hard-pixel MPB results.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.data.multiband_targets import (
    add_dense_support_counts, add_support_group_counts, choose_development_targets, target_support,
)
from phc2d.solvers.mpb_parallel import hash_array


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def prepare_rescan(dataset: Path, targets: Path, output: Path, *, seed: int = 20261120,
                   train_per_pair: int = 20, val_per_pair: int = 5) -> dict:
    """Select unique analytic labels near each development target."""
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf8"))
    target_manifest = json.loads(targets.read_text(encoding="utf8"))
    target_values = target_manifest["target_frequencies"]
    margin = float(target_manifest.get("edge_margin", .0005))
    with np.load(dataset / "geometry.npz") as data:
        masks, bands, splits = data["binary_mask"], data["bands"], data["split"]
        original = data["original_index"]
        bounds = ((data["gap_lower"], data["gap_upper"]) if "gap_lower" in data else None)
    rows = [manifest["rows"][int(i)] for i in original]
    analytic = np.asarray([row.get("label_origin") == "analytic geometry MPB" for row in rows])
    lower, upper = (bands[:, :, :-1].max(1), bands[:, :, 1:].min(1)) if bounds is None else bounds
    selected, reasons = set(), {}
    rng = np.random.default_rng(seed)
    for pair, frequency in enumerate(target_values):
        if frequency is None:
            continue
        cover = ((lower[:, pair] + margin < frequency) & (upper[:, pair] - margin > frequency)
                 & (upper[:, pair] > lower[:, pair]) & analytic)
        for split, count in (("train", train_per_pair), ("val", val_per_pair)):
            candidates = np.flatnonzero(cover & (splits == split))
            if len(candidates) > count:
                candidates = rng.choice(candidates, size=count, replace=False)
            for index in candidates:
                selected.add(int(index))
                reasons.setdefault(str(int(index)), []).append({"lower_band": pair + 1, "split": split})
    indices = np.asarray(sorted(selected), dtype=np.int64)
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=masks[indices],
                        dataset_index=indices, split=splits[indices])
    result = {"source_dataset_sha256": _sha256(dataset / "geometry.npz"),
              "target_manifest_sha256": _sha256(targets), "seed": seed,
              "count": len(indices), "reasons": reasons}
    (output / "selection.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return {key: value for key, value in result.items() if key != "reasons"}


def apply_rescan(dataset: Path, selection: Path, solver: Path, output: Path, *,
                 fixed_targets: dict[int, float], margin: float = .0005,
                 min_train: int = 20, min_val: int = 5) -> dict:
    """Replace labels only when source, candidate and MPB shard hashes agree."""
    if output.exists():
        raise FileExistsError(output)
    choice = json.loads((selection / "selection.json").read_text(encoding="utf8"))
    if choice["source_dataset_sha256"] != _sha256(dataset / "geometry.npz"):
        raise ValueError("rescan dataset identity differs")
    solver_identity = json.loads((solver / "identity.json").read_text(encoding="utf8"))
    if solver_identity["source_sha256"] != _sha256(selection / "candidates.npz"):
        raise ValueError("MPB results do not belong to frozen selection")
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf8"))
    with np.load(dataset / "geometry.npz") as data:
        masks, bands, splits, original, points = (data["binary_mask"], data["bands"], data["split"],
                                                  data["original_index"], data["k_points"])
        gap_lower = data["gap_lower"] if "gap_lower" in data else bands[:, :, :-1].max(axis=1)
        gap_upper = data["gap_upper"] if "gap_upper" in data else bands[:, :, 1:].min(axis=1)
    if not np.array_equal(solver_identity["k_points"], points):
        raise ValueError("rescan k-point protocol differs")
    with np.load(selection / "candidates.npz") as data:
        selected, selected_masks = data["dataset_index"], data["binary_mask"]
    scores = json.loads((solver / "scores.json").read_text(encoding="utf8"))
    if len(scores) != len(selected):
        raise ValueError("incomplete rescan results")
    previous, replaced, failures = [], [], []
    rows = [dict(manifest["rows"][int(i)]) for i in original]
    for i, row in enumerate(scores):
        index = int(selected[i])
        if row["sample_index"] != i or not np.array_equal(selected_masks[i], masks[index]):
            raise ValueError("rescan source index or mask mismatch")
        if row["status"] != "computed":
            failures.append(index)
            continue
        physics = row.get("solve_metadata", {})
        if (physics.get("solver_backend") != "meep.mpb.ModeSolver"
                or physics.get("geometry_convention") != "periodic_binary_pixel_cells_v1"
                or physics.get("polarization") != "TE"):
            raise ValueError("rescan shard is not a TE hard-pixel MPB result")
        new_bands = np.load(solver / "shards" / f"candidate_{i:04d}.npy")
        if hash_array(selected_masks[i]) != row["rho_hash"] or hash_array(new_bands) != row["Wh_hash"]:
            raise ValueError("rescan shard hash mismatch")
        previous.append(bands[index].copy())
        replaced.append(index)
        bands[index] = new_bands
        gap_lower[index] = new_bands[:, :-1].max(axis=0)
        gap_upper[index] = new_bands[:, 1:].min(axis=0)
        rows[index]["previous_label_origin"] = rows[index]["label_origin"]
        rows[index]["label_origin"] = "64x64 hard pixel MPB"
        rows[index]["hard_pixel_solver_id"] = row["sample_id"]
    bounds = (gap_lower, gap_upper)
    targets = choose_development_targets(bands, splits, fixed_targets=fixed_targets, margin=margin,
                                         min_train=min_train, min_val=min_val, edge_bounds=bounds)
    support = (target_support(bands, splits, targets, margin=margin, min_train=min_train, min_val=min_val,
                              edge_bounds=bounds)
               if all(t is not None for t in targets) else [])
    add_support_group_counts(support, bands, splits, targets, rows, margin=margin, edge_bounds=bounds)
    add_dense_support_counts(support, splits, targets, rows, bounds, margin=margin)
    output.mkdir(parents=True)
    np.savez_compressed(output / "geometry.npz", binary_mask=masks, bands=bands, split=splits,
                        original_index=np.arange(len(rows)), k_points=points,
                        gap_lower=gap_lower, gap_upper=gap_upper)
    np.savez_compressed(output / "previous_analytic_labels.npz",
                        dataset_index=np.asarray(replaced), bands=np.asarray(previous))
    result = {"source_manifest_sha256": _sha256(dataset / "manifest.json"),
              "selection_sha256": _sha256(selection / "selection.json"),
              "solver_identity_sha256": _sha256(solver / "identity.json"),
              "replaced": len(replaced), "failures": failures, "rows": rows}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    target_result = {"dataset_sha256": _sha256(output / "geometry.npz"),
                     "target_frequencies": targets, "support": support,
                     "edge_margin": margin,
                     "minimum_train_structures": min_train, "minimum_validation_structures": min_val,
                     "status": "frozen" if len(support) == len(targets) and all(
                         row["support_gate"] for row in support) else "support_gate_not_met",
                     "selection": "development train and validation only",
                     "fixed_targets": fixed_targets}
    (output / "targets.json").write_text(json.dumps(target_result, indent=2), encoding="utf8")
    return {"replaced": len(replaced), "failures": failures, "targets": target_result}


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    prepare = sub.add_parser("prepare")
    prepare.add_argument("--dataset", type=Path, required=True)
    prepare.add_argument("--targets", type=Path, required=True)
    prepare.add_argument("--output", type=Path, required=True)
    apply = sub.add_parser("apply")
    apply.add_argument("--dataset", type=Path, required=True)
    apply.add_argument("--selection", type=Path, required=True)
    apply.add_argument("--solver", type=Path, required=True)
    apply.add_argument("--output", type=Path, required=True)
    apply.add_argument("--target-band4-frequency", type=float, required=True)
    apply.add_argument("--margin", type=float, default=.0005)
    apply.add_argument("--minimum-train-structures", type=int, default=20)
    apply.add_argument("--minimum-validation-structures", type=int, default=5)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare_rescan(args.dataset, args.targets, args.output)
    else:
        result = apply_rescan(args.dataset, args.selection, args.solver, args.output,
                              fixed_targets={4: args.target_band4_frequency}, margin=args.margin,
                              min_train=args.minimum_train_structures, min_val=args.minimum_validation_structures)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()

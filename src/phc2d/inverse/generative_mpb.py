"""MPB labelling and convergence checks for generated periodic cells.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_spec import FullCellStructureSpec
from phc2d.forward.full_cell_metrics import enumerate_adjacent_gaps
from phc2d.physics.bz_gap_refinement import propose_gap_extrema_refinement_points
from phc2d.solvers.full_cell import (
    FullCellMpbBandSolverConfig,
    solve_bands_for_full_cell_mpb,
    solve_bands_for_periodic_binary_grid_mpb,
)
from phc2d.solvers.mpb_parallel import MPBParallelConfig, MPBWorkerJob, run_mpb_worker_jobs


def solver_config(resolution: int) -> FullCellMpbBandSolverConfig:
    return FullCellMpbBandSolverConfig(
        num_bands=10, resolution=resolution, polarization="TE", epsilon_air=1.0,
        epsilon_material=8.9, eigensolver_tolerance=1e-7, band_guard_count=4,
        band_order_policy="frequency_ascending", mesh_size=3,
    )


def gap_record(bands: np.ndarray, lower_band: int, frequency: float) -> dict[str, Any]:
    """Derive a sampled-BZ signed gap and target margin."""
    gap = enumerate_adjacent_gaps(
        bands, lower_band_min_one_based=lower_band, lower_band_max_one_based=lower_band
    )[0]
    row = asdict(gap)
    denominator = gap.lower_edge_frequency + gap.upper_edge_frequency
    row["gap_ratio"] = 2 * gap.signed_width / denominator if denominator > 0 else None
    row["target_margin"] = min(frequency - gap.lower_edge_frequency, gap.upper_edge_frequency - frequency)
    row["sampled_target_hit"] = gap.signed_width > 0 and row["target_margin"] > 0
    return row


def _dataset_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _freeze_identity(output: Path, identity: dict[str, Any]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    path = output / "identity.json"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != identity:
            raise ValueError(f"Existing output has a different solver identity: {path}")
    elif any(output.iterdir()):
        raise ValueError(f"Output directory is nonempty without identity: {output}")
    else:
        path.write_text(json.dumps(identity, indent=2) + "\n", encoding="utf-8")


def label_dataset(dataset: Path, output: Path, workers: int, per_family: int, *,
                  lower_band: int = 4, frequency: float = 0.57) -> dict[str, Any]:
    """Solve the first canonical view of each base geometry with real MPB."""
    with np.load(dataset, allow_pickle=False) as data:
        masks = data["binary_mask"]
        bases = data["base_id"].astype(str)
        families = data["family_id"].astype(str)
        ids = data["sample_id"].astype(str)
        splits = data["split"].astype(str)
        specs = data["structure_json"].astype(str)
    indices: list[int] = []
    for family in sorted(set(families)):
        seen: set[str] = set()
        for i in np.flatnonzero(families == family):
            if bases[i] not in seen:
                seen.add(bases[i])
                indices.append(int(i))
            if len(seen) == per_family:
                break
        if len(seen) != per_family:
            raise ValueError(f"family {family} has only {len(seen)} base structures")
    cfg = solver_config(64)
    points, _ = build_full_bz_grid(9)
    identity = {"schema": "inv_gen_mpb_labels_v1", "dataset_sha256": _dataset_hash(dataset),
                "indices": indices, "solver": asdict(cfg), "k_points": points.tolist(),
                "lower_band": lower_band, "frequency": frequency}
    _freeze_identity(output, identity)
    jobs = []
    for i in indices:
        spec = FullCellStructureSpec.from_mapping(json.loads(specs[i]))
        jobs.append(MPBWorkerJob(sample_id=str(ids[i]), sample_index=i, split=str(splits[i]),
                                 rho=masks[i], k_points=points, solver_config=cfg,
                                 geometry_hash=spec.geometry_hash, solver_input=spec))
    results, summary = run_mpb_worker_jobs(
        jobs, config=MPBParallelConfig(workers=workers, min_workers=1, max_workers=workers,
                                      fail_fast=False),
        shard_dir=output / "shards", solver_fn=solve_bands_for_full_cell_mpb,
    )
    rows = []
    for result in results:
        row = result.shard_payload()
        row["family_id"] = str(families[result.sample_index])
        row["base_id"] = str(bases[result.sample_index])
        if result.bands is not None:
            row["gap"] = gap_record(result.bands, lower_band, frequency)
        rows.append(row)
    (output / "labels.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    return summary


def solve_mask_stage(mask: np.ndarray, points: np.ndarray, output: Path, *,
                     resolution: int, stage: str) -> tuple[np.ndarray, dict[str, Any]]:
    """Run one immutable, restartable MPB stage for a hard binary mask."""
    cfg = solver_config(resolution)
    identity = {"schema": "inv_gen_mpb_mask_v1", "mask_sha256": hashlib.sha256(
        np.ascontiguousarray(mask, dtype=np.uint8).tobytes()).hexdigest(),
        "shape": list(mask.shape), "solver": asdict(cfg), "k_points": points.tolist(), "stage": stage}
    _freeze_identity(output, identity)
    job = MPBWorkerJob(sample_id="candidate", sample_index=0, split="generated", rho=mask,
                       solver_input=mask, k_points=points, solver_config=cfg)
    result, _ = run_mpb_worker_jobs([job], config=MPBParallelConfig(workers=1, min_workers=1,
        max_workers=1, fail_fast=False), shard_dir=output / "shards",
        solver_fn=solve_bands_for_periodic_binary_grid_mpb)
    if not result or result[0].bands is None:
        raise RuntimeError(result[0].error if result else "MPB produced no result")
    return result[0].bands, result[0].shard_payload()


def coarse_masks(source: Path, output: Path, workers: int, *, lower_band: int = 4,
                 frequency: float = 0.57) -> dict[str, Any]:
    """Score a frozen candidate mask array on the 81-point grid."""
    loaded = np.load(source, allow_pickle=False)
    if isinstance(loaded, np.ndarray):
        masks = loaded
    else:
        with loaded as data:
            key = "binary_mask" if "binary_mask" in data else "masks"
            masks = np.asarray(data[key])
    if masks.ndim != 3 or not np.isin(masks, (0, 1)).all():
        raise ValueError("candidate masks must be a binary [N,H,W] array")
    cfg = solver_config(64)
    points, _ = build_full_bz_grid(9)
    identity = {"schema": "inv_gen_mpb_coarse_v1", "source_sha256": _dataset_hash(source),
                "count": len(masks), "solver": asdict(cfg), "k_points": points.tolist(),
                "lower_band": lower_band, "frequency": frequency}
    _freeze_identity(output, identity)
    jobs = [MPBWorkerJob(sample_id=f"candidate_{i:04d}", sample_index=i, split="generated",
                         rho=mask, solver_input=mask, k_points=points, solver_config=cfg)
            for i, mask in enumerate(masks)]
    results, summary = run_mpb_worker_jobs(
        jobs, config=MPBParallelConfig(workers=workers, min_workers=1, max_workers=workers,
                                      fail_fast=False),
        shard_dir=output / "shards", solver_fn=solve_bands_for_periodic_binary_grid_mpb,
    )
    rows = []
    for result in results:
        row = result.shard_payload()
        if result.bands is not None:
            row["gap"] = gap_record(result.bands, lower_band, frequency)
        rows.append(row)
    (output / "scores.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    return summary


def select_for_refinement(source: Path, scores: Path, output: Path, *, limit: int = 2) -> dict[str, Any]:
    """Freeze top coarse-scored candidates while retaining their original identities."""
    coarse_identity = json.loads((scores.parent / "identity.json").read_text(encoding="utf-8"))
    if coarse_identity.get("source_sha256") != _dataset_hash(source):
        raise ValueError("coarse scores do not belong to the selected candidate pool")
    rows = json.loads(scores.read_text(encoding="utf-8"))
    with np.load(source, allow_pickle=False) as data:
        masks = np.asarray(data["binary_mask"])
        source_indices = np.asarray(data["source_index"])
        candidate_ids = np.asarray(data["candidate_id"]).astype(str)
        hashes = np.asarray(data["geometry_hash"]).astype(str)
    eligible = [row for row in rows if row.get("status") == "computed" and "gap" in row]
    eligible.sort(key=lambda row: (-row["gap"]["target_margin"],
                                  -(row["gap"]["gap_ratio"] or 0), row["sample_index"]))
    identity = {"schema": "inv_gen_refine_selection_v1", "source_sha256": _dataset_hash(source),
                "scores_sha256": _dataset_hash(scores), "limit": limit}
    _freeze_identity(output, identity)
    selected = []
    for row in eligible[:limit]:
        index = int(row["sample_index"])
        if index < 0 or index >= len(masks):
            raise ValueError("coarse result index is outside the frozen candidate pool")
        mask_path = output / f"candidate_{index:04d}.npy"
        np.save(mask_path, masks[index])
        selected.append({"coarse_id": row["sample_id"], "selected_row": index,
                         "source_index": int(source_indices[index]),
                         "candidate_id": str(candidate_ids[index]),
                         "geometry_hash": str(hashes[index]),
                         "mask_file": mask_path.name, "coarse_gap": row["gap"]})
    result = {"selected": selected, "computed": len(eligible), "registered": len(masks)}
    (output / "selection.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def select_reference(dataset: Path, output: Path, *, lower_band: int = 4,
                     frequency: float = 0.57) -> dict[str, Any]:
    """Select the best pre-existing train/validation target-margin reference."""
    import h5py

    identity = {"schema": "inv_gen_reference_selection_v1", "dataset_sha256": _dataset_hash(dataset),
                "lower_band": lower_band, "frequency": frequency, "splits": ["train", "val"]}
    _freeze_identity(output, identity)
    with h5py.File(dataset, "r") as handle:
        indices = np.sort(np.concatenate([handle["idx_train"][:], handle["idx_val"][:]]))
        spectra = handle["Wh"][indices]
        lower = spectra[:, :, lower_band - 1].max(axis=1)
        upper = spectra[:, :, lower_band].min(axis=1)
        margins = np.minimum(frequency - lower, upper - frequency)
        index = int(indices[int(np.argmax(margins))])
        mask = np.asarray(handle["material_weight_grid_64"][index])
        if not np.isin(mask, (0, 1)).all():
            raise ValueError("selected reference is not a binary material mask")
        sample_id = handle["sample_id"][index]
        sample_id = sample_id.decode("utf-8") if isinstance(sample_id, bytes) else str(sample_id)
        spectrum = np.asarray(handle["Wh"][index])
    np.save(output / "reference_mask.npy", mask.astype(np.uint8))
    result = {"dataset_index": index, "sample_id": sample_id,
              "sampled_gap": gap_record(spectrum, lower_band, frequency),
              "geometry": "periodic_binary_pixel_cells_v1", "mask_file": "reference_mask.npy"}
    (output / "selection.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def refine_mask(mask: np.ndarray, output: Path, *, lower_band: int = 4,
                frequency: float = 0.57, tolerance: float = 5e-4) -> dict[str, Any]:
    """Audit BZ sampling and resolution for the exact thresholded candidate."""
    identity = {"schema": "inv_gen_refinement_v1", "mask_sha256": hashlib.sha256(
        np.ascontiguousarray(mask, dtype=np.uint8).tobytes()).hexdigest(),
        "shape": list(mask.shape), "lower_band": lower_band, "frequency": frequency,
        "tolerance": tolerance}
    _freeze_identity(output, identity)
    points = np.empty((0, 2), dtype=np.float64)
    bands = np.empty((0, 10), dtype=np.float32)
    records: list[dict[str, Any]] = []
    for side in (9, 17, 25):
        grid, _ = build_full_bz_grid(side)
        if side == 25:
            grid = np.vstack([grid, [[0, 0], [-0.5, 0], [0, -0.5], [-0.5, -0.5]]])
        values, _ = solve_mask_stage(mask, grid, output / f"grid_{side}", resolution=64,
                                     stage=f"grid_{side}")
        points = np.vstack([points, grid])
        bands = np.vstack([bands, values])
        records.append(gap_record(bands, lower_band, frequency))
    for index, step in enumerate((1 / 50, 1 / 100)):
        extra = propose_gap_extrema_refinement_points(points, bands, step=step,
            lower_band_min_one_based=lower_band, lower_band_max_one_based=lower_band)
        if len(extra):
            values, _ = solve_mask_stage(mask, extra, output / f"refine_{index}", resolution=64,
                                         stage=f"refine_{index}")
            points = np.vstack([points, extra])
            bands = np.vstack([bands, values])
        records.append(gap_record(bands, lower_band, frequency))
    edge_points = points[[records[-1]["lower_edge_k_index"], records[-1]["upper_edge_k_index"]]]
    resolution_rows = [records[-1]]
    for resolution in (96, 128):
        edge_bands, _ = solve_mask_stage(mask, edge_points, output / f"resolution_{resolution}",
                                        resolution=resolution, stage=f"resolution_{resolution}")
        lower = float(edge_bands[0, lower_band - 1])
        upper = float(edge_bands[1, lower_band])
        resolution_rows.append({"lower_edge_frequency": lower, "upper_edge_frequency": upper})
    def change(a: dict[str, Any], b: dict[str, Any]) -> float:
        return max(abs(a[key] - b[key]) for key in ("lower_edge_frequency", "upper_edge_frequency"))
    sampling_error = max(change(left, right) for left, right in zip(records, records[1:]))
    resolution_error = max(change(resolution_rows[0], resolution_rows[1]),
                           change(resolution_rows[1], resolution_rows[2]))
    uncertainty = sampling_error + resolution_error
    result = {"lower_band": lower_band, "frequency": frequency, "tolerance": tolerance,
              "sampled_grids_and_refinement": records, "resolution_edges": resolution_rows,
              "sampling_error": sampling_error, "resolution_error": resolution_error,
              "numerical_gate": sampling_error <= tolerance and resolution_error <= tolerance,
              "target_hit": sampling_error <= tolerance and resolution_error <= tolerance
                            and records[-1]["target_margin"] > uncertainty,
              "interpretation": "finite_grid_local_refinement"}
    np.savez_compressed(output / "refined_spectrum.npz", k_points=points, bands=bands)
    (output / "refinement.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    labels = sub.add_parser("labels")
    labels.add_argument("--dataset", type=Path, required=True)
    labels.add_argument("--output", type=Path, required=True)
    labels.add_argument("--workers", type=int, default=1)
    labels.add_argument("--per-family", type=int, default=100)
    labels.add_argument("--lower-band", type=int, default=4)
    labels.add_argument("--frequency", type=float, default=0.57)
    coarse = sub.add_parser("coarse")
    coarse.add_argument("--input", type=Path, required=True)
    coarse.add_argument("--output", type=Path, required=True)
    coarse.add_argument("--workers", type=int, default=1)
    coarse.add_argument("--lower-band", type=int, default=4)
    coarse.add_argument("--frequency", type=float, default=0.57)
    select = sub.add_parser("select")
    select.add_argument("--input", type=Path, required=True)
    select.add_argument("--scores", type=Path, required=True)
    select.add_argument("--output", type=Path, required=True)
    select.add_argument("--limit", type=int, default=2)
    reference = sub.add_parser("reference")
    reference.add_argument("--dataset", type=Path, required=True)
    reference.add_argument("--output", type=Path, required=True)
    reference.add_argument("--lower-band", type=int, default=4)
    reference.add_argument("--frequency", type=float, default=0.57)
    refine = sub.add_parser("refine")
    refine.add_argument("--mask", type=Path, required=True)
    refine.add_argument("--output", type=Path, required=True)
    refine.add_argument("--lower-band", type=int, default=4)
    refine.add_argument("--frequency", type=float, default=0.57)
    args = parser.parse_args()
    if args.command == "labels":
        result = label_dataset(args.dataset, args.output, args.workers, args.per_family,
                               lower_band=args.lower_band, frequency=args.frequency)
    elif args.command == "coarse":
        result = coarse_masks(args.input, args.output, args.workers,
                              lower_band=args.lower_band, frequency=args.frequency)
    elif args.command == "select":
        result = select_for_refinement(args.input, args.scores, args.output, limit=args.limit)
    elif args.command == "reference":
        result = select_reference(args.dataset, args.output,
                                  lower_band=args.lower_band, frequency=args.frequency)
    else:
        result = refine_mask(np.load(args.mask, allow_pickle=False), args.output,
                             lower_band=args.lower_band, frequency=args.frequency)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

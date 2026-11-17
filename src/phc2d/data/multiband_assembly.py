"""Assemble split-audited multi-band conditional training inputs.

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

from phc2d.data.periodic_geometry import aligned_hamming, periodic_component_sizes, periodic_d4_equivalent, symmetry_signature
from phc2d.data.multiband_sparse import spectral_lower_bound
from phc2d.data.multiband_targets import (
    add_dense_support_counts, add_support_group_counts, choose_development_targets, target_support,
)
from phc2d.solvers.mpb_parallel import hash_array


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def apply_edge_probes(masks, rows, gap_lower, gap_upper, edge_probe):
    dense_updates = 0
    for probe_dir in edge_probe or []:
        from phc2d.data.full_cell_grid import build_full_bz_grid
        probe_path = probe_dir / "candidates.npz"
        probe_selection = json.loads((probe_dir / "selection.json").read_text(encoding="utf8"))
        source_name = probe_selection.get("sparse_source_name", "sparse_b3")
        solver_dir = probe_dir / ("mpb25" if (probe_dir / "mpb25").exists() else "boundary")
        identity = json.loads((solver_dir / "identity.json").read_text(encoding="utf8"))
        probe_points, _ = build_full_bz_grid(25)
        boundary = np.asarray([[0, 0], [-.5, 0], [0, -.5], [-.5, -.5]], dtype=float)
        allowed_points = (probe_points, np.vstack([probe_points, boundary]), boundary)
        if (identity["source_sha256"] != _hash(probe_path)
                or not any(np.array_equal(identity["k_points"], points) for points in allowed_points)
                or identity["solver"]["resolution"] != 64):
            raise ValueError("dense edge probe identity differs from its frozen candidates")
        with np.load(probe_path) as probe:
            probe_masks, sparse_indices = probe["binary_mask"], probe["sparse_index"]
        scores = json.loads((solver_dir / "scores.json").read_text(encoding="utf8"))
        if len(scores) != len(probe_masks):
            raise ValueError("dense edge probe results are incomplete")
        for i, score in enumerate(scores):
            if score["sample_index"] != i or score["status"] != "computed":
                continue
            candidates = [j for j, row in enumerate(rows)
                          if row.get("source") == "sparse_hard_pixel"
                          and int(row["source_index"]) == int(sparse_indices[i])
                          and (row.get("sparse_dataset") == source_name
                               or (source_name == "sparse_b3" and row["sample_id"].startswith("b3_candidate_")))]
            if not candidates:
                continue
            j = candidates[0]
            dense = np.load(solver_dir / "shards" / f"candidate_{i:04d}.npy")
            physics = score.get("solve_metadata", {})
            if (physics.get("solver_backend") != "meep.mpb.ModeSolver"
                    or physics.get("geometry_convention") != "periodic_binary_pixel_cells_v1"
                    or physics.get("polarization") != "TE"):
                raise ValueError("dense edge probe is not a TE hard-pixel MPB result")
            if (not np.array_equal(masks[j], probe_masks[i]) or hash_array(probe_masks[i]) != score["rho_hash"]
                    or hash_array(dense) != score["Wh_hash"]):
                raise ValueError("dense edge probe mask or solver hash mismatch")
            gap_lower[j] = np.maximum(gap_lower[j], dense[:, :-1].max(axis=0))
            gap_upper[j] = np.minimum(gap_upper[j], dense[:, 1:].min(axis=0))
            rows[j].setdefault("dense_edge_source", []).append(
                {"probe": probe_dir.name, "probe_index": i,
                 "k_point_count": len(identity["k_points"]), "Wh_hash": score["Wh_hash"]})
            dense_updates += 1
    return dense_updates


def assemble(base: Path, sparse: Path | list[Path], catalog: Path, output: Path, *,
             separation: float = .005, fixed_targets: dict[int, float] | None = None,
             margin: float = .0005, min_train: int = 20, min_val: int = 5,
             edge_probe: list[Path] | None = None) -> dict:
    """Append solver-verified sparse neighborhoods and a legacy analytic catalog."""
    if output.exists():
        raise FileExistsError(output)
    base_manifest = json.loads((base / "manifest.json").read_text(encoding="utf8"))
    with np.load(base / "geometry.npz") as data:
        masks = list(data["binary_mask"])
        bands = list(data["bands"])
        splits = list(data["split"].astype(str))
        original = data["original_index"]
        k_points = data["k_points"]
        base_bounds = ((data["gap_lower"], data["gap_upper"]) if "gap_lower" in data else None)
    rows = [base_manifest["rows"][int(i)] for i in original]
    # Normalize legacy v2 manifests created before group labels were corrected.
    if any("pixel_material_fraction" in row for row in rows):
        width = float(base_manifest.get("pixel_fraction_bin_width", .05))
        for mask, split, row in zip(masks, splits, rows):
            if "pixel_material_fraction" not in row:
                continue
            row["group"] = (f"pilot:{split}:{row['family']}" if row.get("source") == "hard_pixel_pilot"
                            else f"pixel_fraction_bin:{int(np.floor(float(mask.mean()) / width))}")
    for row in rows:
        if row.get("source") in ("sparse_hard_pixel", "legacy_train_catalog"):
            row["group"] = f"legacy_seed:{int(row.get('seed_index', row['source_index']))}"
    retained_base, base_invalid = [], 0
    for i, (mask, row) in enumerate(zip(masks, rows)):
        if row.get("source") in ("sparse_hard_pixel", "legacy_train_catalog"):
            components = periodic_component_sizes(mask.astype(bool))
            void_components = periodic_component_sizes(~mask.astype(bool))
            if not (.05 <= float(mask.mean()) <= .95 and
                    all(size >= 4 for size in components + void_components)):
                base_invalid += 1
                continue
        retained_base.append(i)
    masks = [masks[i] for i in retained_base]
    bands = [bands[i] for i in retained_base]
    splits = [splits[i] for i in retained_base]
    rows = [rows[i] for i in retained_base]
    sparse_dirs = [sparse] if isinstance(sparse, Path) else sparse
    if not sparse_dirs:
        raise ValueError("at least one sparse MPB source is required")
    sparse_masks, sparse_splits, sparse_seeds, sparse_shards = [], [], [], []
    for directory in sparse_dirs:
        source_path = directory / "seeds_and_variants.npz"
        identity = json.loads((directory / "variants_mpb" / "identity.json").read_text(encoding="utf8"))
        boundary = np.asarray([[0, 0], [-.5, 0], [0, -.5], [-.5, -.5]], dtype=float)
        with_boundary = np.vstack([k_points, boundary])
        if (identity["source_sha256"] != _hash(source_path)
                or not (np.array_equal(identity["k_points"], k_points)
                        or np.array_equal(identity["k_points"], with_boundary))):
            raise ValueError("sparse MPB identity does not match input or k-point order")
        with np.load(source_path) as data:
            source_masks, source_splits, source_seeds = data["binary_mask"], data["split"], data["seed_index"]
        shard_rows = json.loads((directory / "variants_mpb" / "scores.json").read_text(encoding="utf8"))
        if len(shard_rows) != len(source_masks):
            raise ValueError("sparse MPB results are incomplete")
        for local_index, (mask, split, seed_index, row) in enumerate(
                zip(source_masks, source_splits, source_seeds, shard_rows)):
            sparse_masks.append(mask)
            sparse_splits.append(split)
            sparse_seeds.append(seed_index)
            sparse_shards.append((directory, local_index, row))
    sparse_masks = np.asarray(sparse_masks)
    with np.load(catalog / "catalog.npz") as data:
        if not np.array_equal(data["k_points"], k_points):
            raise ValueError("catalog k-point order differs")
        catalog_masks, catalog_bands, catalog_splits = data["binary_mask"], data["bands"], data["split"]
        catalog_ids, catalog_indices = data["sample_id"], data["source_index"]
        catalog_families = data["family"]
    # Exact equivalence is checked within a signature bucket; close but distinct
    # cross-split cells are checked after the provable spectral lower bound.
    signatures: dict[bytes, list[int]] = {}
    for i, mask in enumerate(masks):
        signatures.setdefault(symmetry_signature(mask), []).append(i)
    reference_desc = list(spectral_lower_bound(np.asarray(masks)).astype(np.float32))
    candidate_masks = list(sparse_masks) + list(catalog_masks)
    candidate_desc = spectral_lower_bound(np.asarray(candidate_masks)).astype(np.float32)
    rejected = {"equivalent": 0, "cross_split_near": 0, "solver_failed": 0,
                "invalid_morphology": 0}
    accepted_sparse, accepted_catalog = 0, 0
    additional_bounds: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    max_pixels = separation * sparse_masks.shape[1] * sparse_masks.shape[2]
    for i, mask in enumerate(candidate_masks):
        is_sparse = i < len(sparse_masks)
        fraction = float(mask.mean())
        components = periodic_component_sizes(mask.astype(bool))
        void_components = periodic_component_sizes(~mask.astype(bool))
        if not (.05 <= fraction <= .95 and
                all(size >= 4 for size in components + void_components)):
            rejected["invalid_morphology"] += 1
            continue
        if is_sparse:
            directory, local_index, row = sparse_shards[i]
            if row["sample_index"] != local_index or row["status"] != "computed":
                rejected["solver_failed"] += 1
                continue
            physics = row.get("solve_metadata", {})
            if (physics.get("solver_backend") != "meep.mpb.ModeSolver"
                    or physics.get("geometry_convention") != "periodic_binary_pixel_cells_v1"
                    or physics.get("polarization") != "TE"):
                raise ValueError("sparse shard is not a TE hard-pixel MPB result")
            shard = directory / "variants_mpb" / "shards" / f"candidate_{local_index:04d}.npy"
            spectrum = np.load(shard)
            if hash_array(mask) != row["rho_hash"] or hash_array(spectrum) != row["Wh_hash"]:
                raise ValueError(f"MPB shard identity mismatch for {i}")
            split = str(sparse_splits[i])
            metadata = {"source": "sparse_hard_pixel", "sample_id": f"{directory.name}_candidate_{local_index:04d}",
                        "sparse_dataset": directory.name,
                        "source_index": local_index, "seed_index": int(sparse_seeds[i]), "split": split,
                        "group": f"legacy_seed:{int(sparse_seeds[i])}",
                        "label_origin": "64x64 hard pixel MPB", "family": "sparse_freeform"}
        else:
            j = i - len(sparse_masks)
            spectrum, split = catalog_bands[j], str(catalog_splits[j])
            metadata = {"source": "legacy_train_catalog", "sample_id": str(catalog_ids[j]),
                        "source_index": int(catalog_indices[j]), "split": split,
                        "group": f"legacy_seed:{int(catalog_indices[j])}",
                        "label_origin": "analytic geometry MPB", "family": str(catalog_families[j])}
        signature = symmetry_signature(mask)
        if any(periodic_d4_equivalent(mask, masks[j]) for j in signatures.get(signature, [])):
            rejected["equivalent"] += 1
            continue
        different = np.flatnonzero(np.asarray(splits) != split)
        descriptors = np.asarray(reference_desc)[different]
        squared = np.sum((descriptors - candidate_desc[i]) ** 2, axis=1)
        possible = different[squared <= max_pixels + 1e-8]
        if any(aligned_hamming(mask, masks[j]) < separation for j in possible):
            rejected["cross_split_near"] += 1
            continue
        signatures.setdefault(signature, []).append(len(masks))
        if is_sparse and len(spectrum) > len(k_points):
            extra = spectrum[len(k_points):]
            additional_bounds[len(masks)] = (extra[:, :-1].max(axis=0), extra[:, 1:].min(axis=0))
            metadata["dense_edge_source"] = [{"probe": directory.name, "probe_index": local_index,
                                               "k_point_count": len(extra), "Wh_hash": row["Wh_hash"]}]
            spectrum = spectrum[:len(k_points)]
        masks.append(mask)
        bands.append(spectrum)
        splits.append(split)
        rows.append(metadata)
        reference_desc.append(candidate_desc[i])
        if is_sparse:
            accepted_sparse += 1
        else:
            accepted_catalog += 1
        if (i + 1) % 50 == 0:
            print(json.dumps({"checked": i + 1, "total": len(candidate_masks),
                              "accepted_sparse": accepted_sparse, "accepted_catalog": accepted_catalog,
                              "rejected": rejected}), flush=True)
    masks = np.asarray(masks)
    bands = np.asarray(bands)
    splits = np.asarray(splits)
    gap_lower = bands[:, :, :-1].max(axis=1)
    gap_upper = bands[:, :, 1:].min(axis=1)
    if base_bounds is not None:
        gap_lower[:len(retained_base)] = base_bounds[0][retained_base]
        gap_upper[:len(retained_base)] = base_bounds[1][retained_base]
    for index, (lower, upper) in additional_bounds.items():
        gap_lower[index] = np.maximum(gap_lower[index], lower)
        gap_upper[index] = np.minimum(gap_upper[index], upper)
    dense_updates = apply_edge_probes(masks, rows, gap_lower, gap_upper, edge_probe)
    groups: dict[str, str] = {}
    for row, split in zip(rows, splits):
        group = str(row.get("group", row["sample_id"]))
        if group in groups and groups[group] != split:
            raise ValueError(f"parameter neighborhood crosses splits: {group}")
        groups[group] = str(split)
    bounds = (gap_lower, gap_upper)
    targets = choose_development_targets(bands, splits, fixed_targets=fixed_targets, margin=margin,
                                         min_train=min_train, min_val=min_val, edge_bounds=bounds)
    if any(x is None for x in targets):
        support = [{"lower_band": i + 1, "target_frequency": frequency}
                   for i, frequency in enumerate(targets)]
    else:
        support = target_support(bands, splits, targets, margin=margin, min_train=min_train, min_val=min_val,
                                 edge_bounds=bounds)
        add_support_group_counts(support, bands, splits, targets, rows, margin=margin, edge_bounds=bounds)
        add_dense_support_counts(support, splits, targets, rows, bounds, margin=margin)
    output.mkdir(parents=True)
    np.savez_compressed(output / "geometry.npz", binary_mask=masks, bands=bands, split=splits,
                        original_index=np.arange(len(masks)), k_points=k_points,
                        gap_lower=gap_lower, gap_upper=gap_upper)
    manifest = {"schema": "multiband_conditional_dataset_v1",
                "pixel_fraction_bin_width": float(base_manifest.get("pixel_fraction_bin_width", .05)),
                "base_manifest_sha256": _hash(base / "manifest.json"),
                "solver_identity_sha256": base_manifest.get("solver_identity_sha256"),
                "sparse_manifest_sha256": {directory.name: _hash(directory / "manifest.json")
                                            for directory in sparse_dirs},
                "catalog_manifest_sha256": _hash(catalog / "manifest.json"),
                "accepted_sparse": accepted_sparse, "accepted_catalog": accepted_catalog,
                "dense_edge_updates": dense_updates,
                "base_invalid_morphology_removed": base_invalid,
                "rejected": rejected,
                "split_counts": {name: int(np.sum(splits == name)) for name in ("train", "val", "test")},
                "rows": rows}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    target_result = {"dataset_sha256": _hash(output / "geometry.npz"),
                     "target_frequencies": targets, "support": support,
                     "edge_margin": margin,
                     "minimum_train_structures": min_train, "minimum_validation_structures": min_val,
                     "status": "ready_to_freeze" if all(row.get("support_gate", False) for row in support)
                     else "support_gate_not_met",
                     "selection": "training and validation only",
                     "fixed_targets": fixed_targets or {}}
    (output / "targets.draft.json").write_text(json.dumps(target_result, indent=2), encoding="utf8")
    if target_result["status"] == "ready_to_freeze":
        frozen = dict(target_result, status="frozen")
        (output / "targets.json").write_text(json.dumps(frozen, indent=2), encoding="utf8")
    return {key: value for key, value in manifest.items() if key != "rows"} | {"targets": target_result}


def update_dense_edges(base: Path, edge_probe: list[Path], output: Path, *,
                       fixed_targets: dict[int, float], margin: float = .0005,
                       min_train: int = 20, min_val: int = 5) -> dict:
    """Add verified dense-BZ edges to an existing frozen geometry dataset."""
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf8"))
    with np.load(base / "geometry.npz") as data:
        masks, bands, splits = data["binary_mask"], data["bands"], data["split"]
        original, k_points = data["original_index"], data["k_points"]
        lower = data["gap_lower"] if "gap_lower" in data else bands[:, :, :-1].max(axis=1)
        upper = data["gap_upper"] if "gap_upper" in data else bands[:, :, 1:].min(axis=1)
    rows = [dict(manifest["rows"][int(index)]) for index in original]
    updates = apply_edge_probes(masks, rows, lower, upper, edge_probe)
    if not updates:
        raise ValueError("none of the dense probe structures matched the dataset")
    bounds = (lower, upper)
    targets = choose_development_targets(bands, splits, fixed_targets=fixed_targets, margin=margin,
                                         min_train=min_train, min_val=min_val, edge_bounds=bounds)
    if any(value is None for value in targets):
        support = [{"lower_band": i + 1, "target_frequency": frequency}
                   for i, frequency in enumerate(targets)]
    else:
        support = target_support(bands, splits, targets, margin=margin, min_train=min_train,
                                 min_val=min_val, edge_bounds=bounds)
        add_support_group_counts(support, bands, splits, targets, rows, margin=margin, edge_bounds=bounds)
        add_dense_support_counts(support, splits, targets, rows, bounds, margin=margin)
    audit_path = base / "isolation_audit.json"
    audit = None
    if audit_path.exists():
        from phc2d.data.multiband_manifest import mask_split_group_hash
        audit = json.loads(audit_path.read_text(encoding="utf8"))
        fingerprint = mask_split_group_hash(masks, splits, rows)
        if (not audit.get("passed") or audit.get("dataset_sha256") != _hash(base / "geometry.npz")
                or audit.get("mask_split_group_sha256") != fingerprint):
            raise ValueError("base geometry isolation audit does not match")
    output.mkdir(parents=True)
    np.savez_compressed(output / "geometry.npz", binary_mask=masks, bands=bands, split=splits,
                        original_index=np.arange(len(masks)), k_points=k_points,
                        gap_lower=lower, gap_upper=upper)
    manifest.update(schema="multiband_dense_edges_v1", parent_manifest_sha256=_hash(base / "manifest.json"),
                    dense_edge_updates=updates, rows=rows)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    target_result = {"dataset_sha256": _hash(output / "geometry.npz"),
                     "target_frequencies": targets, "support": support, "edge_margin": margin,
                     "minimum_train_structures": min_train, "minimum_validation_structures": min_val,
                     "status": "frozen" if len(support) == len(targets)
                        and all(row.get("support_gate", False) for row in support) else "support_gate_not_met",
                     "selection": "training and validation only", "fixed_targets": fixed_targets}
    (output / "targets.json").write_text(json.dumps(target_result, indent=2), encoding="utf8")
    if audit is not None:
        audit["dataset_sha256"] = _hash(output / "geometry.npz")
        audit["inherited_audit_sha256"] = _hash(audit_path)
        (output / "isolation_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf8")
    return {"dense_edge_updates": updates, "targets": target_result}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--sparse", type=Path, nargs="+")
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--edge-probe", type=Path, nargs="+")
    parser.add_argument("--update-edges", action="store_true")
    args = parser.parse_args()
    import yaml
    config = yaml.safe_load(args.config.read_text(encoding="utf8"))
    kwargs = {"fixed_targets": {4: config["target_band_4_5_frequency"]},
              "margin": config["target_margin"], "min_train": config["target_minimum_train_structures"],
              "min_val": config["target_minimum_validation_structures"]}
    if args.update_edges:
        if not args.edge_probe:
            parser.error("--update-edges requires --edge-probe")
        result = update_dense_edges(args.base, args.edge_probe, args.output, **kwargs)
    else:
        if not args.sparse or args.catalog is None:
            parser.error("assembly requires --sparse and --catalog")
        result = assemble(args.base, args.sparse, args.catalog, args.output,
                          edge_probe=args.edge_probe, **kwargs)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

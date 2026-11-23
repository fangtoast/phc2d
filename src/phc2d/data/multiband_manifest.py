"""Build an isolated geometry manifest for two-stage inverse experiments.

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

from phc2d.data.periodic_geometry import aligned_hamming, periodic_d4_equivalent, symmetry_signature


def _digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def mask_split_group_hash(masks: np.ndarray, splits: np.ndarray, rows: list[dict]) -> str:
    """Fingerprint all geometry and split/group information relevant to leakage."""
    digest = hashlib.sha256()
    data = np.ascontiguousarray(masks)
    digest.update(json.dumps({"shape": data.shape, "dtype": str(data.dtype)}).encode("utf8"))
    digest.update(data.tobytes())
    digest.update(json.dumps([str(value) for value in splits], separators=(",", ":")).encode("utf8"))
    digest.update(json.dumps([str(row.get("group", "")) for row in rows],
                             separators=(",", ":")).encode("utf8"))
    return digest.hexdigest()


def build_manifest(sources: list[Path], destination: Path, *, seed: int,
                   bin_width: float = 0.05) -> dict:
    """Deduplicate D4/translation-equivalent cells and isolate parameter blocks.

    Equivalent pixels retain one representative, including across parameter
    blocks. Only retained samples enter the split; the excluded duplicates
    are assigned their representative's split in the manifest. Old test
    identities are retained in the manifest; this is a new experiment-specific
    split and does not replace the original dataset splits.
    """
    import h5py
    if not sources or not 0 < bin_width <= 1:
        raise ValueError("sources and a positive bin width are required")
    if destination.exists():
        raise FileExistsError(destination)
    masks, rows, bands = [], [], []
    source_meta, reference_k = [], None
    for source in sources:
        with h5py.File(source, "r") as data:
            k = np.asarray(data["k_points"])
            if reference_k is not None and not np.array_equal(k, reference_k):
                raise ValueError("incompatible k-point grids")
            reference_k = k
            if "material_area_fraction_grid_64" not in data:
                raise ValueError("expected analytic full-cell area fraction")
            meta = {"path": str(source.resolve()), "sha256": _digest(source),
                    "source_split": "original test", "labels": "analytic geometry MPB"}
            source_meta.append(meta)
            for i in range(len(data["Wh"])):
                spec = json.loads(data["structure_json"][i])
                shape = str(spec["parameters"]["shape"])
                fraction = float(spec["parameters"]["air_fraction"])
                mask = (data["material_area_fraction_grid_64"][i] >= 0.5).astype(np.uint8)
                masks.append(mask)
                bands.append(data["Wh"][i])
                rows.append({"source": len(source_meta) - 1, "source_index": i,
                             "sample_id": data["sample_id"][i].decode(),
                             "family": shape, "air_fraction": fraction,
                             "parameter_block": [shape, int(np.floor(fraction / bin_width))]})
    masks = np.asarray(masks, dtype=np.uint8)
    bands = np.asarray(bands, dtype=np.float32)
    parent = np.arange(len(rows))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = int(parent[i])
        return i

    def union(i: int, j: int) -> None:
        a, b = find(i), find(j)
        if a != b:
            parent[b] = a

    blocks: dict[tuple, int] = {}
    signatures: dict[bytes, list[int]] = {}
    representative = np.arange(len(rows))
    for i, row in enumerate(rows):
        key = tuple(row["parameter_block"])
        if key in blocks:
            union(i, blocks[key])
        else:
            blocks[key] = i
        signature = symmetry_signature(masks[i])
        candidates = signatures.setdefault(signature, [])
        duplicate = next((j for j in candidates if periodic_d4_equivalent(masks[i], masks[j])), None)
        if duplicate is None:
            candidates.append(i)
        else:
            representative[i] = duplicate
    roots = np.array([find(i) for i in range(len(rows))])
    keep = representative == np.arange(len(rows))
    root_keys = {}
    for root in np.unique(roots[keep]):
        member_keys = sorted({tuple(rows[i]["parameter_block"]) for i in np.flatnonzero((roots == root) & keep)})
        digest = hashlib.sha256(f"{seed}:{member_keys}".encode()).digest()
        value = int.from_bytes(digest[:8], "big") / 2**64
        root_keys[int(root)] = ("train" if value < .8 else "val" if value < .9 else "test")
    splits = np.array([root_keys[int(roots[int(representative[i])])] for i in range(len(rows))])
    if any(not np.any(keep & (splits == name)) for name in ("train", "val", "test")):
        raise ValueError("parameter block grouping yielded an empty split")
    destination.mkdir(parents=True)
    for i, row in enumerate(rows):
        row.update(split=str(splits[i]), representative=int(representative[i]),
                   duplicate=not bool(keep[i]), group=int(roots[i]))
    np.savez_compressed(destination / "geometry.npz", binary_mask=masks[keep], bands=bands[keep],
                        split=splits[keep], original_index=np.flatnonzero(keep), k_points=reference_k)
    summary = {"schema": "multiband_geometry_manifest_v1", "sources": source_meta,
               "seed": seed, "air_fraction_block_width": bin_width,
               "input": len(rows), "unique": int(keep.sum()),
               "split_counts": {s: int(np.sum(keep & (splits == s))) for s in ("train", "val", "test")},
               "labels_warning": "analytic geometry labels are not 64x64 hard-pixel MPB labels",
               "rows": rows}
    (destination / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    return {key: value for key, value in summary.items() if key != "rows"}


def attach_hard_pixel_pilot(base: Path, pilot: Path, destination: Path) -> dict:
    """Add the prior neighborhood-isolated pilot and protect all held-out splits.

    Pilot assignments remain unchanged. A legacy air-fraction block touching
    multiple pilot splits is excluded; a block touching one pilot split follows
    it. Pilot D4/translation duplicates displace analytic legacy rasters.
    """
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf8"))
    with np.load(base / "geometry.npz") as data:
        masks, bands = data["binary_mask"], data["bands"]
        original, k_points = data["original_index"], data["k_points"]
    with np.load(pilot / "geometry.npz") as data:
        pilot_masks, pilot_ids, pilot_split = data["binary_mask"], data["sample_id"], data["split"]
        pilot_specs = data["structure_json"]
    from phc2d.data.full_cell_grid import build_full_bz_grid
    pilot_identity = json.loads((pilot / "labels" / "identity.json").read_text(encoding="utf8"))
    expected_points, _ = build_full_bz_grid(int(pilot_identity["grid_side"]))
    if (pilot_identity["solver"] != "hard_binary_grid_mpb"
            or pilot_identity["bands"] != bands.shape[-1]
            or not np.array_equal(k_points, expected_points)):
        raise ValueError("pilot solver protocol or k-point order differs from legacy data")
    pilot_bands = []
    pilot_rows = []
    block_splits: dict[tuple, set[str]] = {}
    width = manifest["air_fraction_block_width"]
    for i, sample_id in enumerate(pilot_ids):
        path = pilot / "labels" / "shards" / (str(sample_id) + ".npy")
        band = np.load(path)
        if band.shape != bands.shape[1:]:
            raise ValueError(f"incompatible pilot bands for {sample_id}")
        spec = json.loads(str(pilot_specs[i]))
        parameters = spec["parameters"]
        shape = str(parameters["shape"])
        fraction = float(parameters["air_fraction"])
        block = (shape, int(np.floor(fraction / width)))
        block_splits.setdefault(block, set()).add(str(pilot_split[i]))
        pilot_bands.append(band)
        pilot_rows.append({"source": "hard_pixel_pilot", "source_index": i,
                           "sample_id": str(sample_id), "family": shape,
                           "air_fraction": fraction, "parameter_block": list(block),
                           "split": str(pilot_split[i]), "duplicate": False,
                           "label_origin": "64x64 hard pixel MPB"})
    pilot_signatures: dict[bytes, list[int]] = {}
    for i, mask in enumerate(pilot_masks):
        candidates = pilot_signatures.setdefault(symmetry_signature(mask), [])
        if any(periodic_d4_equivalent(mask, pilot_masks[j]) for j in candidates):
            raise ValueError("pilot contains D4/translation-equivalent samples")
        candidates.append(i)
    keep, output_split = [], []
    conflicts, duplicates = 0, 0
    for position, index in enumerate(original):
        row = manifest["rows"][int(index)]
        allowed = block_splits.get(tuple(row["parameter_block"]), set())
        if len(allowed) > 1:
            conflicts += 1
            continue
        matches = pilot_signatures.get(symmetry_signature(masks[position]), [])
        if any(periodic_d4_equivalent(masks[position], pilot_masks[j]) for j in matches):
            duplicates += 1
            continue
        keep.append(position)
        output_split.append(next(iter(allowed)) if allowed else row["split"])
    keep = np.asarray(keep, dtype=np.int64)
    output_split = np.asarray(output_split)
    all_masks = np.concatenate([masks[keep], pilot_masks])
    all_bands = np.concatenate([bands[keep], np.asarray(pilot_bands)])
    all_split = np.concatenate([output_split, pilot_split])
    all_rows = []
    for pos, split in zip(keep, output_split):
        row = dict(manifest["rows"][int(original[pos])])
        row["split"] = str(split)
        row["label_origin"] = "analytic geometry MPB"
        all_rows.append(row)
    all_rows.extend(pilot_rows)
    if destination.exists():
        raise FileExistsError(destination)
    destination.mkdir(parents=True)
    np.savez_compressed(destination / "geometry.npz", binary_mask=all_masks, bands=all_bands,
                        split=all_split, original_index=np.arange(len(all_rows)), k_points=k_points)
    result = {"schema": "multiband_pilot_geometry_manifest_v1",
              "base_manifest_sha256": _digest(base / "manifest.json"),
              "pilot_geometry_sha256": _digest(pilot / "geometry.npz"),
              "pilot_shard_sha256": {str(x): _digest(pilot / "labels" / "shards" / (str(x) + ".npy"))
                                      for x in pilot_ids},
              "pilot_split_preserved": True, "legacy_block_conflicts_excluded": conflicts,
              "legacy_pilot_equivalent_excluded": duplicates,
              "split_counts": {s: int(np.sum(all_split == s)) for s in ("train", "val", "test")},
              "rows": all_rows}
    (destination / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return {key: value for key, value in result.items() if key not in ("rows", "pilot_shard_sha256")}


def isolate_by_pixel_fraction(base: Path, destination: Path, *, seed: int = 20261117,
                              bin_width: float = .05, separation: float = .005) -> dict:
    """Guarantee cross-split separation using invariant pixel-fill lower bounds.

    Legacy cells in the same material-fraction bin share one split. Values near
    bin boundaries are dropped; legacy cells near differently assigned pilot
    samples are also dropped. Pilot-to-pilot exceptions are checked exactly on
    the torus. This conservative grouping makes no assumption about family.
    """
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf8"))
    with np.load(base / "geometry.npz") as data:
        masks, bands, old_split = data["binary_mask"], data["bands"], data["split"]
        old_indices, points = data["original_index"], data["k_points"]
    rows = [manifest["rows"][int(index)] for index in old_indices]
    pilot = np.asarray([row.get("source") == "hard_pixel_pilot" for row in rows])
    fraction = masks.mean(axis=(1, 2))
    bins = np.floor(fraction / bin_width).astype(int)
    pilot_bins: dict[int, set[str]] = {}
    for i in np.flatnonzero(pilot):
        pilot_bins.setdefault(int(bins[i]), set()).add(str(old_split[i]))
    for i in np.flatnonzero(pilot):
        for j in np.flatnonzero(pilot & (old_split != old_split[i])
                                & (np.abs(fraction - fraction[i]) < separation)):
            if j < i and aligned_hamming(masks[i], masks[j]) < separation:
                raise ValueError("pilot has cross-split periodic near duplicates")
    remainder = fraction - bins * bin_width
    eligible_legacy = (~pilot) & (remainder >= separation) & (bin_width - remainder >= separation)
    free_bins = [int(b) for b in np.unique(bins[eligible_legacy]) if int(b) not in pilot_bins]
    counts = {b: int(np.sum(eligible_legacy & (bins == b))) for b in free_bins}
    ordered = sorted(free_bins, key=lambda b: (counts[b],
        hashlib.sha256(f"{seed}:pixel_fraction:{b}".encode()).digest()))
    if len(ordered) < 3:
        raise ValueError("too few independent fraction bins for train/validation/test")
    holdout_count = max(1, len(ordered) // 10)
    fraction_bin_split = {b: ("test" if i < holdout_count else
                              "val" if i < 2 * holdout_count else "train")
                          for i, b in enumerate(ordered)}
    keep, assigned = [], []
    excluded = {"bin_boundary": 0, "pilot_bin_conflict": 0, "pilot_fraction_guard": 0}
    for i, value in enumerate(fraction):
        if pilot[i]:
            keep.append(i)
            assigned.append(str(old_split[i]))
            continue
        remainder = value - bins[i] * bin_width
        if remainder < separation or bin_width - remainder < separation:
            excluded["bin_boundary"] += 1
            continue
        fixed = pilot_bins.get(int(bins[i]), set())
        if len(fixed) > 1:
            excluded["pilot_bin_conflict"] += 1
            continue
        split = next(iter(fixed)) if fixed else fraction_bin_split[int(bins[i])]
        if np.any(pilot & (old_split != split) & (np.abs(fraction - value) < separation)):
            excluded["pilot_fraction_guard"] += 1
            continue
        keep.append(i)
        assigned.append(split)
    keep = np.asarray(keep, dtype=np.int64)
    assigned = np.asarray(assigned)
    if any(not np.any(assigned == name) for name in ("train", "val", "test")):
        raise ValueError("fraction separation yielded an empty split")
    new_rows = []
    for index, split in zip(keep, assigned):
        row = dict(rows[index])
        row["split"] = str(split)
        row["pixel_material_fraction"] = float(fraction[index])
        row["group"] = (f"pilot:{split}:{row['family']}" if pilot[index]
                        else f"pixel_fraction_bin:{bins[index]}")
        new_rows.append(row)
    if destination.exists():
        raise FileExistsError(destination)
    destination.mkdir(parents=True)
    np.savez_compressed(destination / "geometry.npz", binary_mask=masks[keep], bands=bands[keep],
                        split=assigned, original_index=np.arange(len(keep)), k_points=points)
    result = {"schema": "multiband_pixel_fraction_isolation_v1",
              "base_manifest_sha256": _digest(base / "manifest.json"), "seed": seed,
              "pixel_fraction_bin_width": bin_width, "minimum_cross_split_hamming": separation,
              "legacy_fraction_bin_split": fraction_bin_split,
              "method": "invariant pixel fraction bound plus exact pilot periodic D4 audit",
              "excluded": excluded,
              "split_counts": {s: int(np.sum(assigned == s)) for s in ("train", "val", "test")},
              "rows": new_rows}
    (destination / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return {key: value for key, value in result.items() if key != "rows"}


def audit_isolation(dataset: Path, output: Path, *, separation: float = .005) -> dict:
    """Exhaustively audit exact duplicates and all potentially near cross-split pairs."""
    from phc2d.data.multiband_sparse import spectral_lower_bound

    if output.exists():
        raise FileExistsError(output)
    with np.load(dataset / "geometry.npz") as data:
        masks, splits = data["binary_mask"], data["split"]
        original = data["original_index"]
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf8"))
    groups, group_conflicts = {}, []
    for index, split in zip(original, splits):
        row = manifest["rows"][int(index)]
        if "group" not in row:
            continue
        group = str(row["group"])
        if group in groups and groups[group] != str(split):
            group_conflicts.append(group)
        else:
            groups[group] = str(split)
    fraction = masks.mean(axis=(1, 2))
    pixels = masks.shape[1] * masks.shape[2]
    descriptor = spectral_lower_bound(masks, bins=256 if pixels % 256 == 0 else pixels)
    order = np.argsort(fraction)
    signatures: dict[bytes, list[int]] = {}
    duplicates = []
    for i, mask in enumerate(masks):
        signature = symmetry_signature(mask)
        prior = next((j for j in signatures.get(signature, [])
                      if periodic_d4_equivalent(mask, masks[j])), None)
        if prior is None:
            signatures.setdefault(signature, []).append(i)
        else:
            duplicates.append([i, prior])
    close_pairs, exact_checks, violations = 0, 0, []
    for position, i in enumerate(order):
        for j in order[position + 1:]:
            if fraction[j] - fraction[i] >= separation:
                break
            if splits[i] == splits[j]:
                continue
            close_pairs += 1
            lower_bound = np.sum((descriptor[i] - descriptor[j]) ** 2)
            if lower_bound > separation * masks[i].size + 1e-8:
                continue
            exact_checks += 1
            distance = aligned_hamming(masks[i], masks[j])
            if distance < separation:
                violations.append([int(i), int(j), distance])
    result = {"dataset_sha256": _digest(dataset / "geometry.npz"), "samples": len(masks),
              "mask_split_group_sha256": mask_split_group_hash(
                  masks, splits, [manifest["rows"][int(i)] for i in original]),
              "minimum_cross_split_hamming": separation, "equal_fill_candidate_pairs": close_pairs,
              "spectral_filtered_exact_checks": exact_checks,
              "duplicates": duplicates, "cross_split_violations": violations,
              "group_conflicts": sorted(set(group_conflicts)),
              "passed": not duplicates and not violations and not group_conflicts}
    output.write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=20261117)
    parser.add_argument("--bin-width", type=float, default=.05)
    parser.add_argument("--attach-pilot", type=Path)
    parser.add_argument("--isolate-fraction", action="store_true")
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if args.audit:
        if len(args.sources) != 1:
            parser.error("audit requires one existing manifest directory")
        result = audit_isolation(args.sources[0], args.output)
    elif args.isolate_fraction:
        if len(args.sources) != 1:
            parser.error("fraction isolation requires one existing manifest directory")
        result = isolate_by_pixel_fraction(args.sources[0], args.output, seed=args.seed,
                                           bin_width=args.bin_width)
    elif args.attach_pilot:
        if len(args.sources) != 1:
            parser.error("attaching a pilot requires one existing manifest directory")
        result = attach_hard_pixel_pilot(args.sources[0], args.attach_pilot, args.output)
    else:
        result = build_manifest(args.sources, args.output, seed=args.seed, bin_width=args.bin_width)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()

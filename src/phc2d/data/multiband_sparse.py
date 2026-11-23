"""Create split-isolated perturbations around scarce bandgap seed cells.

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

from phc2d.data.periodic_geometry import (
    aligned_hamming, periodic_binary_offset, periodic_d4_equivalent, symmetry_signature,
)


def _generate_neighborhoods(bases, chosen, ids, *, variants_per_seed, seed, separation):
    rng = np.random.default_rng(seed)
    masks, splits, lineage, signatures = [], [], [], {}
    for group, base in enumerate(bases):
        split = ("train", "val")[group]
        created, attempts = 0, 0
        while created <= variants_per_seed and attempts < 10000:
            attempts += 1
            candidate = base.copy()
            if created:
                dilated = np.logical_or.reduce([np.roll(base, 1, axis=0), np.roll(base, -1, axis=0),
                    np.roll(base, 1, axis=1), np.roll(base, -1, axis=1)])
                eroded = np.logical_and.reduce([np.roll(base, 1, axis=0), np.roll(base, -1, axis=0),
                    np.roll(base, 1, axis=1), np.roll(base, -1, axis=1)])
                boundary = np.argwhere(dilated != eroded)
                y, x = boundary[int(rng.integers(len(boundary)))]
                yy, xx = np.indices(base.shape)
                dy = np.minimum(abs(yy - y), base.shape[0] - abs(yy - y))
                dx = np.minimum(abs(xx - x), base.shape[1] - abs(xx - x))
                radius = int(rng.integers(2, 7))
                area = dx * dx + dy * dy <= radius * radius
                candidate[area] = dilated[area] if rng.integers(2) else eroded[area]
            signature = symmetry_signature(candidate)
            if any(periodic_d4_equivalent(candidate, masks[j]) for j in signatures.get(signature, [])):
                continue
            if any(aligned_hamming(candidate, other) < separation for other in bases if other is not base):
                continue
            if any(aligned_hamming(candidate, prior) < separation
                   for prior, prior_split in zip(masks, splits) if prior_split != split):
                continue
            signatures.setdefault(signature, []).append(len(masks))
            masks.append(candidate)
            splits.append(split)
            lineage.append({"seed_index": chosen[group], "seed_sample_id": ids[group],
                            "split": split, "variant": created})
            created += 1
        if created != variants_per_seed + 1:
            raise ValueError(f"only generated {created} distinct variants for {ids[group]}")
    return masks, splits, lineage


def make_sparse_seeds(source: Path, output: Path, *, lower_band: int = 3,
                      min_width: float = .002, variants_per_seed: int = 40,
                      seed: int = 20261117, separation: float = .005,
                      catalog: Path | None = None,
                      validation_source_index: int | None = None) -> dict:
    """Select train/val seeds from original training split and perturb boundaries."""
    import h5py
    if output.exists():
        raise FileExistsError(output)
    with h5py.File(source, "r") as data:
        indices = np.asarray(data["idx_train"])
        spectra = np.asarray(data["Wh"])[indices]
        lo = spectra[:, :, lower_band - 1].max(axis=1)
        hi = spectra[:, :, lower_band].min(axis=1)
        if catalog is None:
            eligible = np.flatnonzero((hi - lo) >= min_width)
            eligible = eligible[np.argsort(-(hi - lo)[eligible])]
            if len(eligible) < 2:
                raise ValueError("need two independent train-source seeds")
            chosen = [int(indices[eligible[0]])]
            base0 = (data["material_weight_grid_64"][chosen[0]] >= .5).astype(np.uint8)
            for candidate in indices[eligible[1:]]:
                candidate = int(candidate)
                base1 = (data["material_weight_grid_64"][candidate] >= .5).astype(np.uint8)
                if aligned_hamming(base0, base1) >= separation:
                    chosen.append(candidate)
                    break
            if len(chosen) != 2:
                raise ValueError("no separated pair of eligible seed cells")
        else:
            with np.load(catalog / "catalog.npz") as curated:
                cb, cm, cs = curated["bands"], curated["binary_mask"], curated["split"]
                ci = curated["source_index"]
            low, high = cb[:, :, lower_band - 1].max(1), cb[:, :, lower_band].min(1)
            train = np.flatnonzero((cs == "train") & (high - low >= min_width))
            val = np.flatnonzero((cs == "val") & (high - low >= min_width))
            if validation_source_index is not None:
                val = val[ci[val] == validation_source_index]
            pairs = sorted(((min(high[a], high[b]) - max(low[a], low[b]), int(a), int(b))
                            for a in train for b in val), reverse=True)
            picked = next(((a, b) for width, a, b in pairs
                           if width > .001 and aligned_hamming(cm[a], cm[b]) >= separation), None)
            if picked is None:
                raise ValueError("no separated train/validation seed pair with overlapping gaps")
            a, b = picked
            chosen = [int(ci[a]), int(ci[b])]
            base0, base1 = cm[a].copy(), cm[b].copy()
            if not set(chosen).issubset(set(map(int, indices))):
                raise ValueError("catalog contains seeds outside original train split")
        ids = [data["sample_id"][i].decode() for i in chosen]
    bases = [base0, base1]
    masks, splits, lineage = _generate_neighborhoods(bases, chosen, ids,
        variants_per_seed=variants_per_seed, seed=seed, separation=separation)
    output.mkdir(parents=True)
    np.savez_compressed(output / "seeds_and_variants.npz", binary_mask=np.asarray(masks),
                        split=np.asarray(splits), seed=seed,
                        seed_index=np.asarray([r["seed_index"] for r in lineage]))
    np.savez_compressed(output / "base_seeds.npz", binary_mask=np.asarray(bases),
                        split=np.asarray(["train", "val"]), seed_index=np.asarray(chosen))
    source_hash = hashlib.sha256()
    with source.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            source_hash.update(block)
    result = {"source_sha256": source_hash.hexdigest(), "lower_band": lower_band,
              "candidate_source_split": "original train only", "min_width": min_width,
              "minimum_cross_seed_aligned_hamming": aligned_hamming(*bases),
              "seed": seed, "lineage": lineage}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return {k: v for k, v in result.items() if k != "lineage"}


def spectral_lower_bound(masks: np.ndarray, *, bins: int = 256) -> np.ndarray:
    """Invariant lower-bound embedding for periodic D4 aligned Hamming.

    Sorted Fourier magnitudes are invariant to translations and D4. Group
    averages contract Euclidean distance, so a distance larger than the square
    root of the Hamming count rules out a close match without false negatives.
    """
    values = np.asarray(masks)
    if values.ndim != 3 or values.shape[1] * values.shape[2] % bins:
        raise ValueError("expected [N,H,W] with pixel count divisible by bins")
    size = values.shape[1] * values.shape[2] // bins
    spectrum = np.sort(np.abs(np.fft.fft2(values, norm="ortho")).reshape(len(values), -1), axis=1)
    return spectrum.reshape(len(values), bins, size).mean(axis=2) * np.sqrt(size)


def select_legacy_catalog(source: Path, reference: Path, output: Path, *,
                          per_pair: int = 80, seed: int = 20261117,
                          min_width: float = .002, separation: float = .005,
                          locked_seed_splits: dict[int, str] | None = None) -> dict:
    """Select positive gaps from old train, rejecting cross-split near matches."""
    import h5py
    if output.exists():
        raise FileExistsError(output)
    rng = np.random.default_rng(seed)
    with np.load(reference / "geometry.npz") as data:
        reference_masks, reference_split, k_points = data["binary_mask"], data["split"], data["k_points"]
    with h5py.File(source, "r") as data:
        if not np.array_equal(k_points, data["k_points"][:]):
            raise ValueError("legacy and reference k-point order differs")
        indices = data["idx_train"][:]
        spectra = data["Wh"][:][indices]
        lower, upper = spectra[:, :, :-1].max(1), spectra[:, :, 1:].min(1)
        selected = set()
        for pair in range(spectra.shape[-1] - 1):
            possible = np.flatnonzero(upper[:, pair] - lower[:, pair] >= min_width)
            if len(possible) > per_pair:
                possible = rng.choice(possible, size=per_pair, replace=False)
            selected.update(map(int, possible))
        selected = sorted(selected)
        source_indices = indices[selected]
        masks = np.stack([(data["material_weight_grid_64"][i] >= .5).astype(np.uint8)
                          for i in source_indices])
        selected_bands = spectra[selected]
        ids = [data["sample_id"][i].decode() for i in source_indices]
        families = [data["family_id"][i].decode() for i in source_indices]
    locked_seed_splits = locked_seed_splits or {}
    assigned = []
    for source_index, identity in zip(source_indices, ids):
        if int(source_index) in locked_seed_splits:
            assignment = locked_seed_splits[int(source_index)]
            if assignment not in ("train", "val"):
                raise ValueError("locked seed splits must be train or val")
            assigned.append(assignment)
        else:
            value = int.from_bytes(hashlib.sha256(f"{seed}:{identity}".encode()).digest()[:8], "big") / 2**64
            assigned.append("train" if value < .8 else "val")
    assigned = np.asarray(assigned)
    descriptors = spectral_lower_bound(masks)
    reference_descriptors = spectral_lower_bound(reference_masks)
    retained = []
    rejected = []
    max_pixels = separation * masks.shape[1] * masks.shape[2]
    for i, mask in enumerate(masks):
        different = np.flatnonzero(reference_split != assigned[i])
        squared = np.sum((reference_descriptors[different] - descriptors[i]) ** 2, axis=1)
        candidates = different[squared <= max_pixels + 1e-8]
        conflict = any(aligned_hamming(mask, reference_masks[j]) < separation for j in candidates)
        if not conflict:
            previous = [j for j in retained if assigned[j] != assigned[i]
                        and np.sum((descriptors[j] - descriptors[i]) ** 2) <= max_pixels + 1e-8]
            conflict = any(aligned_hamming(mask, masks[j]) < separation for j in previous)
        (rejected if conflict else retained).append(i)
        if (i + 1) % 50 == 0:
            print(json.dumps({"checked": i + 1, "total": len(masks),
                              "retained": len(retained), "rejected": len(rejected)}), flush=True)
    retained = np.asarray(retained, dtype=np.int64)
    if output.exists():
        raise FileExistsError(output)
    output.mkdir(parents=True)
    np.savez_compressed(output / "catalog.npz", binary_mask=masks[retained],
                        bands=selected_bands[retained], split=assigned[retained],
                        source_index=source_indices[retained],
                        sample_id=np.asarray(ids)[retained], family=np.asarray(families)[retained],
                        k_points=k_points)
    source_hash = hashlib.sha256()
    with source.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            source_hash.update(block)
    result = {"source_sha256": source_hash.hexdigest(), "source_split": "original train only",
              "label_origin": "analytic geometry MPB", "input_candidates": len(masks),
              "retained": len(retained), "rejected_cross_split_near_match": len(rejected),
              "separation": separation, "per_pair": per_pair, "seed": seed,
              "source_indices": source_indices[retained].tolist()}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return {key: value for key, value in result.items() if key != "source_indices"}


def select_dense_edge_probe(sparse: Path, output: Path, *, per_split: int = 6,
                            remaining_from: Path | None = None, all_samples: bool = False) -> dict:
    """Freeze distinct training/validation structures for dense-BZ edge checks."""
    if output.exists():
        raise FileExistsError(output)
    with np.load(sparse / "seeds_and_variants.npz") as data:
        masks, split = data["binary_mask"], data["split"]
    records = json.loads((sparse / "variants_mpb" / "scores.json").read_text(encoding="utf8"))
    if all_samples:
        train = [int(row["sample_index"]) for row in records
                 if row["status"] == "computed" and split[row["sample_index"]] == "train"]
        val = [int(row["sample_index"]) for row in records
               if row["status"] == "computed" and split[row["sample_index"]] == "val"]
        chosen = [index for pair in zip(train, val) for index in pair]
        chosen.extend(train[len(val):])
        chosen.extend(val[len(train):])
    elif remaining_from is None:
        chosen = []
        for membership in ("train", "val"):
            candidates = [row for row in records if row["status"] == "computed"
                          and split[row["sample_index"]] == membership]
            # Seek the widest overlap across the two locked neighborhoods.
            candidates.sort(key=lambda row: (-row["gap"]["upper_edge_frequency"]
                              if membership == "train" else row["gap"]["lower_edge_frequency"]))
            chosen.extend(int(row["sample_index"]) for row in candidates[:per_split])
        if len(chosen) != 2 * per_split:
            raise ValueError("insufficient computed candidates in a development split")
    else:
        previous = json.loads((remaining_from / "selection.json").read_text(encoding="utf8"))
        actual_hash = hashlib.sha256((sparse / "seeds_and_variants.npz").read_bytes()).hexdigest()
        if previous["sparse_source_sha256"] != actual_hash:
            raise ValueError("previous probe refers to another sparse source")
        already = set(previous["candidate_indices"])
        chosen = [int(row["sample_index"]) for row in records
                  if row["status"] == "computed" and row["sample_index"] not in already]
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=masks[chosen],
                        split=split[chosen], sparse_index=np.asarray(chosen))
    result = {"sparse_source_sha256": hashlib.sha256(
        (sparse / "seeds_and_variants.npz").read_bytes()).hexdigest(),
        "sparse_source_name": sparse.name,
        "sparse_scores_sha256": hashlib.sha256(
            (sparse / "variants_mpb" / "scores.json").read_bytes()).hexdigest(),
        "candidate_indices": chosen, "selection_mode": "all" if all_samples else
            "remaining" if remaining_from is not None else "edge_extrema",
        "per_split": None if all_samples or remaining_from is not None else per_split}
    (output / "selection.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def make_offset_pilot(sparse: Path, output: Path, *, max_pixels: int = 3,
                      separation: float = .005) -> dict:
    """Explore periodic global material offsets around the two sparse seeds."""
    if output.exists():
        raise FileExistsError(output)
    with np.load(sparse / "base_seeds.npz") as data:
        bases, splits, ids = data["binary_mask"], data["split"], data["seed_index"]
    masks, memberships, source_ids, offsets = [], [], [], []
    signatures: dict[bytes, list[int]] = {}
    for base, split, identity in zip(bases, splits, ids):
        for pixels in range(-max_pixels, max_pixels + 1):
            if pixels == 0:
                continue
            mask = periodic_binary_offset(base, offset=pixels / base.shape[0]).astype(np.uint8)
            signature = symmetry_signature(mask)
            if any(periodic_d4_equivalent(mask, masks[i]) for i in signatures.get(signature, [])):
                continue
            if any(aligned_hamming(mask, old) < separation for old, old_split in zip(masks, memberships)
                   if old_split != split):
                continue
            signatures.setdefault(signature, []).append(len(masks))
            masks.append(mask)
            memberships.append(str(split))
            source_ids.append(int(identity))
            offsets.append(pixels)
    if not masks:
        raise ValueError("periodic offsets did not produce any distinct structures")
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=np.asarray(masks),
                        split=np.asarray(memberships), seed_index=np.asarray(source_ids),
                        offset_pixels=np.asarray(offsets))
    result = {"base_seed_sha256": hashlib.sha256((sparse / "base_seeds.npz").read_bytes()).hexdigest(),
              "count": len(masks), "offset_pixels": offsets, "minimum_cross_split_hamming": separation}
    (output / "selection.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def make_offset_neighborhood(pilot: Path, output: Path, *, variants_per_seed: int = 32,
                             seed: int = 20261123, separation: float = .005) -> dict:
    """Expand the best measured common-gap offset pair without crossing splits."""
    if output.exists():
        raise FileExistsError(output)
    source = pilot / "candidates.npz"
    identity = json.loads((pilot / "mpb" / "identity.json").read_text(encoding="utf8"))
    if identity["source_sha256"] != hashlib.sha256(source.read_bytes()).hexdigest():
        raise ValueError("offset MPB results do not match the candidate pool")
    with np.load(source) as data:
        masks, splits, ids, offsets = (data["binary_mask"], data["split"], data["seed_index"],
                                       data["offset_pixels"])
    records = json.loads((pilot / "mpb" / "scores.json").read_text(encoding="utf8"))
    from phc2d.solvers.mpb_parallel import hash_array
    if len(records) != len(masks):
        raise ValueError("offset MPB results are incomplete")
    for i, row in enumerate(records):
        if row["sample_index"] != i or row["status"] != "computed":
            continue
        spectrum = np.load(pilot / "mpb" / "shards" / f"candidate_{i:04d}.npy")
        physics = row.get("solve_metadata", {})
        if (hash_array(masks[i]) != row["rho_hash"] or hash_array(spectrum) != row["Wh_hash"]
                or physics.get("solver_backend") != "meep.mpb.ModeSolver"
                or physics.get("geometry_convention") != "periodic_binary_pixel_cells_v1"
                or physics.get("polarization") != "TE"):
            raise ValueError("offset MPB shard identity or solver metadata mismatch")
    train = [x for x in records if x["status"] == "computed" and splits[x["sample_index"]] == "train"]
    val = [x for x in records if x["status"] == "computed" and splits[x["sample_index"]] == "val"]
    pairs = []
    for a in train:
        for b in val:
            lower = max(a["gap"]["lower_edge_frequency"], b["gap"]["lower_edge_frequency"])
            upper = min(a["gap"]["upper_edge_frequency"], b["gap"]["upper_edge_frequency"])
            pairs.append((upper - lower, lower, upper, a["sample_index"], b["sample_index"]))
    pairs.sort(reverse=True)
    picked = next((item for item in pairs if item[0] > .001
                   and aligned_hamming(masks[item[3]], masks[item[4]]) >= separation), None)
    if picked is None:
        raise ValueError("no offset seed pair has a common gap with the required margin")
    _, lower, upper, train_index, val_index = picked
    indices = [train_index, val_index]
    bases = [masks[i] for i in indices]
    chosen = [int(ids[i]) for i in indices]
    names = [f"offset_seed_{int(ids[i])}_{int(offsets[i])}" for i in indices]
    generated, memberships, lineage = _generate_neighborhoods(
        bases, chosen, names, variants_per_seed=variants_per_seed, seed=seed, separation=separation)
    output.mkdir(parents=True)
    np.savez_compressed(output / "seeds_and_variants.npz", binary_mask=np.asarray(generated),
                        split=np.asarray(memberships), seed=seed,
                        seed_index=np.asarray([row["seed_index"] for row in lineage]))
    np.savez_compressed(output / "base_seeds.npz", binary_mask=np.asarray(bases),
                        split=np.asarray(["train", "val"]), seed_index=np.asarray(chosen))
    result = {"offset_pilot_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
              "offset_scores_sha256": hashlib.sha256((pilot / "mpb" / "scores.json").read_bytes()).hexdigest(),
              "lower_band": 3, "source_indices": indices,
              "source_offsets_pixels": [int(offsets[i]) for i in indices],
              "suggested_target": (lower + upper) / 2, "lineage": lineage}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return {key: value for key, value in result.items() if key != "lineage"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--variants-per-seed", type=int, default=40)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--lower-band", type=int, default=3)
    parser.add_argument("--validation-source-index", type=int)
    parser.add_argument("--locked-seeds", type=Path)
    parser.add_argument("--dense-probe", type=Path)
    parser.add_argument("--remaining-from", type=Path)
    parser.add_argument("--all-samples", action="store_true")
    parser.add_argument("--offset-pilot", type=Path)
    parser.add_argument("--offset-neighborhood", type=Path)
    args = parser.parse_args()
    if args.offset_neighborhood:
        print(json.dumps(make_offset_neighborhood(args.offset_neighborhood, args.output,
            variants_per_seed=args.variants_per_seed), indent=2), flush=True)
        return
    if args.offset_pilot:
        print(json.dumps(make_offset_pilot(args.offset_pilot, args.output), indent=2), flush=True)
        return
    if args.dense_probe:
        print(json.dumps(select_dense_edge_probe(args.dense_probe, args.output,
            remaining_from=args.remaining_from, all_samples=args.all_samples), indent=2), flush=True)
        return
    locks = None
    if args.locked_seeds:
        entries = json.loads(args.locked_seeds.read_text(encoding="utf8"))["lineage"]
        locks = {int(item["seed_index"]): str(item["split"]) for item in entries}
    result = (select_legacy_catalog(args.source, args.reference, args.output, locked_seed_splits=locks)
              if args.reference else make_sparse_seeds(args.source, args.output,
                  variants_per_seed=args.variants_per_seed, lower_band=args.lower_band,
                  catalog=args.catalog, validation_source_index=args.validation_source_index))
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()

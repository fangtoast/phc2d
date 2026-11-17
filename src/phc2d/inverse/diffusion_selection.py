"""Freeze diverse binary candidates for an equal-budget MPB pilot.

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

from phc2d.inverse.morphology import periodic_binary_geometry_metrics
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def generate_random_baseline(output: Path, seed: int) -> Path:
    """Draw an independent balanced 128-candidate analytic geometry pool."""
    from phc2d.data.generative_geometry import FAMILIES, generate_pilot_dataset

    identity = {"seed": seed, "bases_per_family": 50, "views_per_base": 1}
    if output.exists():
        identity_path = output / "identity.json"
        if not identity_path.exists() or json.loads(identity_path.read_text(encoding="utf-8")) != identity:
            raise ValueError("random baseline resume identity does not match")
    else:
        output.mkdir(parents=True)
        temporary_identity = output / "identity.tmp"
        temporary_identity.write_text(json.dumps(identity, indent=2), encoding="utf-8")
        temporary_identity.replace(output / "identity.json")
    pool = output / "random_pool.npz"
    if not pool.exists():
        temporary_pool = output / "random_pool.tmp"
        temporary_pool.unlink(missing_ok=True)
        generate_pilot_dataset(temporary_pool, seed=seed, bases_per_family=50, views_per_base=1)
        temporary_pool.replace(pool)
    path = output / "random_candidates.npz"
    if path.exists():
        return path
    rng = np.random.default_rng(seed + 1)
    with np.load(pool, allow_pickle=False) as data:
        family = data["family_id"].astype(str)
        selected = np.concatenate([
            rng.choice(np.flatnonzero(family == name), size=43 if index < 2 else 42, replace=False)
            for index, name in enumerate(FAMILIES)
        ])
        selected = rng.permutation(selected)
        payload = {key: data[key][selected] for key in ("binary_mask", "sample_id", "family_id", "structure_json", "base_fingerprint")}
    temporary = output / "random_candidates.tmp"
    with temporary.open("wb") as stream:
        np.savez_compressed(stream, **payload, source_index=selected, seed=seed,
                            source_sha256=hashlib.sha256(pool.read_bytes()).hexdigest())
    temporary.replace(path)
    return path


def _nearest_training_distances(candidates: np.ndarray, training: np.ndarray) -> np.ndarray:
    packed_train = np.packbits(training.reshape(len(training), -1), axis=1)
    packed_candidates = np.packbits(candidates.reshape(len(candidates), -1), axis=1)
    bitcounts = np.asarray([int(value).bit_count() for value in range(256)], dtype=np.uint8)
    distances = []
    for candidate in packed_candidates:
        hamming = bitcounts[np.bitwise_xor(packed_train, candidate)].sum(axis=1)
        distances.append(float(hamming.min()) / candidates[0].size)
    return np.asarray(distances)


def freeze_candidates(source_path: Path, training_path: Path, output: Path, budget: int, *,
                      min_component_pixels: int = 0) -> dict:
    """Audit all masks and freeze a deterministic diversity-spread subset."""
    if budget <= 0:
        raise ValueError("budget must be positive")
    source_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
    training_hash = hashlib.sha256(training_path.read_bytes()).hexdigest()
    identity = {"source_sha256": source_hash, "training_sha256": training_hash, "budget": budget}
    if min_component_pixels:
        identity["min_component_pixels"] = min_component_pixels
    if min_component_pixels < 0:
        raise ValueError("min_component_pixels must be non-negative")
    if output.exists():
        identity_path = output / "identity.json"
        if not identity_path.exists() or json.loads(identity_path.read_text(encoding="utf-8")) != identity:
            raise ValueError("selection resume identity does not match")
        if (output / "selected.npz").is_file() and (output / "selection.json").is_file():
            return json.loads((output / "selection.json").read_text(encoding="utf-8"))
    else:
        output.mkdir(parents=True)
        temporary_identity = output / "identity.tmp"
        temporary_identity.write_text(json.dumps(identity, indent=2), encoding="utf-8")
        temporary_identity.replace(output / "identity.json")
    with np.load(source_path, allow_pickle=False) as data:
        masks = np.asarray(data["binary_mask"])
    with np.load(training_path, allow_pickle=False) as data:
        training = np.asarray(data["binary_mask"])[np.asarray(data["idx_train"], dtype=np.int64)]
    if masks.ndim != 3 or masks.shape[1:] != training.shape[1:] or masks.shape[1] != masks.shape[2]:
        raise ValueError("candidate and training masks must have matching square shapes")
    if not np.isin(masks, (0, 1)).all() or not np.isin(training, (0, 1)).all():
        raise ValueError("candidate and training masks must be binary")
    if not len(masks) or not len(training):
        raise ValueError("candidate and training masks must be nonempty")
    masks = masks.astype(np.uint8)
    nearest = _nearest_training_distances(masks, training)
    signature_groups: dict[bytes, list[int]] = {}
    rows = []
    eligible = []
    for index, mask in enumerate(masks):
        fill = float(mask.mean())
        digest = hashlib.sha256(np.ascontiguousarray(mask).tobytes()).hexdigest()
        signature = symmetry_signature(mask)
        duplicate = next((prior for prior in signature_groups.get(signature, []) if periodic_d4_equivalent(mask, masks[prior])), None)
        signature_groups.setdefault(signature, []).append(index)
        valid = 0.05 <= fill <= 0.95
        morphology = periodic_binary_geometry_metrics(mask, opening_radius_pixels=1)
        if min_component_pixels:
            for phase in ("material", "void"):
                areas = morphology[phase]["component_areas_over_lattice_squared"]
                valid = valid and bool(areas) and min(areas) * mask.size >= min_component_pixels
        rows.append({"candidate_id": f"candidate_{index:04d}", "source_index": index, "geometry_hash": digest, "fill_fraction": fill, "nearest_training_hamming": float(nearest[index]), "valid": valid, "duplicate_of": duplicate, "morphology": morphology, "selected": False})
        if valid and duplicate is None:
            eligible.append(index)
    # Farthest-point ordering is deterministic and uses the same rule for all methods.
    selected = []
    if eligible:
        selected.append(eligible.pop(0))
    while eligible and len(selected) < budget:
        eligible_array = np.asarray(eligible)
        candidates = masks[eligible_array].reshape(len(eligible), -1)
        selected_masks = masks[np.asarray(selected)].reshape(len(selected), -1)
        minimum = np.min(np.mean(candidates[:, None, :] != selected_masks[None, :, :], axis=2), axis=1)
        selected.append(eligible.pop(int(np.argmax(minimum))))
    for index in selected:
        rows[index]["selected"] = True
    with (output / "selected.tmp").open("wb") as stream:
        np.savez_compressed(stream, binary_mask=masks[selected], source_index=np.asarray(selected), candidate_id=np.asarray([rows[i]["candidate_id"] for i in selected]), geometry_hash=np.asarray([rows[i]["geometry_hash"] for i in selected]))
    (output / "selected.tmp").replace(output / "selected.npz")
    validity_rule = "binary_and_fill_fraction_0.05_to_0.95"
    if min_component_pixels:
        validity_rule += f"_and_min_component_{min_component_pixels}_pixels"
    result = {"source_sha256": source_hash, "training_sha256": training_hash, "budget": budget, "selection_rule": "valid_unique_farthest_hamming", "validity_rule": validity_rule, "duplicate_rule": "periodic_translation_and_square_D4", "nearest_training_metric": "aligned_raster_hamming", "candidate_count": len(masks), "selected_count": len(selected), "selected_indices": selected, "candidates": rows}
    (output / "selection.tmp").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (output / "selection.tmp").replace(output / "selection.json")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--training-data", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--budget", type=int, default=20)
    parser.add_argument("--min-component-pixels", type=int, default=0)
    parser.add_argument("--random-baseline", action="store_true")
    parser.add_argument("--seed", type=int, default=20261118)
    args = parser.parse_args()
    if args.random_baseline:
        print(generate_random_baseline(args.output, args.seed))
        return
    if args.source is None or args.training_data is None:
        parser.error("--source and --training-data are required for candidate selection")
    result = freeze_candidates(args.source, args.training_data, args.output, args.budget,
                               min_component_pixels=args.min_component_pixels)
    print(json.dumps({"candidate_count": result["candidate_count"], "selected_count": result["selected_count"]}))


if __name__ == "__main__":
    main()

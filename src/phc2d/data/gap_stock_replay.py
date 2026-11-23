"""Select archived positive-gap masks for a traceable development replay."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def prepare(inventory: Path, validation_pool: Path, output: Path, *, targets,
            per_target: int, seed: int, excluded_manifests: list[Path] | None = None,
            excluded_verified: Path | None = None, tolerance: float = 0.) -> dict:
    """Freeze distinct historical mothers, excluding the predictor validation pool."""
    import h5py

    if output.exists():
        raise FileExistsError(output)
    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and nonnegative")
    if per_target < 1 or not targets or any(pair < 1 or not np.isfinite(frequency)
                                             for pair, frequency in targets):
        raise ValueError("positive per-target count and targets are required")
    validation = json.loads((validation_pool / "manifest.json").read_text(encoding="utf8"))
    if file_sha256(validation_pool / "pool.npz") != validation["pool_sha256"]:
        raise ValueError("validation pool identity mismatch")
    with np.load(validation_pool / "pool.npz") as data:
        validation_index = data["split"] == "validation"
        held_out = set(zip(data["source"][validation_index].astype(str),
                           data["source_row"][validation_index].astype(int)))
        validation_masks = data["binary_mask"][validation_index]
    rng = np.random.default_rng(seed)
    used, masks, signatures, selections = set(), [], {}, []
    for mask in validation_masks:
        signature = symmetry_signature(mask)
        signatures.setdefault(signature, []).append(len(masks))
        masks.append(mask)
    if excluded_verified is not None:
        with h5py.File(excluded_verified, 'r') as h:
            for group in h.values():
                mask = group['binary_mask'][:]
                signatures.setdefault(symmetry_signature(mask), []).append(len(masks))
                masks.append(mask)
    exclusions = []
    for path in excluded_manifests or []:
        prior = json.loads(path.read_text(encoding="utf8"))
        exclusions.append({"path": path.as_posix(), "sha256": file_sha256(path)})
        for row in prior['candidates']:
            if 'source' in row and 'source_row' in row:
                used.add((row['source'], int(row['source_row'])))
            mask_path = path.parent / f"candidate_{int(row['index']):04d}.npy"
            mask = np.load(mask_path, allow_pickle=False)
            if hashlib.sha256(np.ascontiguousarray(mask).tobytes()).hexdigest() != row['mask_sha256']:
                raise ValueError('excluded candidate identity mismatch')
            signatures.setdefault(symmetry_signature(mask), []).append(len(masks))
            masks.append(mask)
    with h5py.File(inventory, "r") as h:
        for pair, frequency in targets:
            candidates = []
            for source, group in h["sources"].items():
                if pair >= group["lower"].shape[1] + 1:
                    raise ValueError("target band is absent from inventory")
                lower, upper = group["lower"][:, pair - 1], group["upper"][:, pair - 1]
                margin = np.minimum(frequency - lower, upper - frequency)
                for index in np.flatnonzero((lower < upper) & (margin > -tolerance)):
                    source_row = int(group["source_row"][index])
                    if (source, source_row) not in held_out:
                        candidates.append((source, int(index), source_row))
            rng.shuffle(candidates)
            rows, selected_masks = [], []
            for source, index, source_row in candidates:
                if (source, source_row) in used:
                    continue
                group = h["sources"][source]
                mask = (group["material_grid"][index] >= .5).astype(np.uint8)
                signature = symmetry_signature(mask)
                if not mask.any() or mask.all() or any(periodic_d4_equivalent(mask, masks[j])
                                                        for j in signatures.get(signature, [])):
                    continue
                signatures.setdefault(signature, []).append(len(masks))
                masks.append(mask)
                used.add((source, source_row))
                rows.append({"index": len(rows), "sample_id": group["sample_id"].asstr()[index],
                             "source": source, "source_row": source_row, "split": "development",
                             "mask_key": hash_raster_content(mask, material_kind="binary"),
                             "mask_sha256": hashlib.sha256(mask.tobytes()).hexdigest()})
                selected_masks.append(mask)
                if len(rows) == per_target:
                    break
            if len(rows) != per_target:
                raise ValueError(f"insufficient distinct masks for B{pair} / {frequency}")
            selections.append((pair, frequency, rows, selected_masks))
    output.mkdir(parents=True)
    summary = {"inventory_sha256": file_sha256(inventory), "validation_pool_sha256": validation["pool_sha256"],
               "seed": seed, "frequency_tolerance": tolerance, "excluded_manifests": exclusions,
               "excluded_verified_sha256": file_sha256(excluded_verified) if excluded_verified else None,
               "groups": []}
    for pair, frequency, rows, selected_masks in selections:
        name = f"b{pair}_{frequency:.3f}".replace(".", "_")
        folder = output / name
        folder.mkdir()
        for i, mask in enumerate(selected_masks):
            np.save(folder / f"candidate_{i:04d}.npy", mask, allow_pickle=False)
        manifest = {"lower_band": pair, "frequency": frequency, "candidates": rows,
                    "inventory_sha256": summary["inventory_sha256"]}
        (folder / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
        summary["groups"].append({"directory": name, "lower_band": pair, "frequency": frequency,
                                  "count": len(rows), "manifest_sha256": file_sha256(folder / "manifest.json")})
    (output / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    return summary


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', type=Path, required=True)
    parser.add_argument('--validation-pool', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--target', action='append', required=True, help='one-based pair:frequency')
    parser.add_argument('--per-target', type=int, required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--exclude-manifest', type=Path, action='append', default=[])
    parser.add_argument('--exclude-verified', type=Path)
    parser.add_argument('--tolerance', type=float, default=0.)
    args = parser.parse_args()
    targets = [(int(item.split(':')[0]), float(item.split(':')[1])) for item in args.target]
    result = prepare(args.inventory, args.validation_pool, args.output, targets=targets,
                     per_target=args.per_target, seed=args.seed, excluded_manifests=args.exclude_manifest,
                     excluded_verified=args.exclude_verified, tolerance=args.tolerance)
    print(json.dumps({'groups': result['groups']}))


if __name__ == '__main__':
    main()

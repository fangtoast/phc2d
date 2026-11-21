"""Augment an offline pool with labelled rare-condition examples before replay."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def enrich(base: Path, inventory: Path, output: Path, *, seed: int = 20261122) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf8"))
    if file_sha256(base / "pool.npz") != manifest["pool_sha256"]:
        raise ValueError("base pool identity mismatch")
    with np.load(base / "pool.npz") as data:
        masks, lower, upper = list(data["binary_mask"]), list(data["lower"]), list(data["upper"])
        split, source_rows, ids = list(data["split"]), list(data["source_row"]), list(data["sample_id"])
        points = data["k_points"]
    sources = ["F50"] * len(ids)
    signatures = {}
    for i, mask in enumerate(masks):
        signatures.setdefault(symmetry_signature(mask), []).append(i)
    chosen = []
    rng = np.random.default_rng(seed)
    # Old splits are source provenance. F10 validation is available to the new
    # development pool, while the final validation remains group isolated.
    requests = [
        (3, .46, "initial", "F10", "train", 1),
        (3, .46, "pool", "F50", "train", 2),
        (3, .46, "validation", "F50", "val", 1),
        (3, .49, "initial", "F50", "train", 1),
        (3, .49, "pool", "F10", "val", 1),
        (3, .49, "validation", "F50", "val", 1),
        (4, .57, "initial", "F50", "train", 8),
        (4, .57, "pool", "F50", "train", 16),
    ]
    with h5py.File(inventory, "r") as h:
        if not np.array_equal(points, h["k_points"][:]):
            raise ValueError("k-point grid mismatch")
        for band, frequency, destination, source, old_split, count in requests:
            g = h["sources"][source]
            lo, hi = g["lower"][:, band - 1], g["upper"][:, band - 1]
            old = g["source_split"].asstr()[:]
            eligible = np.flatnonzero((lo < frequency) & (frequency < hi) & (old == old_split))
            added = 0
            for i in rng.permutation(eligible):
                i = int(i)
                mask = (g["material_grid"][i] >= .5).astype(np.uint8)
                signature = symmetry_signature(mask)
                if any(periodic_d4_equivalent(mask, masks[j]) for j in signatures.get(signature, [])):
                    continue
                signatures.setdefault(signature, []).append(len(masks))
                masks.append(mask)
                lower.append(g["lower"][i])
                upper.append(g["upper"][i])
                split.append(destination)
                source_rows.append(int(g["source_row"][i]))
                ids.append(g["sample_id"].asstr()[i])
                sources.append(source)
                chosen.append({"source": source, "source_row": source_rows[-1], "split": destination,
                               "lower_band": band, "frequency": frequency})
                added += 1
                if added == count:
                    break
            if added != count:
                raise ValueError(f"insufficient unique examples for {source} {band} {frequency} {destination}")
    output.mkdir(parents=True)
    np.savez_compressed(output / "pool.npz", binary_mask=np.asarray(masks), lower=np.asarray(lower),
                        upper=np.asarray(upper), split=np.asarray(split), source_row=np.asarray(source_rows),
                        sample_id=np.asarray(ids), source=np.asarray(sources), k_points=points)
    result = {"source_pool_sha256": manifest["pool_sha256"], "inventory_sha256": file_sha256(inventory),
              "pool_sha256": file_sha256(output / "pool.npz"), "seed": seed, "added": chosen,
              "geometry": manifest["geometry"],
              "selection": "known rare positives added using labels before frozen replay; enriched benchmark",
              "deduplication": manifest["deduplication"]}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(enrich(args.base, args.inventory, args.output)))


if __name__ == "__main__":
    main()

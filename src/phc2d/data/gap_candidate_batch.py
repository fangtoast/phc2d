"""Build a traceable B3 gap-search pilot from existing and independent geometries."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_binary_offset, periodic_d4_equivalent, symmetry_signature


def make_candidates(inventory: Path, shortlist: Path, output: Path, *, seed: int = 20261121) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    records = list(csv.DictReader(shortlist.open(encoding="utf-8-sig", newline="")))
    digest = file_sha256(inventory)
    possible = [row for row in records if row["role"] == "open_gap_parent_candidate"
                and (row["source"], int(row["source_row"])) not in {("F10", 2755), ("F10", 5155)}]
    if any(row["inventory_sha256"] != digest for row in possible):
        raise ValueError("inventory identity mismatch")
    rng = np.random.default_rng(seed)
    masks, rows, signatures, used = [], [], {}, set()

    def add(mask, metadata):
        mask = np.asarray(mask, dtype=np.uint8)
        signature = symmetry_signature(mask)
        if not mask.any() or mask.all() or any(
                periodic_d4_equivalent(mask, masks[i]) for i in signatures.get(signature, [])):
            return False
        signatures.setdefault(signature, []).append(len(masks))
        metadata["mask_key"] = hash_raster_content(mask, material_kind="binary")
        rows.append(metadata)
        masks.append(mask)
        return True

    with h5py.File(inventory, "r") as h:
        for frequency in (.46, .49):
            ranked = sorted(possible, key=lambda r: min(frequency - float(r["lower_81"]),
                            float(r["upper_81"]) - frequency), reverse=True)
            count = 0
            for item in ranked:
                identity = (item["source"], int(item["source_row"]))
                if identity in used:
                    continue
                g = h["sources"][identity[0]]
                index = int(item["inventory_row"])
                if int(g["source_row"][index]) != identity[1]:
                    raise ValueError("mother structure identity mismatch")
                base = (g["material_grid"][index] >= .5).astype(np.uint8)
                if hash_raster_content(base, material_kind="binary") != item["mask_key"]:
                    raise ValueError("mother mask identity mismatch")
                for offset in rng.permutation([-2, -1, 1, 2]):
                    candidate = periodic_binary_offset(base, offset=float(offset) / base.shape[0])
                    if add(candidate, {"proposal": "periodic_offset", "source": identity[0],
                                       "source_row": identity[1], "parent_mask_key": item["mask_key"],
                                       "offset_pixels": int(offset), "focus_frequency": frequency}):
                        count += 1
                        used.add(identity)
                        break
                if count == 8:
                    break
            if count != 8:
                raise ValueError("insufficient distinct mother structures")

    side = masks[0].shape[0]
    yy, xx = (np.indices((side, side)) + .5) / side
    for frequency in (.46, .49):
        count = 0
        while count < 8:
            field = np.zeros((side, side))
            for mx in range(4):
                for my in range(-3, 4):
                    if (mx == 0 and my <= 0) or mx * mx + my * my > 9:
                        continue
                    a, b = rng.normal(size=2)
                    phase = 2 * np.pi * (mx * xx + my * yy)
                    field += (a * np.cos(phase) + b * np.sin(phase)) / np.hypot(mx, my)
            fraction = float(rng.uniform(.4, .7))
            mask = field >= np.quantile(field, 1 - fraction)
            if add(mask, {"proposal": "independent_periodic_field", "material_fraction": fraction,
                          "focus_frequency": frequency}):
                count += 1
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=np.asarray(masks))
    for index, row in enumerate(rows):
        row["index"] = index
        row["sample_id"] = f"candidate_{index:04d}"
        row["split"] = "development"
    result = {"inventory_sha256": digest, "shortlist_sha256": file_sha256(shortlist),
              "candidate_sha256": file_sha256(output / "candidates.npz"), "seed": seed,
              "candidates": rows}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--shortlist", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=20261121)
    args = parser.parse_args()
    result = make_candidates(args.inventory, args.shortlist, args.output, seed=args.seed)
    print(json.dumps({"count": len(result["candidates"]), "sha256": result["candidate_sha256"]}))


if __name__ == "__main__":
    main()

"""Propose lineage-traceable offsets for three sparse adjacent band pairs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_binary_offset, periodic_d4_equivalent, symmetry_signature


def build(inventory: Path, validation_pool: Path, output: Path, *, per_target: int = 16,
          seed: int = 20261125) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((validation_pool / "manifest.json").read_text(encoding="utf8"))
    if file_sha256(validation_pool / "pool.npz") != manifest["pool_sha256"]:
        raise ValueError("validation pool identity mismatch")
    with np.load(validation_pool / "pool.npz") as data:
        excluded = set(zip(data["source"][data["split"] == "validation"],
                           data["source_row"][data["split"] == "validation"]))
    targets = [(2, .40), (2, .42), (5, .64), (5, .66), (6, .67), (6, .70)]
    rng = np.random.default_rng(seed)
    masks, rows, used, signatures = [], [], set(), {}
    with h5py.File(inventory, "r") as h:
        groups = h["sources"]
        for pair, frequency in targets:
            ranked = []
            for source, group in groups.items():
                lower = group["lower"][:, pair - 1].astype(float)
                upper = group["upper"][:, pair - 1].astype(float)
                for i in np.flatnonzero((lower < frequency) & (frequency < upper)):
                    ranked.append((float(min(frequency - lower[i], upper[i] - frequency)),
                                   source, int(i), int(group["source_row"][i])))
            ranked.sort(reverse=True)
            accepted = 0
            for _, source, i, source_row in ranked:
                identity = (source, source_row)
                if identity in used or identity in excluded:
                    continue
                group = groups[source]
                base = (group["material_grid"][i] >= .5).astype(np.uint8)
                for pixels in rng.permutation([-2, -1, 1, 2]):
                    candidate = periodic_binary_offset(base, offset=float(pixels) / base.shape[0]).astype(np.uint8)
                    signature = symmetry_signature(candidate)
                    if (not candidate.any() or candidate.all() or any(
                            periodic_d4_equivalent(candidate, masks[j]) for j in signatures.get(signature, []))):
                        continue
                    signatures.setdefault(signature, []).append(len(masks))
                    rows.append({"index": len(rows), "sample_id": f"candidate_{len(rows):04d}",
                                 "proposal": "periodic_offset", "source": source, "source_row": source_row,
                                 "parent_mask_key": hash_raster_content(base, material_kind="binary"),
                                 "mask_key": hash_raster_content(candidate, material_kind="binary"),
                                 "offset_pixels": int(pixels), "lower_band": pair,
                                 "focus_frequency": frequency, "split": "development"})
                    masks.append(candidate)
                    used.add(identity)
                    accepted += 1
                    break
                if accepted == per_target:
                    break
            if accepted != per_target:
                raise ValueError(f"only {accepted} candidates for B{pair} / {frequency}")
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=np.asarray(masks))
    result = {"inventory_sha256": file_sha256(inventory), "validation_pool_sha256": manifest["pool_sha256"],
              "candidate_sha256": file_sha256(output / "candidates.npz"), "seed": seed,
              "targets": targets, "per_target": per_target, "candidates": rows}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--validation-pool", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build(args.inventory, args.validation_pool, args.output)
    print(json.dumps({"count": len(result["candidates"])}))


if __name__ == "__main__":
    main()

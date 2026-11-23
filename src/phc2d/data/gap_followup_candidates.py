"""Generate periodic boundary variants around previously calculated B3 candidates."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def create(previous: Path, validation_pool: Path, output: Path, *, seed: int = 20261123) -> dict:
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((previous / "inputs/manifest.json").read_text(encoding="utf8"))
    if file_sha256(previous / "inputs/candidates.npz") != manifest["candidate_sha256"]:
        raise ValueError("previous candidate identity mismatch")
    validation_manifest = json.loads((validation_pool / "manifest.json").read_text(encoding="utf8"))
    if file_sha256(validation_pool / "pool.npz") != validation_manifest["pool_sha256"]:
        raise ValueError("validation pool identity mismatch")
    with np.load(previous / "inputs/candidates.npz") as data:
        original = data["binary_mask"]
    with np.load(validation_pool / "pool.npz") as data:
        excluded = set(zip(data["source"][data["split"] == "validation"],
                           data["source_row"][data["split"] == "validation"]))
    selected = [row for row in manifest["candidates"]
                if row["proposal"] == "periodic_offset"
                and (row["source"], row["source_row"]) not in excluded]
    masks, rows = [], []
    reference = list(original)
    signatures = {}
    for i, image in enumerate(reference):
        signatures.setdefault(symmetry_signature(image), []).append(i)
    rng = np.random.default_rng(seed)
    for record in selected:
        parent = original[record["index"]]
        y, x = np.indices(parent.shape)
        n = parent.shape[0]
        for amplitude in (1, 2):
            phase = float(rng.uniform(0, 2 * np.pi))
            coordinates = [y + amplitude * np.sin(2 * np.pi * (x + .5) / n + phase),
                           x + amplitude * np.sin(2 * np.pi * (y + .5) / n - phase)]
            candidate = (map_coordinates(parent.astype(float), coordinates, order=1,
                                         mode="grid-wrap") >= .5).astype(np.uint8)
            signature = symmetry_signature(candidate)
            if any(periodic_d4_equivalent(candidate, reference[i]) for i in signatures.get(signature, [])):
                continue
            signatures.setdefault(signature, []).append(len(reference))
            reference.append(candidate)
            masks.append(candidate)
            rows.append({"index": len(rows), "sample_id": f"candidate_{len(rows):04d}",
                         "proposal": "periodic_warp", "source": record["source"],
                         "source_row": record["source_row"], "parent_mask_key": record["parent_mask_key"],
                         "preceding_candidate_index": record["index"], "amplitude_pixels": amplitude,
                         "phase": phase, "mask_key": hash_raster_content(candidate, material_kind="binary"),
                         "split": "development"})
    if not masks:
        raise ValueError("no distinct candidates")
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=np.asarray(masks))
    result = {"previous_manifest_sha256": file_sha256(previous / "inputs/manifest.json"),
              "validation_pool_sha256": file_sha256(validation_pool / "pool.npz"),
              "candidate_sha256": file_sha256(output / "candidates.npz"), "seed": seed,
              "candidates": rows}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--validation-pool", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = create(args.previous, args.validation_pool, args.output)
    print(json.dumps({"count": len(result["candidates"])}))


if __name__ == "__main__":
    main()

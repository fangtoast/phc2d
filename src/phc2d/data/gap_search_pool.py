"""Build an unlabelled search pool from periodic deformations and new fields."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def independent_periodic_field(sample_seed: int, side: int) -> tuple[np.ndarray, dict]:
    """Generate one traceable periodic Fourier field from an independent seed."""
    if side < 2:
        raise ValueError("grid side must be at least two")
    yy, xx = (np.indices((side, side)) + .5) / side
    random = np.random.default_rng(sample_seed)
    cutoff = int(random.integers(2, 6))
    field = np.zeros((side, side))
    for mx in range(cutoff + 1):
        for my in range(-cutoff, cutoff + 1):
            if (mx == 0 and my <= 0) or mx * mx + my * my > cutoff * cutoff:
                continue
            a, b = random.normal(size=2)
            phase = 2 * np.pi * (mx * xx + my * yy)
            field += (a * np.cos(phase) + b * np.sin(phase)) / np.hypot(mx, my)
    fraction = float(random.uniform(.3, .8))
    return field >= np.quantile(field, 1 - fraction), {"seed": sample_seed,
            "cutoff": cutoff, "material_fraction": fraction}


def build(previous: Path, validation_pool: Path, output: Path, *, seed: int = 20261124,
          variants_per_parent: int = 16, total: int = 512) -> dict:
    if output.exists():
        raise FileExistsError(output)
    prior = json.loads((previous / "inputs/manifest.json").read_text(encoding="utf8"))
    frozen = json.loads((validation_pool / "manifest.json").read_text(encoding="utf8"))
    if (file_sha256(previous / "inputs/candidates.npz") != prior["candidate_sha256"]
            or file_sha256(validation_pool / "pool.npz") != frozen["pool_sha256"]):
        raise ValueError("input identity mismatch")
    with np.load(previous / "inputs/candidates.npz") as data:
        initial_masks = data["binary_mask"]
    with np.load(validation_pool / "pool.npz") as data:
        excluded = set(zip(data["source"][data["split"] == "validation"],
                           data["source_row"][data["split"] == "validation"]))
    parents = [r for r in prior["candidates"] if r["proposal"] == "periodic_offset"
               and (r["source"], r["source_row"]) not in excluded]
    if not parents or variants_per_parent < 1 or total < len(parents) * variants_per_parent:
        raise ValueError("invalid requested pool size")
    rng = np.random.default_rng(seed)
    reference = list(initial_masks)
    signatures: dict[bytes, list[int]] = {}
    for i, image in enumerate(reference):
        signatures.setdefault(symmetry_signature(image), []).append(i)
    masks, rows = [], []

    def add(candidate, metadata):
        candidate = np.asarray(candidate, dtype=np.uint8)
        signature = symmetry_signature(candidate)
        if not candidate.any() or candidate.all() or any(
                periodic_d4_equivalent(candidate, reference[i]) for i in signatures.get(signature, [])):
            return False
        signatures.setdefault(signature, []).append(len(reference))
        reference.append(candidate)
        metadata.update(index=len(rows), sample_id=f"candidate_{len(rows):04d}",
                        mask_key=hash_raster_content(candidate, material_kind="binary"), split="development")
        masks.append(candidate)
        rows.append(metadata)
        return True

    for parent in parents:
        mask = initial_masks[parent["index"]]
        n = mask.shape[0]
        yy, xx = np.indices(mask.shape)
        accepted, attempts = 0, 0
        while accepted < variants_per_parent and attempts < variants_per_parent * 30:
            attempts += 1
            amp_y, amp_x = rng.uniform(-3, 3, size=2)
            phase_y, phase_x = rng.uniform(0, 2 * np.pi, size=2)
            coordinates = [yy + amp_y * np.sin(2 * np.pi * (xx + .5) / n + phase_y),
                           xx + amp_x * np.sin(2 * np.pi * (yy + .5) / n + phase_x)]
            warped = map_coordinates(mask.astype(float), coordinates, order=1, mode="grid-wrap") >= .5
            metadata = {"proposal": "periodic_warp", "source": parent["source"],
                        "source_row": parent["source_row"], "parent_mask_key": parent["parent_mask_key"],
                        "preceding_candidate_index": parent["index"],
                        "amplitudes": [float(amp_y), float(amp_x)],
                        "phases": [float(phase_y), float(phase_x)]}
            if add(warped, metadata):
                accepted += 1
        if accepted < variants_per_parent:
            raise ValueError("insufficient unique periodic deformations")

    side = initial_masks.shape[1]
    while len(masks) < total:
        sample_seed = int(rng.integers(0, 2**32))
        candidate, metadata = independent_periodic_field(sample_seed, side)
        add(candidate, {"proposal": "independent_periodic_field", **metadata})
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=np.asarray(masks))
    result = {"previous_manifest_sha256": file_sha256(previous / "inputs/manifest.json"),
              "validation_pool_sha256": frozen["pool_sha256"],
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
    result = build(args.previous, args.validation_pool, args.output)
    print(json.dumps({"count": len(result["candidates"])}))


if __name__ == "__main__":
    main()

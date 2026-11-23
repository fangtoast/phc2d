"""Freeze an offline active-search pool from an already-labelled full-cell source."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.multiband_targets import sampled_edge_bounds
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def prepare(source: Path, output: Path, *, seed: int = 20261121,
            initial_size: int = 256, pool_size: int = 2048, validation_size: int = 512) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    rng = np.random.default_rng(seed)
    masks, split, source_rows, sample_ids, bands = [], [], [], [], []
    signatures = {}
    with h5py.File(source, "r") as h:
        solver = json.loads(h.attrs["metadata_json"])["solver"]
        if (solver["polarization"] != "TE" or solver["backend"] != "mpb"
                or solver["epsilon_air"] != 1.0 or solver["epsilon_material"] != 8.9):
            raise ValueError("incompatible source solver")
        for source_split, target_sizes in (
                ("train", (("initial", initial_size), ("pool", pool_size))),
                ("val", (("validation", validation_size),))):
            shuffled = rng.permutation(h[f"idx_{source_split}"][:])
            cursor = 0
            for name, count in target_sizes:
                retained = 0
                while retained < count and cursor < len(shuffled):
                    i = int(shuffled[cursor])
                    cursor += 1
                    mask = (h["material_weight_grid_64"][i] >= .5).astype(np.uint8)
                    signature = symmetry_signature(mask)
                    if any(periodic_d4_equivalent(mask, masks[j]) for j in signatures.get(signature, [])):
                        continue
                    signatures.setdefault(signature, []).append(len(masks))
                    masks.append(mask)
                    split.append(name)
                    source_rows.append(i)
                    sample_ids.append(h["sample_id"].asstr()[i])
                    bands.append(h["Wh"][i])
                    retained += 1
                if retained != count:
                    raise ValueError(f"insufficient unique structures for {name}")
        points = h["k_points"][:]
    spectra = np.asarray(bands)
    lower, upper = sampled_edge_bounds(spectra)
    output.mkdir(parents=True)
    np.savez_compressed(output / "pool.npz", binary_mask=np.asarray(masks), lower=lower, upper=upper,
                        split=np.asarray(split), source_row=np.asarray(source_rows),
                        sample_id=np.asarray(sample_ids), k_points=points)
    result = {"source_sha256": file_sha256(source), "pool_sha256": file_sha256(output / "pool.npz"),
              "seed": seed, "initial": initial_size, "pool": pool_size, "validation": validation_size,
              "solver": solver, "geometry": "64x64 thresholded mask; source labels are native geometry MPB",
              "split": "train divided into initial and pool; original validation held out",
              "deduplication": "exact thresholded-mask torus translations and square D4"}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.source, args.output)))


if __name__ == "__main__":
    main()

"""Propose local periodic variants of numerically refined development cells."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_binary_offset, periodic_d4_equivalent, symmetry_signature


def build(replay: Path, output: Path, *, seed: int = 20261126,
          parent_indices: tuple[int, ...] = (9, 10, 15, 20),
          refinement_results: Path | None = None, exclude: Path | None = None,
          lower_band: int = 7, frequency: float = .57, variants_per_parent: int = 8,
          require_target_hit: bool = False) -> dict:
    if output.exists():
        raise FileExistsError(output)
    source = json.loads((replay / "inputs/manifest.json").read_text(encoding="utf8"))
    rng = np.random.default_rng(seed)
    originals, parents = [], []
    if not parent_indices or len(set(parent_indices)) != len(parent_indices) or variants_per_parent < 1:
        raise ValueError("parent indices must be unique and nonempty")
    result_root = refinement_results or replay / "early/results"
    for index in parent_indices:
        mask = np.load(replay / "inputs" / f"candidate_{index:04d}.npy")
        folder = result_root / f"candidate_{index:04d}"
        identity = json.loads((folder / "identity.json").read_text(encoding="utf8"))
        result = json.loads((folder / "refinement.json").read_text(encoding="utf8"))
        if (hashlib.sha256(mask.tobytes()).hexdigest() != identity["mask_sha256"]
                or identity["lower_band"] != lower_band or identity["frequency"] != frequency
                or not result["numerical_gate"] or (require_target_hit and not result.get("target_hit"))):
            raise ValueError("parent refinement identity or numerical gate invalid")
        originals.append(mask)
        parents.append({"candidate": index, "sample_id": source["candidates"][index]["sample_id"],
                        "family": source["candidates"][index].get("family", source["candidates"][index].get("source", "unknown")),
                        "refinement_sha256": file_sha256(folder / "refinement.json"),
                        "lower": result["sampled_grids_and_refinement"][-1]["lower_edge_frequency"],
                        "upper": result["sampled_grids_and_refinement"][-1]["upper_edge_frequency"]})
    masks, rows, reference = [], [], list(originals)
    if exclude is not None:
        with np.load(exclude, allow_pickle=False) as data:
            reference.extend(data["binary_mask"])
    signatures = {}
    for i, image in enumerate(reference):
        signatures.setdefault(symmetry_signature(image), []).append(i)
    for mask, parent in zip(originals, parents):
        side = mask.shape[0]
        y, x = np.indices(mask.shape)
        for variant in range(variants_per_parent):
            for attempt in range(100):
                if variant < 2 and attempt == 0:
                    offset = (-1, 1)[variant]
                    candidate = periodic_binary_offset(mask, offset=offset / side).astype(np.uint8)
                    parameters = {"offset_pixels": offset}
                    kind = "periodic_offset"
                else:
                    amplitudes = rng.uniform(-2, 2, size=2)
                    phases = rng.uniform(0, 2 * np.pi, size=2)
                    coords = [y + amplitudes[0] * np.sin(2 * np.pi * (x + .5) / side + phases[0]),
                              x + amplitudes[1] * np.sin(2 * np.pi * (y + .5) / side + phases[1])]
                    candidate = (map_coordinates(mask.astype(float), coords, order=1, mode="grid-wrap") >= .5).astype(np.uint8)
                    parameters = {"amplitudes": amplitudes.tolist(), "phases": phases.tolist()}
                    kind = "periodic_warp"
                signature = symmetry_signature(candidate)
                if candidate.any() and not candidate.all() and not any(
                        periodic_d4_equivalent(candidate, reference[j]) for j in signatures.get(signature, [])):
                    break
            else:
                raise ValueError("unable to create unique local variant")
            signatures.setdefault(signature, []).append(len(reference))
            reference.append(candidate)
            masks.append(candidate)
            rows.append({"index": len(rows), "sample_id": f"candidate_{len(rows):04d}",
                         "parent_index": parent["candidate"], "parent_sample_id": parent["sample_id"],
                         "family": parent["family"], "proposal": kind,
                         "parameters": parameters, "mask_key": hash_raster_content(candidate, material_kind="binary"),
                         "split": "development"})
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=np.asarray(masks))
    result = {"input_manifest_sha256": file_sha256(replay / "inputs/manifest.json"),
              "candidate_sha256": file_sha256(output / "candidates.npz"), "seed": seed,
              "excluded_pool_sha256": file_sha256(exclude) if exclude else None,
              "lower_band": lower_band, "frequency": frequency,
              "variants_per_parent": variants_per_parent, "parents": parents, "candidates": rows}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--parent-indices", type=int, nargs="+", default=[9, 10, 15, 20])
    parser.add_argument("--refinement-results", type=Path)
    parser.add_argument("--seed", type=int, default=20261126)
    parser.add_argument("--exclude", type=Path)
    parser.add_argument("--lower-band", type=int, default=7)
    parser.add_argument("--frequency", type=float, default=.57)
    parser.add_argument("--variants-per-parent", type=int, default=8)
    parser.add_argument("--require-target-hit", action="store_true")
    args = parser.parse_args()
    result = build(args.replay, args.output, seed=args.seed, parent_indices=tuple(args.parent_indices),
                   refinement_results=args.refinement_results, exclude=args.exclude,
                   lower_band=args.lower_band, frequency=args.frequency,
                   variants_per_parent=args.variants_per_parent, require_target_hit=args.require_target_hit)
    print(json.dumps({"count": len(result["candidates"])}))


if __name__ == "__main__":
    main()

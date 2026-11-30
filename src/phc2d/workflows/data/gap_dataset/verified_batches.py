"""Extract robust positive gaps and spectra from a completed refinement batch.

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

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256


def extract(inputs: Path, results: Path, output: Path, *, frequency: float,
            parent_manifest: Path | None = None, num_bands: int | None = None,
            frozen_manifest: Path | None = None) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((inputs / "manifest.json").read_text(encoding="utf8"))
    band = int(manifest["lower_band"])
    frozen_rows = None
    if frozen_manifest is not None:
        if parent_manifest is not None or file_sha256(frozen_manifest) != manifest.get("frozen_manifest_sha256"):
            raise ValueError("frozen manifest identity mismatch")
        frozen_rows = json.loads(frozen_manifest.read_text(encoding="utf8"))["candidates"]
    parent_rows = None
    if parent_manifest is not None:
        parent_rows = json.loads(parent_manifest.read_text(encoding="utf8"))["candidates"]
    evaluated, positives = [], []
    for index, row in enumerate(manifest["candidates"]):
        if row["index"] != index:
            raise ValueError("candidate order differs")
        mask = np.load(inputs / f"candidate_{index:04d}.npy", allow_pickle=False)
        digest = hashlib.sha256(np.ascontiguousarray(mask).tobytes()).hexdigest()
        folder = results / f"candidate_{index:04d}"
        identity = json.loads((folder / "identity.json").read_text(encoding="utf8"))
        result = json.loads((folder / "refinement.json").read_text(encoding="utf8"))
        if (mask.dtype != np.uint8 or mask.ndim != 2 or not np.isin(mask, (0, 1)).all()
                or digest != row["mask_sha256"] or digest != identity["mask_sha256"]
                or identity["lower_band"] != band or identity["frequency"] != frequency
                or identity.get("grid_sides") != [9, 17, 25, 33]
                or identity.get("base_resolution") != 128
                or identity.get("resolution_levels") != [160, 192]
                or not identity.get("fine_sampling_gate")):
            raise ValueError(f"refinement identity mismatch at candidate {index}")
        with np.load(folder / "refined_spectrum.npz") as data:
            points, bands = data["k_points"], data["bands"]
        if (points.ndim != 2 or points.shape[1] != 2 or bands.ndim != 2
                or bands.shape[0] != len(points) or band < 1 or bands.shape[1] <= band
                or (num_bands is not None and bands.shape[1] != num_bands)
                or not np.isfinite(points).all() or not np.isfinite(bands).all()):
            raise ValueError(f"invalid refined spectrum at candidate {index}")
        lower, upper = float(bands[:, band - 1].max()), float(bands[:, band].min())
        edge = result["sampled_grids_and_refinement"][-1]
        if (not np.isclose(lower, edge["lower_edge_frequency"], atol=1e-7, rtol=0)
                or not np.isclose(upper, edge["upper_edge_frequency"], atol=1e-7, rtol=0)):
            raise ValueError(f"spectrum and recorded band edge differ at candidate {index}")
        uncertainty = float(result["sampling_error"] + result["resolution_error"])
        if not np.isfinite(uncertainty) or uncertainty < 0:
            raise ValueError(f"invalid numerical uncertainty at candidate {index}")
        tolerance = float(identity.get("tolerance", .0005))
        numerical_gate = result["sampling_error"] <= tolerance and result["resolution_error"] <= tolerance
        target_hit = numerical_gate and min(frequency - lower, upper - frequency) > uncertainty
        if result["numerical_gate"] != numerical_gate or result["target_hit"] != target_hit:
            raise ValueError(f"recorded refinement gate differs at candidate {index}")
        valid = bool(result["numerical_gate"] and upper - lower > 2 * uncertainty)
        if row.get("parent_index") is not None:
            if parent_rows is None:
                raise ValueError("parent manifest required for descendant lineage")
            parent = parent_rows[int(row["parent_index"])]
        else:
            parent = row
        if "source" in parent and "source_row" in parent:
            group = f"{parent['source']}:{parent['source_row']}"
        elif "seed" in parent:
            group = f"field:{parent['seed']}"
        else:
            raise ValueError("candidate lineage unavailable")
        split = "development"
        if frozen_rows is not None:
            source_index = row.get("coarse_index")
            if not isinstance(source_index, int) or not 0 <= source_index < len(frozen_rows):
                raise ValueError("invalid frozen source index")
            frozen = frozen_rows[source_index]
            if (frozen["index"] != source_index or frozen["sample_id"] != row["sample_id"]
                    or frozen["mask_key"] != hash_raster_content(mask, material_kind="binary")
                    or frozen["group"] != row.get("group") or frozen["split"] != row.get("split")
                    or frozen["split"] not in ("validation", "test")):
                raise ValueError("frozen geometry, split, or group mismatch")
            group, split = frozen["group"], frozen["split"]
        record = {"index": index, "sample_id": row["sample_id"], "mask_key": hash_raster_content(
                      mask, material_kind="binary"), "group": group, "split": split,
                  "lower_band": band, "lower": lower, "upper": upper, "uncertainty": uncertainty,
                  "numerical_gate": bool(result["numerical_gate"]), "target_hit": bool(result["target_hit"]),
                  "valid_pairs": [band] if valid else [], "refinement_sha256": file_sha256(folder / "refinement.json")}
        evaluated.append(record)
        if valid:
            positives.append((record, mask, points, bands))
    output.mkdir(parents=True)
    with h5py.File(output / "positive.h5", "w") as h:
        h.attrs["schema"] = "phc2d.verified_gap_batch.v1"
        h.attrs["source_manifest_sha256"] = file_sha256(inputs / "manifest.json")
        h.attrs["frequency_unit"] = "a/lambda"
        for record, mask, points, bands in positives:
            g = h.create_group(f"candidate_{record['index']:04d}")
            g["binary_mask"] = mask
            g["k_points"] = points
            g["bands"] = bands
            g.attrs["record_json"] = json.dumps(record)
    summary = {"expected": len(evaluated), "positive": len(positives),
               "target_hits": sum(r["target_hit"] for r in evaluated),
               "input_manifest_sha256": file_sha256(inputs / "manifest.json"),
               "source_manifest_sha256": manifest.get("source_manifest_sha256"),
               "frozen_manifest_sha256": file_sha256(frozen_manifest) if frozen_manifest is not None else None,
               "positive_h5_sha256": file_sha256(output / "positive.h5"), "candidates": evaluated}
    (output / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--frequency", type=float, required=True)
    parser.add_argument("--parent-manifest", type=Path)
    parser.add_argument("--num-bands", type=int, help="required spectrum band count for this dataset")
    parser.add_argument("--frozen-manifest", type=Path, help="verify and retain a pre-solver validation or test split")
    args = parser.parse_args()
    result = extract(args.inputs, args.results, args.output, frequency=args.frequency,
                     parent_manifest=args.parent_manifest, num_bands=args.num_bands, frozen_manifest=args.frozen_manifest)
    print(json.dumps({k: v for k, v in result.items() if k != "candidates"}))


if __name__ == "__main__":
    main()

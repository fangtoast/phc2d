"""Freeze selected historical masks and collect independent MPB refinements."""

# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256


def prepare(inventory: Path, shortlist: Path, output: Path, *, lower_band: int) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    rows = list(csv.DictReader(shortlist.open(encoding="utf-8-sig", newline="")))
    chosen = [row for row in rows if int(row["lower_band"]) == lower_band
              and row["role"] == "existing_mask_dense_replay_candidate"]
    digest = file_sha256(inventory)
    if not chosen or any(row["inventory_sha256"] != digest for row in chosen):
        raise ValueError("empty selection or inventory identity mismatch")
    masks = []
    with h5py.File(inventory, "r") as data:
        for row in chosen:
            group = data["sources"][row["source"]]
            index = int(row["inventory_row"])
            if (int(group["source_row"][index]) != int(row["source_row"])
                    or group["sample_id"].asstr()[index] != row["sample_id"]):
                raise ValueError("selection source identity mismatch")
            mask = (group["material_grid"][index] >= .5).astype(np.uint8)
            if hash_raster_content(mask, material_kind="binary") != row["mask_key"]:
                raise ValueError("selection mask identity mismatch")
            masks.append(mask)
    if len({row["mask_key"] for row in chosen}) != len(chosen):
        raise ValueError("duplicate selected masks")
    output.mkdir(parents=True)
    for index, (mask, row) in enumerate(zip(masks, chosen)):
        np.save(output / f"candidate_{index:04d}.npy", mask, allow_pickle=False)
        row["index"] = index
        row["mask_sha256"] = hashlib.sha256(mask.tobytes()).hexdigest()
    result = {"inventory_sha256": digest, "shortlist_sha256": file_sha256(shortlist),
              "lower_band": lower_band, "candidates": chosen}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def collect(inputs: Path, results: Path, output: Path, *, frequency: float) -> dict:
    manifest = json.loads((inputs / "manifest.json").read_text(encoding="utf8"))
    rows = []
    for candidate in manifest["candidates"]:
        index = candidate["index"]
        folder = results / f"candidate_{index:04d}"
        row = {"index": index, "sample_id": candidate["sample_id"], "status": "missing"}
        identity_path, result_path = folder / "identity.json", folder / "refinement.json"
        if identity_path.exists() and result_path.exists():
            identity = json.loads(identity_path.read_text(encoding="utf8"))
            result = json.loads(result_path.read_text(encoding="utf8"))
            if (identity["mask_sha256"] != candidate["mask_sha256"]
                    or identity["lower_band"] != manifest["lower_band"]
                    or identity["frequency"] != frequency
                    or identity.get("grid_sides") != [9, 17, 25, 33]
                    or identity.get("base_resolution") != 128
                    or identity.get("resolution_levels") != [160, 192]
                    or not identity.get("fine_sampling_gate")):
                raise ValueError(f"candidate {index} refinement identity mismatch")
            row.update(status="completed", numerical_gate=result["numerical_gate"],
                       target_hit=result["target_hit"], sampling_error=result["sampling_error"],
                       resolution_error=result["resolution_error"],
                       edges=result["sampled_grids_and_refinement"][-1],
                       result_sha256=file_sha256(result_path))
        rows.append(row)
    summary = {"input_manifest_sha256": file_sha256(inputs / "manifest.json"),
               "frequency": frequency, "expected": len(rows),
               "completed": sum(r["status"] == "completed" for r in rows),
               "target_hits": sum(bool(r.get("target_hit")) for r in rows), "candidates": rows}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, indent=2), encoding="utf8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("prepare")
    create.add_argument("--inventory", type=Path, required=True)
    create.add_argument("--shortlist", type=Path, required=True)
    create.add_argument("--output", type=Path, required=True)
    create.add_argument("--lower-band", type=int, required=True)
    summary = sub.add_parser("collect")
    summary.add_argument("--inputs", type=Path, required=True)
    summary.add_argument("--results", type=Path, required=True)
    summary.add_argument("--output", type=Path, required=True)
    summary.add_argument("--frequency", type=float, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(args.inventory, args.shortlist, args.output, lower_band=args.lower_band)
        print(json.dumps({"count": len(result["candidates"])}))
    else:
        result = collect(args.inputs, args.results, args.output, frequency=args.frequency)
        print(json.dumps({k: v for k, v in result.items() if k != "candidates"}))


if __name__ == "__main__":
    main()

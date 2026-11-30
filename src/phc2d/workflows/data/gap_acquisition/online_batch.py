"""Shard and validate a frozen online active-search MPB comparison.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.solvers.mpb_parallel import hash_array


def prepare(selection: Path, output: Path, *, shards: int = 4) -> dict:
    if output.exists():
        raise FileExistsError(output)
    selected = json.loads((selection / "selection.json").read_text(encoding="utf8"))
    source = selection / "selected.npz"
    if file_sha256(source) != selected["selected_sha256"] or shards < 1:
        raise ValueError("selection identity or shard count invalid")
    with np.load(source) as data:
        masks, indices = data["binary_mask"], data["pool_index"]
    if indices.tolist() != selected["union_pool_indices"] or len(indices) < shards:
        raise ValueError("selected index mapping mismatch")
    output.mkdir(parents=True)
    result = {"selection_sha256": file_sha256(selection / "selection.json"), "shards": []}
    for i, chunk in enumerate(np.array_split(np.arange(len(masks)), shards)):
        path = output / f"shard_{i:02d}.npz"
        np.savez_compressed(path, binary_mask=masks[chunk])
        result["shards"].append({"index": i, "file": path.name, "sha256": file_sha256(path),
                                 "pool_indices": indices[chunk].tolist()})
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def collect(inputs: Path, selection: Path, pool: Path, results: Path, output: Path, *,
            experiment_id: str = "EXP-DAT-015", lower_band: int = 3,
            frequencies: tuple[float, ...] = (.46, .49)) -> dict:
    if lower_band < 1 or not frequencies or not np.isfinite(frequencies).all():
        raise ValueError("invalid band or target frequencies")
    manifest = json.loads((inputs / "manifest.json").read_text(encoding="utf8"))
    selected = json.loads((selection / "selection.json").read_text(encoding="utf8"))
    source = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    if (file_sha256(selection / "selection.json") != manifest["selection_sha256"]
            or selected["pool_sha256"] != source["candidate_sha256"]):
        raise ValueError("frozen comparison identity mismatch")
    if file_sha256(pool / "candidates.npz") != source["candidate_sha256"]:
        raise ValueError("candidate pool hash mismatch")
    with np.load(selection / "selected.npz") as chosen, np.load(pool / "candidates.npz") as original:
        indices = chosen["pool_index"]
        if (indices.tolist() != selected["union_pool_indices"] or np.any(indices < 0)
                or np.any(indices >= len(original["binary_mask"]))
                or not np.array_equal(chosen["binary_mask"], original["binary_mask"][indices])):
            raise ValueError("selected masks do not match candidate pool")
    points, _ = build_full_bz_grid(9)
    evaluated = {}
    for shard in manifest["shards"]:
        source_path = inputs / shard["file"]
        if file_sha256(source_path) != shard["sha256"]:
            raise ValueError("shard changed")
        with np.load(source_path) as d:
            masks = d["binary_mask"]
        folder = results / f"shard_{shard['index']:02d}"
        identity = json.loads((folder / "identity.json").read_text(encoding="utf8"))
        scores = json.loads((folder / "scores.json").read_text(encoding="utf8"))
        if (identity["source_sha256"] != shard["sha256"]
                or not np.array_equal(identity["k_points"], points)
                or identity["solver"]["resolution"] != 64
                or len(scores) != len(masks) or len(masks) != len(shard["pool_indices"])):
            raise ValueError("MPB shard identity mismatch")
        for i, (row, index) in enumerate(zip(scores, shard["pool_indices"])):
            if row["sample_index"] != i or row["rho_hash"] != hash_array(masks[i]):
                raise ValueError("MPB candidate identity mismatch")
            if row["status"] != "computed":
                evaluated[index] = {"status": row["status"], "error": row["error"]}
                continue
            meta = row["solve_metadata"]
            bands = np.load(folder / "shards" / f"candidate_{i:04d}.npy")
            if (row["Wh_hash"] != hash_array(bands) or bands.shape != (81, 10)
                    or meta["geometry_convention"] != "periodic_binary_pixel_cells_v1"
                    or meta["polarization"] != "TE"):
                raise ValueError("MPB physics or spectrum identity mismatch")
            lo, hi = bands[:, :-1].max(0), bands[:, 1:].min(0)
            evaluated[index] = {"status": "computed", "lower": lo.tolist(), "upper": hi.tolist(),
                                "solve_time_s": row["solve_time_s"]}
    summary = {"experiment_id": experiment_id, "candidate_pool_sha256": source["candidate_sha256"],
               "pool_manifest_sha256": file_sha256(pool / "manifest.json"),
               "selection_sha256": file_sha256(selection / "selection.json"), "physical_unique": len(evaluated),
               "computed": sum(row["status"] == "computed" for row in evaluated.values()), "arms": {}}
    if any(lower_band > len(row["lower"]) for row in evaluated.values() if row["status"] == "computed"):
        raise ValueError("lower band absent from computed spectrum")
    for arm in (() if selected.get("query_only") else ("random", "target")):
        chosen = selected[arm]
        hits = {}
        for frequency in frequencies:
            good = [i for i in chosen if evaluated[i]["status"] == "computed"
                    and evaluated[i]["lower"][lower_band - 1] < frequency < evaluated[i]["upper"][lower_band - 1]]
            groups = set()
            for i in good:
                row = source["candidates"][i]
                groups.add((row["source"], row["source_row"]) if row["proposal"] == "periodic_warp"
                           else ("field", row["seed"]))
            hits[str(frequency)] = {"count": len(good), "independent_parents": len(groups),
                                    "pool_indices": good}
        summary["arms"][arm] = {"queries": len(chosen), "hits": hits,
                                "lower_band": lower_band,
                                "coarse_open_gap": sum(evaluated[i]["status"] == "computed"
                                    and evaluated[i]["lower"][lower_band - 1] < evaluated[i]["upper"][lower_band - 1]
                                    for i in chosen),
                                "status": dict(Counter(evaluated[i]["status"] for i in chosen)),
                                "worker_solve_time_s": sum(evaluated[i].get("solve_time_s", 0) for i in chosen)}
    summary["candidate_results"] = evaluated
    output.write_text(json.dumps(summary, indent=2), encoding="utf8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    shard = sub.add_parser("prepare")
    shard.add_argument("--selection", type=Path, required=True)
    shard.add_argument("--output", type=Path, required=True)
    shard.add_argument("--shards", type=int, default=4)
    gather = sub.add_parser("collect")
    for name in ("inputs", "selection", "pool", "results", "output"):
        gather.add_argument(f"--{name}", type=Path, required=True)
    gather.add_argument("--experiment-id", default="EXP-DAT-015")
    gather.add_argument("--lower-band", type=int, default=3)
    gather.add_argument("--frequency", type=float, action="append")
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(args.selection, args.output, shards=args.shards)
        print(json.dumps({"shards": len(result["shards"])}))
    else:
        result = collect(args.inputs, args.selection, args.pool, args.results, args.output,
                         experiment_id=args.experiment_id, lower_band=args.lower_band,
                         frequencies=tuple(args.frequency) if args.frequency else (.46, .49))
        print(json.dumps({k: v for k, v in result.items() if k != "candidate_results"}))


if __name__ == "__main__":
    main()

"""Freeze unfiltered diffusion outputs for the existing sharded MPB workflow."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_online_batch import prepare
from phc2d.solvers.mpb_parallel import hash_array


def freeze(samples: Path, checkpoint: Path, config_path: Path, output: Path, *, shards: int) -> dict:
    """Preserve every generated occurrence while solving exact duplicate masks only once."""
    if output.exists():
        raise FileExistsError(output)
    config = yaml.safe_load(config_path.read_text(encoding="utf8"))
    evaluation = config["evaluation"]
    manifest_path = samples / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf8"))
    conditions = evaluation["conditions"]
    count = evaluation["raw_candidates_per_condition"]
    if (manifest["checkpoint_sha256"] != file_sha256(checkpoint)
            or manifest["filtering"] is not False or manifest["shared_noise_across_conditions"] is not True
            or len(manifest["conditions"]) != len(conditions)):
        raise ValueError("sample manifest does not match frozen evaluation")
    cells, lookup, occurrences = [], {}, []
    expected_shape = tuple(config["model"]["input_shape"][1:])
    for condition_index, (row, condition) in enumerate(zip(manifest["conditions"], conditions)):
        path = samples / row["file"]
        if (row["condition"] != condition or row["count"] != count or row["seed"] != manifest["seed"]
                or path.parent != samples or file_sha256(path) != row["sha256"]):
            raise ValueError("condition identity mismatch")
        with np.load(path, allow_pickle=False) as data:
            raw, binary = data["raw"], data["binary_mask"]
        if (raw.shape != (count, *expected_shape) or binary.shape != raw.shape
                or binary.dtype != np.uint8 or not np.isfinite(raw).all()
                or not np.array_equal(binary, (raw > 0).astype(np.uint8))):
            raise ValueError("generated raster or threshold mismatch")
        for noise_index, cell in enumerate(binary):
            key = hash_array(cell)
            if key not in lookup:
                lookup[key] = len(cells)
                cells.append(cell.copy())
            elif not np.array_equal(cells[lookup[key]], cell):
                raise ValueError("raster hash collision")
            occurrences.append({"condition_index": condition_index, "noise_index": noise_index,
                                "pool_index": lookup[key]})
    if shards < 1 or shards > len(cells):
        raise ValueError("invalid shard count for unique generated masks")
    output.mkdir(parents=True)
    pool, selection = output / "pool", output / "selection"
    pool.mkdir()
    selection.mkdir()
    indices = np.arange(len(cells), dtype=np.int64)
    masks = np.stack(cells)
    np.savez_compressed(pool / "candidates.npz", binary_mask=masks)
    pool_hash = file_sha256(pool / "candidates.npz")
    pool_meta = {"candidate_sha256": pool_hash, "sample_manifest_sha256": file_sha256(manifest_path),
                 "checkpoint_sha256": manifest["checkpoint_sha256"], "config_sha256": file_sha256(config_path),
                 "conditions": conditions, "occurrences": occurrences,
                 "candidates": [{"mask_hash": hash_array(cell)} for cell in masks]}
    (pool / "manifest.json").write_text(json.dumps(pool_meta, indent=2), encoding="utf8")
    np.savez_compressed(selection / "selected.npz", binary_mask=masks, pool_index=indices)
    selected = {"selected_sha256": file_sha256(selection / "selected.npz"), "pool_sha256": pool_hash,
                "union_pool_indices": indices.tolist(), "query_only": True}
    (selection / "selection.json").write_text(json.dumps(selected, indent=2), encoding="utf8")
    prepare(selection, output / "inputs", shards=shards)
    return {"occurrences": len(occurrences), "unique_masks": len(cells), "shards": shards}


def summarize(pool: Path, coarse_summary: Path, output: Path) -> dict:
    """Cross-evaluate all original outputs; coarse hits require dense confirmation."""
    meta = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    summary = json.loads(coarse_summary.read_text(encoding="utf8"))
    if (file_sha256(pool / "candidates.npz") != meta["candidate_sha256"]
            or summary["candidate_pool_sha256"] != meta["candidate_sha256"]
            or summary["pool_manifest_sha256"] != file_sha256(pool / "manifest.json")):
        raise ValueError("coarse results belong to a different pool")
    results = summary["candidate_results"]
    if set(results) != {str(i) for i in range(len(meta["candidates"]))}:
        raise ValueError("coarse results do not cover the frozen pool")
    matrix = []
    for source_index, source in enumerate(meta["conditions"]):
        rows = [r for r in meta["occurrences"] if r["condition_index"] == source_index]
        for target_index, target in enumerate(meta["conditions"]):
            band, frequency = int(target["lower_band"]) - 1, float(target["frequency"])
            statuses = [results[str(r["pool_index"])] for r in rows]
            computed = [r for r in statuses if r["status"] == "computed"]
            if any(band < 0 or band >= len(r["lower"]) or band >= len(r["upper"]) for r in computed):
                raise ValueError("requested band missing from spectrum")
            hits = [r for r in computed if r["lower"][band] < frequency < r["upper"][band]]
            matrix.append({"source_condition": source_index, "target_condition": target_index,
                           "generated": len(rows), "computed": len(computed),
                           "solver_unresolved": len(rows) - len(computed), "coarse_hits": len(hits),
                           "coarse_hits_require_dense_confirmation": True})
    result = {"pool_manifest_sha256": file_sha256(pool / "manifest.json"),
              "coarse_summary_sha256": file_sha256(coarse_summary), "matrix": matrix}
    output.write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def prepare_dense(pool: Path, coarse_summary: Path, output: Path) -> dict:
    """Freeze every coarse hit for every evaluation target, including cross-evaluation."""
    if output.exists():
        raise FileExistsError(output)
    meta = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    summary = json.loads(coarse_summary.read_text(encoding="utf8"))
    if (file_sha256(pool / "candidates.npz") != meta["candidate_sha256"]
            or summary["candidate_pool_sha256"] != meta["candidate_sha256"]
            or summary["pool_manifest_sha256"] != file_sha256(pool / "manifest.json")):
        raise ValueError("coarse results belong to a different pool")
    results = summary["candidate_results"]
    if set(results) != {str(i) for i in range(len(meta["candidates"]))}:
        raise ValueError("coarse results do not cover the frozen pool")
    with np.load(pool / "candidates.npz", allow_pickle=False) as data:
        masks = data["binary_mask"]
    if len(masks) != len(meta["candidates"]):
        raise ValueError("candidate count differs from pool manifest")
    groups = []
    output.mkdir(parents=True)
    for target_index, target in enumerate(meta["conditions"]):
        band, frequency = int(target["lower_band"]), float(target["frequency"])
        chosen = []
        for index, cell in enumerate(masks):
            row = results[str(index)]
            if hash_array(cell) != meta["candidates"][index]["mask_hash"]:
                raise ValueError("candidate mask identity mismatch")
            if row["status"] != "computed":
                continue
            if band < 1 or band > len(row["lower"]) or band > len(row["upper"]):
                raise ValueError("requested band missing from spectrum")
            if row["lower"][band - 1] < frequency < row["upper"][band - 1]:
                chosen.append(index)
        folder = output / f"target_{target_index:02d}"
        folder.mkdir()
        candidates = []
        for index, pool_index in enumerate(chosen):
            mask = np.ascontiguousarray(masks[pool_index])
            np.save(folder / f"candidate_{index:04d}.npy", mask, allow_pickle=False)
            candidates.append({"index": index, "pool_index": pool_index, "sample_id": f"generated_{pool_index:06d}",
                               "seed": pool_index, "mask_sha256": hashlib.sha256(mask.tobytes()).hexdigest()})
        group = {"target_index": target_index, "lower_band": band, "frequency": frequency,
                 "candidates": candidates, "pool_manifest_sha256": file_sha256(pool / "manifest.json"),
                 "coarse_summary_sha256": file_sha256(coarse_summary)}
        (folder / "manifest.json").write_text(json.dumps(group, indent=2), encoding="utf8")
        groups.append({"target_index": target_index, "directory": folder.name, "selected": len(chosen),
                       "manifest_sha256": file_sha256(folder / "manifest.json")})
    result = {"pool_manifest_sha256": file_sha256(pool / "manifest.json"),
              "coarse_summary_sha256": file_sha256(coarse_summary), "groups": groups}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    frozen = sub.add_parser("freeze")
    for name in ("samples", "checkpoint", "config", "output"):
        frozen.add_argument(f"--{name}", type=Path, required=True)
    frozen.add_argument("--shards", type=int, required=True)
    gather = sub.add_parser("summarize")
    for name in ("pool", "coarse-summary", "output"):
        gather.add_argument(f"--{name}", type=Path, required=True)
    dense = sub.add_parser("prepare-dense")
    for name in ("pool", "coarse-summary", "output"):
        dense.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        result = freeze(args.samples, args.checkpoint, args.config, args.output, shards=args.shards)
    elif args.command == "summarize":
        result = summarize(args.pool, args.coarse_summary, args.output)
    else:
        result = prepare_dense(args.pool, args.coarse_summary, args.output)
    print(json.dumps(result))


if __name__ == "__main__":
    main()

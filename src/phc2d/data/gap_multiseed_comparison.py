"""Reuse existing physical solves across repeated active-search selection seeds."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256


def prepare(pool: Path, baseline: Path, selections: list[Path], output: Path) -> dict:
    if output.exists():
        raise FileExistsError(output)
    source = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    past = json.loads((baseline / "results.json").read_text(encoding="utf8"))
    original = json.loads((baseline / "selection/selection.json").read_text(encoding="utf8"))
    if (file_sha256(pool / "candidates.npz") != source["candidate_sha256"]
            or original["pool_sha256"] != source["candidate_sha256"]
            or past["computed"] != past["physical_unique"]):
        raise ValueError("baseline pool or completed result identity mismatch")
    records = [json.loads(path.read_text(encoding="utf8")) for path in selections]
    if any(record["pool_sha256"] != source["candidate_sha256"]
           or record["checkpoint_sha256"] != original["checkpoint_sha256"] for record in records):
        raise ValueError("repeated selections use another candidate pool or predictor")
    prior = {int(key) for key, row in past["candidate_results"].items() if row["status"] == "computed"}
    requested = set().union(*(set(record["union_pool_indices"]) for record in records))
    missing = sorted(requested - prior)
    if not missing:
        raise ValueError("all repeated selections already have physical labels")
    with np.load(pool / "candidates.npz") as data:
        masks = data["binary_mask"][missing]
    output.mkdir(parents=True)
    np.savez_compressed(output / "selected.npz", binary_mask=masks, pool_index=np.asarray(missing))
    result = {"query_only": True, "pool_sha256": source["candidate_sha256"],
              "baseline_results_sha256": file_sha256(baseline / "results.json"),
              "selection_sha256": [file_sha256(path) for path in selections],
              "union_pool_indices": missing, "selected_sha256": file_sha256(output / "selected.npz")}
    (output / "selection.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def compare(pool: Path, baseline: Path, selections: list[Path], query: Path, output: Path) -> dict:
    metadata = json.loads((query / "selection.json").read_text(encoding="utf8"))
    if (file_sha256(baseline / "results.json") != metadata["baseline_results_sha256"]
            or [file_sha256(path) for path in selections] != metadata["selection_sha256"]):
        raise ValueError("comparison input identities changed")
    old = json.loads((baseline / "results.json").read_text(encoding="utf8"))
    new = json.loads((query.parent / "new_physics.json").read_text(encoding="utf8"))
    if new["computed"] != new["physical_unique"]:
        raise ValueError("new physics query incomplete")
    results = {int(k): v for k, v in old["candidate_results"].items()}
    for key, value in new["candidate_results"].items():
        if int(key) in results:
            raise ValueError("duplicate physical query")
        results[int(key)] = value
    rows = json.loads((pool / "manifest.json").read_text(encoding="utf8"))["candidates"]
    summaries = []
    for path in selections:
        selection = json.loads(path.read_text(encoding="utf8"))
        arms = {}
        for arm in ("random", "target"):
            indices = selection[arm]
            if len(indices) != 64 or len(set(indices)) != 64 or not set(indices).issubset(results):
                raise ValueError("missing, repeated or incorrect arm candidates")
            hits = {}
            for frequency in (.46, .49):
                matches = [i for i in indices if results[i]["status"] == "computed"
                           and results[i]["lower"][2] < frequency < results[i]["upper"][2]]
                parents = {(rows[i]["source"], rows[i]["source_row"]) if rows[i]["proposal"] == "periodic_warp"
                           else ("field", rows[i]["seed"]) for i in matches}
                hits[str(frequency)] = {"count": len(matches), "independent_parents": len(parents),
                                        "pool_indices": matches}
            arms[arm] = {"queries": len(indices), "hits": hits,
                         "worker_solve_time_s": sum(results[i].get("solve_time_s", 0) for i in indices)}
        summaries.append({"selection_seed": selection["selection_seed"], "arms": arms})
    result = {"pool_sha256": metadata["pool_sha256"], "new_physical_queries": new["physical_unique"],
              "seeds": summaries, "interpretation": "shared fixed pool and predictor; overlapping seeds"}
    output.write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("prepare", "compare"):
        subparser = sub.add_parser(command)
        for name in ("pool", "baseline", "output"):
            subparser.add_argument(f"--{name}", type=Path, required=True)
        subparser.add_argument("--selections", type=Path, nargs="+", required=True)
        if command == "compare":
            subparser.add_argument("--query", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(args.pool, args.baseline, args.selections, args.output)
        print(json.dumps({"new_physical_queries": len(result["union_pool_indices"])}))
    else:
        result = compare(args.pool, args.baseline, args.selections, args.query, args.output)
        print(json.dumps(result))


if __name__ == "__main__":
    main()

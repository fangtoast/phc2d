"""Parallel, per-band MPB replay of frozen candidates on an allocated node.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
from pathlib import Path

from phc2d.inverse.generative_mpb import select_for_refinement


def replay_pair(inputs: Path, output: Path, pair: int, frequency: float, protocol: dict,
                refine_limit: int = 2) -> dict:
    """Coarse-screen one frozen group and refine its first two candidates."""
    source = inputs / f"b{pair}_b{pair + 1}" / "selected.npz"
    if not source.is_file():
        raise FileNotFoundError(source)
    output.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, "-u", "-m", "phc2d.inverse.generative_mpb", "coarse",
               "--input", str(source), "--output", str(output / "coarse"), "--workers", "1",
               "--lower-band", str(pair), "--frequency", str(frequency)]
    with (output / "coarse.log").open("w", encoding="utf8") as stream:
        subprocess.run(command, check=True, stdout=stream, stderr=subprocess.STDOUT)
    picked = select_for_refinement(source, output / "coarse" / "scores.json",
                                   output / "selection", limit=refine_limit)
    result = {"lower_band": pair, "frequency": frequency, "refinements": []}
    for candidate in picked["selected"]:
        candidate_id = candidate["coarse_id"]
        directory = output / candidate_id
        mask = output / "selection" / candidate["mask_file"]
        command = [sys.executable, "-u", "-m", "phc2d.inverse.generative_mpb", "refine",
                   "--mask", str(mask), "--output", str(directory), "--lower-band", str(pair),
                   "--frequency", str(frequency), "--base-resolution", str(protocol["base_resolution"]),
                   "--resolution-levels", *map(str, protocol["resolution_levels"]),
                   "--grid-sides", *map(str, protocol["grid_sides"]), "--fine-sampling-gate"]
        with (output / f"{candidate_id}.log").open("w", encoding="utf8") as stream:
            subprocess.run(command, check=True, stdout=stream, stderr=subprocess.STDOUT)
        result["refinements"].append({"candidate_id": candidate_id,
            "validation": json.loads((directory / "refinement.json").read_text(encoding="utf8"))})
    result["passed"] = sum(bool(x["validation"].get("target_hit")) for x in result["refinements"])
    (output / "result.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--targets", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--pairs", type=int, nargs="+", required=True)
    parser.add_argument("--workers", type=int, required=True)
    parser.add_argument("--refine-limit", type=int, default=2)
    args = parser.parse_args()
    target = json.loads(args.targets.read_text(encoding="utf8"))
    protocol = json.loads(args.protocol.read_text(encoding="utf8"))
    if target.get("status") != "frozen" or protocol.get("status") != "calibrated":
        raise ValueError("frozen targets and calibrated protocol required")
    if (len(set(args.pairs)) != len(args.pairs) or args.workers < 1
            or args.workers > int(os.environ.get("SLURM_CPUS_PER_TASK", "1"))
            or args.refine_limit < 1
            or any(p < 1 or p > len(target["target_frequencies"]) for p in args.pairs)):
        raise ValueError("invalid pair list or allocated worker count")
    args.output.mkdir(parents=True, exist_ok=False)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(replay_pair, args.inputs, args.output / f"b{p}_b{p + 1}",
                                   p, target["target_frequencies"][p - 1], protocol,
                                   args.refine_limit): p for p in args.pairs}
        for future in concurrent.futures.as_completed(futures):
            pair = futures[future]
            try:
                result = future.result()
            except Exception as exc:
                result = {"lower_band": pair, "status": "failed", "error": str(exc)}
            results.append(result)
            (args.output / "partial_results.json").write_text(json.dumps(results, indent=2), encoding="utf8")
            print(json.dumps({"lower_band": pair, "passed": result.get("passed"),
                              "status": result.get("status", "complete")}), flush=True)
    (args.output / "results.json").write_text(json.dumps(results, indent=2), encoding="utf8")
    if any(x.get("status") == "failed" for x in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

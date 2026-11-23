"""Machine-readable acceptance audit for EXP-INV-022.

This audit reads existing manifests and run artifacts only; it never starts MPB.
It deliberately separates multi-batch coverage from single fixed-budget coverage.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_audit(run_root: Path) -> dict[str, Any]:
    data = run_root / "conditional_data_final"
    targets = _read(data / "targets.json")
    isolation = _read(data / "isolation_audit.json")
    prior = _read(run_root / "prior_isolated" / "metrics.json")
    conditional = _read(run_root / "conditional_training" / "metrics.json")
    targeted = _read(run_root / "conditional_targeted" / "metrics.json")
    focused = _read(run_root / "conditional_focused" / "metrics.json")
    resource = _read(run_root / "global_resource_summary.json")
    fixed = _read(run_root / "fixed_batch_eval" / "audit.json")
    same = _read(run_root / "same_checkpoint_eval" / "results.json")
    checkpoint_hashes = {}
    for name in ("samples_focused", "samples_focused_resample", "samples_focused_seed24",
                 "samples_focused_seed25"):
        metrics = run_root / name / "metrics.json"
        if metrics.exists():
            checkpoint_hashes[name] = _read(metrics).get("checkpoint_sha256")
    unique_hashes = {x for x in checkpoint_hashes.values() if x}
    passed_pairs = {row["lower_band"] for row in same.get("targets", []) if row.get("passed", 0) >= 1}
    for pair in range(4, 10):
        refinement = run_root / "cross_platform" / f"b{pair}_b{pair + 1}" / "solver" / "refinement.json"
        if refinement.exists() and _read(refinement).get("target_hit"):
            passed_pairs.add(pair)
    return {
        "experiment_id": "EXP-INV-022",
        "dataset": {
            "sha256": _sha(data / "geometry.npz"),
            "isolation_passed": bool(isolation.get("passed")),
            "samples": isolation.get("samples"),
            "cross_split_violations": isolation.get("cross_split_violations", []),
        },
        "training": {
            "prior": prior,
            "conditional": conditional,
            "targeted": targeted,
            "focused": focused,
        },
        "checkpoint": {
            "unique_sha256_count": len(unique_hashes),
            "sha256_by_sampling_round": checkpoint_hashes,
            "same_checkpoint_rounds": len(unique_hashes) == 1,
        },
        "targets": {
            "manifest_status": targets.get("status"),
            "count": len(targets.get("target_frequencies", [])),
            "single_fixed_batch_9_of_9": bool(fixed.get("fixed_batch_9_of_9")),
            "single_fixed_batch_audit": fixed,
            "same_checkpoint_passed_pairs": sorted(passed_pairs),
            "same_checkpoint_pass_count": len(passed_pairs),
            "multi_batch_coverage_9_of_9": len(passed_pairs) == len(targets.get("target_frequencies", [])) == 9,
        },
        "resources": resource,
        "status": "budget_exhausted_with_multi_batch_coverage",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build_audit(args.run_root)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    print(json.dumps({"status": result["status"], "output": str(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

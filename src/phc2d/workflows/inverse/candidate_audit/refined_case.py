"""Immutable adaptive refinement of frozen inverse-audit candidates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from phc2d.artifacts.verified_json import read_checked_json
from phc2d.workflows.inverse.candidate_audit.case_manifest import select_case
from phc2d.replay.refined_candidate import evaluate_feedback_candidate


def run_case(manifest_path: str | Path, *, expected_sha256: str,
             refinement_path: str | Path, expected_refinement_sha256: str,
             case_index: int, output_root: str | Path, solver=None) -> Path:
    """Evaluate one candidate, retaining finite-grid numerical gates and provenance."""
    manifest, digest = read_checked_json(manifest_path, expected_sha256)
    options, options_digest = read_checked_json(refinement_path, expected_refinement_sha256)
    case = select_case(manifest, case_index)
    output = Path(output_root) / f"case_{case_index:04d}"
    output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    try:
        evaluated = evaluate_feedback_candidate(case.structure, k_points=case.k_points, config=case.solver_config,
            lower_band=manifest["lower_band"], refinement=options, solver=solver)
        trace = evaluated['traces'][0]
        results, arrays, history, provenance = [trace['row']], trace['arrays'], trace['history'], trace['provenance']
        payload = {"case_index": case_index, "source_index": case.record["source_index"],
                   "label": case.record["label"], "parameter_hash": case.structure.parameter_hash,
                   "manifest_sha256": digest, "refinement_sha256": options_digest,
                   "elapsed_s": time.monotonic() - start, "rows": results,
                   "solver_work": evaluated['solver_work'],
                   "arrays": {key: value.tolist() for key, value in arrays.items()},
                   "history": history, "provenance": provenance,
                   "evidence_scope": "exploratory_finite_local_refinement"}
        temp = output / "results.json.tmp"
        temp.write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf8")
        temp.replace(output / "results.json")
    except Exception as exc:
        (output / "failure.json").write_text(json.dumps({"case_index": case_index,
            "manifest_sha256": digest, "refinement_sha256": options_digest,
            "error_type": type(exc).__name__, "message": str(exc),
            "elapsed_s": time.monotonic() - start}, indent=2), encoding="utf8")
        raise
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Refine one frozen inverse-audit candidate")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--refinement", required=True)
    parser.add_argument("--refinement-sha256", required=True)
    parser.add_argument("--case-index", required=True, type=int)
    parser.add_argument("--output-root", required=True)
    args = parser.parse_args()
    print(run_case(args.manifest, expected_sha256=args.manifest_sha256,
                   refinement_path=args.refinement, expected_refinement_sha256=args.refinement_sha256,
                   case_index=args.case_index, output_root=args.output_root))


if __name__ == "__main__":
    main()

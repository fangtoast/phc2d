"""Recompute EXP-FWD-031 test cells and complete three-seed summaries.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from phc2d.forward.evaluation.held_out_audit import audit_cell, read_records as _csv

import argparse
import json
import statistics
from pathlib import Path

import yaml

EXTERNAL_DIGESTS = {
    "dat007_12000": "badd2081180406d6eaac451d758c8d17259a23e13a2c00198b2c82059c9b85a8",
    "dat008_24000": "8c3721e03603a01dd5a8e5c8f6b183e8c70259a259e18ac2f53483585e04aa5c",
}


def audit_suite(suite: Path, *, require_complete: bool = False) -> dict:
    profile = yaml.safe_load((suite / "config.resolved.yaml").read_text(encoding="utf-8"))
    import h5py

    rows = _csv(suite / "task_manifest.csv")
    if len(rows) != 18 or len({r["case_id"] for r in rows}) != 18:
        raise ValueError("expected 18 unique source checkpoints per server")
    targets = {}
    for name, spec in profile["datasets"].items():
        path = Path(profile["dataset_root"]) / Path(spec["path"]).name
        with h5py.File(path, "r") as handle:
            targets[name] = (spec["sha256"], int(len(handle["idx_test"])))
    targets.update({name: (digest, 12000 if name == "dat007_12000" else 24000)
                    for name, digest in EXTERNAL_DIGESTS.items()})
    cells, missing, failed = [], [], []
    for row in rows:
        for target, (digest, count) in targets.items():
            out = suite / "test" / row["case_id"] / target
            if (out / "results.json").is_file():
                cells.append(audit_cell(out, row, target, digest, count))
            else:
                missing.append(f"{row['case_id']}:{target}")
            claim = suite / "test_claims" / row["case_id"] / target
            if (claim / "failure.json").is_file():
                failed.append(f"{row['case_id']}:{target}")
    by_group = {}
    for cell in cells:
        domain = next(name for name in profile["domains"] if cell["case_id"].startswith(name + "_"))
        by_group.setdefault((domain, cell["model"], cell["target"]), []).append(cell)
    summaries = []
    for (domain, model, target), group in sorted(by_group.items()):
        if {cell["seed"] for cell in group} != {0, 1, 2} or len(group) != 3:
            continue
        values = [cell["bands_1_10_mre_pct"] for cell in group]
        summaries.append(dict(source_domain=domain, model=model, target=target,
                              role="native_test" if domain == target else
                                   "new_geometry_transfer" if target.startswith("dat") else "cross_domain_test",
                              seeds=[0, 1, 2], bands_1_10_mre_mean_pct=statistics.fmean(values),
                              bands_1_10_mre_sample_std_pct=statistics.stdev(values)))
    report = dict(status="complete" if len(cells) == 108 and len(summaries) == 36 and not failed else "partial",
                  expected_cells=108, verified_cells=len(cells), missing_cells=missing,
                  failed_cells=failed, expected_three_seed_groups=36,
                  verified_three_seed_groups=len(summaries), cells=cells, three_seed_groups=summaries)
    if require_complete and report["status"] != "complete":
        raise ValueError(f"local test suite incomplete: {len(cells)}/108 cells, {len(summaries)}/36 groups")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--suite", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    report = audit_suite(args.suite, require_complete=args.require_complete)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("status", "verified_cells", "verified_three_seed_groups")}), flush=True)


if __name__ == "__main__":
    main()

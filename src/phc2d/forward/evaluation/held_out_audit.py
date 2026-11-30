"""Reconcile held-out aggregate metrics with the archived per-sample rows."""

from __future__ import annotations

import csv
import json
import math
import statistics
from pathlib import Path

import numpy as np
from phc2d.data.full_cell_mixed import file_sha256 as file_digest


def read_records(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def audit_cell(out: Path, row: dict, target: str, expected_sha: str,
               expected_count: int) -> dict:
    """Verify provenance and recompute aggregate metrics from raw rows."""
    result = json.loads((out / "results.json").read_text(encoding="utf-8"))
    metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    samples = read_records(out / "per_sample_metrics.csv")
    bands = read_records(out / "per_band_metrics.csv")
    source = Path(row["run_dir"])
    source_result = json.loads((source / "results.json").read_text(encoding="utf-8"))
    if (result["status"] != "test_complete" or result["model"] != row["model"] or
            Path(result["source_run"]) != source or result["target_sha256"] != expected_sha or
            result["checkpoint_sha256"] != source_result["checkpoint_sha256"] or
            file_digest(source / "model.pt") != result["checkpoint_sha256"]):
        raise ValueError(f"test/source identity mismatch: {out}")
    if len(samples) != expected_count or len({int(s["dataset_index"]) for s in samples}) != expected_count:
        raise ValueError(f"missing or duplicate test samples: {out}")
    if result["sample_count"] != expected_count or metrics["samples"] != expected_count:
        raise ValueError(f"sample count mismatch: {out}")
    full = np.asarray([float(s["full_matrix_mre_pct"]) for s in samples], dtype=np.float64)
    b2 = np.asarray([float(s["bands_2_10_mre_pct"]) for s in samples], dtype=np.float64)
    per_band = np.asarray([float(b["mre_pct"]) for b in bands], dtype=np.float64)
    if not (np.isfinite(full).all() and np.isfinite(b2).all() and np.isfinite(per_band).all()):
        raise ValueError(f"nonfinite test metrics: {out}")
    if [int(b["band_one_based"]) for b in bands] != list(range(1, len(bands) + 1)):
        raise ValueError(f"per-band order mismatch: {out}")
    checks = ((full.mean(), metrics["bands_1_10_mre_pct"]),
              (b2.mean(), metrics["bands_2_10_mre_pct"]),
              (np.percentile(full, 95), metrics["sample_p95_mre_pct"]),
              (per_band.mean(), metrics["bands_1_10_mre_pct"]),
              (per_band[1:].mean(), metrics["bands_2_10_mre_pct"]))
    if any(not math.isclose(float(actual), float(saved), rel_tol=1e-8, abs_tol=1e-8)
           for actual, saved in checks):
        raise ValueError(f"aggregate metrics disagree with raw rows: {out}")
    by_family = {}
    if target.startswith("dat"):
        for sample in samples:
            by_family.setdefault(sample.get("family"), []).append(float(sample["full_matrix_mre_pct"]))
        expected_families = 6 if target == "dat007_12000" else 12
        if len(by_family) != expected_families or any(len(values) != 2000 for values in by_family.values()):
            raise ValueError(f"new-geometry family evidence incomplete: {out}")
    return dict(case_id=row["case_id"], model=row["model"], seed=int(row["seed"]),
                target=target, sample_count=expected_count,
                source_status=source_result["status"],
                bands_1_10_mre_pct=float(full.mean()), bands_2_10_mre_pct=float(b2.mean()),
                sample_p95_mre_pct=float(np.percentile(full, 95)),
                checkpoint_sha256=result["checkpoint_sha256"],
                target_sha256=result["target_sha256"],
                family_mre_pct={str(name): statistics.fmean(values) for name, values in by_family.items()},
                equal_family_mre_pct=(statistics.fmean(statistics.fmean(values)
                                      for values in by_family.values()) if by_family else None),
                evaluation_source_sha256=result.get("evaluation_source_sha256", "legacy_first_batch"))

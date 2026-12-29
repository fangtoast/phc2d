"""Compare frozen band predictors on disjoint calibration and evaluation cells."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import yaml

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.evaluation.band_pair_diagnostics import evaluate_band_pairs
from phc2d.forward.evaluation.gap_screening import (
    evaluate_screening,
    fit_screening_thresholds,
    screening_contrasts,
)
from phc2d.runs.core import write_json
from phc2d.surrogates.full_cell import FrozenBandAdapter


def _read(path):
    return json.loads(path.read_bytes())


def _freeze(path, content):
    """On recovery require exact agreement with the previously recorded evidence."""
    if path.exists():
        if _read(path) != content:
            raise ValueError(f"changed frozen record: {path}")
    else:
        write_json(path.with_suffix(".tmp"), content).replace(path)
    return file_sha256(path)


def _roles(config_path, cfg, root):
    lock = _read(root / "roster_lock.json")
    roster = _read(root / "calibration_roster.json")
    plan = root / "sample_plan.jsonl"
    resource = _read(root / "resource.json")
    if (roster["status"] != "passed" or roster["deduplication"]["collisions"] != 0
            or not file_sha256(config_path) == lock["config_sha256"] == resource["config_sha256"]
            == roster["config_sha256"]
            or lock["roster_sha256"] != file_sha256(root / "calibration_roster.json")
            or not lock["plan_sha256"] == roster["plan_sha256"] == file_sha256(plan)):
        raise ValueError("unverified calibration roster or changed experiment inputs")
    rows = [json.loads(line) for line in plan.read_bytes().splitlines()]
    n = cfg["dataset"]["sample_count"]
    quota = cfg["calibration"]["per_stratum_per_group"]
    if (len(rows) != n or len(roster["area_hashes"]) != n
            or any(r["sample_index"] != i or r["split"] != "val" for i, r in enumerate(rows))
            or len({row["sample_id"] for row in rows}) != n):
        raise ValueError("expected a complete, unique validation plan")
    cal, test = roster["calibration_indices"], roster["evaluation_indices"]
    strata = {row["stratum"] for row in rows}
    if (len(strata) != cfg["generator"]["material_fraction_strata"]
            or sorted(cal + test) != list(range(n))
            or any(ids != sorted(ids) or any(sum(rows[i]["stratum"] == s for i in ids) != quota
                                              for s in strata) for ids in (cal, test))):
        raise ValueError("roles must be disjoint, complete and stratified")
    return lock, roster, [row["sample_id"] for row in rows]


def _source(spec):
    source = Path(spec["source_suite"])
    results = source / "results.json"
    snapshot = source / "config.resolved.yaml"
    if (file_sha256(results) != spec["source_results_sha256"]
            or file_sha256(snapshot) != spec["source_config_sha256"]):
        raise ValueError("source campaign hash mismatch")
    proof = _read(results)
    if (proof["usage"] != "validation_only" or proof["test_executed"] or proof["pilot_eligible"]
            or proof["completed_seeds"] != [str(spec["seed"])] or proof["completed_arms"] != 4
            or set(spec["checkpoint_sha256"]) != set("ABCD") or spec["reference"] != "A"):
        raise ValueError("expected four frozen validation-only pilot arms")
    return yaml.safe_load(snapshot.read_text(encoding="utf-8"))


def _verify_generation(cfg, root, dataset):
    resolved = yaml.safe_load((root / "config.resolved.yaml").read_text(encoding="utf-8"))
    options = resolved.pop("run_options")
    metrics = _read(root / "metrics.json")
    proof = _read(root / "solver_provenance.json")
    manifest = yaml.safe_load((root / "dataset_manifest.yaml").read_text(encoding="utf-8"))
    boundary = "wsl_meep_env_real_mpb"
    if (resolved != cfg or any(x is not None for x in options.values())
            or not metrics["real_mpb_generation_completed"] or metrics["solver_failure_rate"] != 0
            or _read(root / "run.meta.json")["validation_boundary"] != boundary
            or proof["execution_boundary"] != boundary or not proof["real_mpb_generation_eligible"]
            or proof["backend"] != "meep.mpb.ModeSolver" or proof["solver"] != cfg["solver"]
            or cfg["solver"]["use_proxy"] or manifest["sample_count"] != cfg["dataset"]["sample_count"]
            or manifest["split"] != cfg["dataset"]["split"]
            or not manifest["dataset_sha256"] == proof["dataset_file_hash"] == file_sha256(dataset)):
        raise ValueError("expected the complete registered WSL MPB run and intact dataset")
    return manifest["dataset_sha256"]


def _inputs(handle, cfg, source, ids, roster):
    field = cfg["calibration"]["grid_field"]
    points = np.ascontiguousarray(handle["k_points"], dtype=np.float32)
    shape = (len(ids), len(points), cfg["solver"]["num_bands"])
    if (field != source["dataset"]["grid_field"] or list(handle["sample_id"].asstr()[:]) != ids
            or handle["Wh"].shape != shape or not np.isfinite(points).all()
            or hashlib.sha256(points.tobytes()).hexdigest() != source["k_points_sha256"]
            or len(handle["idx_train"]) or len(handle["idx_test"])
            or sorted(handle["idx_val"][:]) != list(range(len(ids)))):
        raise ValueError("dataset identities, roles or k grid differ from the frozen inputs")
    masks = handle[field][:]
    if (len(masks) != len(ids) or not np.isfinite(masks).all()
            or [hash_raster_content(m, material_kind="area_fraction") for m in masks]
            != roster["area_hashes"]):
        raise ValueError("generated model inputs differ from the frozen geometries")
    return masks, shape

def _predict(masks, shape, source, spec, out, identity):
    size = spec["batch_size"]
    parent = Path(spec["source_suite"]) / f"seed_{spec['seed']}"
    predictions, hashes = {}, {}
    for arm, sha in spec["checkpoint_sha256"].items():
        path = out / f"{arm}.npy"
        proof = out / f"{arm}.json"
        checkpoint = parent / arm / "model.pt"
        if proof.exists():
            row = _read(proof)
            if (row["inputs"] != identity or row["checkpoint_sha256"] != sha
                    or file_sha256(checkpoint) != sha or row["prediction_sha256"] != file_sha256(path)):
                raise ValueError(f"stale prediction for {arm}")
            pred = np.load(path, allow_pickle=False)
        else:
            adapter = FrozenBandAdapter(checkpoint, sha256=sha, device="cpu")
            if (adapter.selection_split != "validation"
                    or adapter.k_points_sha256 != source["k_points_sha256"]):
                raise ValueError("checkpoint split or grid mismatch")
            start = time.perf_counter()
            pred = np.concatenate([adapter.predict(masks[i:i+size])
                                   for i in range(0, len(masks), size)])
            elapsed = time.perf_counter() - start
            if pred.shape != shape or not np.isfinite(pred).all():
                raise ValueError(f"invalid predictions for {arm}")
            np.save(path, pred, allow_pickle=False)
            _freeze(proof, dict(inputs=identity, checkpoint_sha256=sha, device="cpu",
                                prediction_sha256=file_sha256(path), seconds=elapsed,
                                samples_per_second=len(masks) / elapsed))
        hashes[arm] = file_sha256(path)
        predictions[arm] = pred
    return predictions, hashes


def _diagnose(truth, predictions, ids, evaluation):
    scores, physical = {}, {}
    for name, spectra in predictions.items():
        physical[name], arrays = evaluate_band_pairs(truth, spectra[ids], **evaluation)
        scores[name] = arrays["pred_gap"]
    return arrays["true_gap"], scores, physical


def _compare(truth, scores, thresholds, spec):
    width = spec["narrow_max"]
    return dict(
        arms=evaluate_screening(truth, scores, thresholds, narrow_max=width),
        paired_counts=screening_contrasts(truth, scores, thresholds, narrow_max=width,
                                         replicates=spec["bootstrap_replicates"]),
    )


def run(config_path: Path, run_dir: Path) -> Path:
    """Use frozen predictors only. Freeze cutoffs before accessing evaluation spectra."""
    import h5py

    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    spec = cfg["screening"]
    out = run_dir / "screening"
    lock, roster, ids = _roles(config_path, cfg, run_dir)
    source = _source(spec)
    dataset = Path(cfg["dataset"]["output_path"])
    identity = dict(**lock, dataset_sha256=_verify_generation(cfg, run_dir, dataset))
    out.mkdir(exist_ok=True)
    cal, evaluation = roster["calibration_indices"], roster["evaluation_indices"]
    with h5py.File(dataset, "r") as h:
        masks, shape = _inputs(h, cfg, source, ids, roster)
        pred, hashes = _predict(masks, shape, source, spec, out, identity)
        truth, scores, _ = _diagnose(h["Wh"][cal], pred, cal, source["evaluation"])
        fit = fit_screening_thresholds(truth, scores, reference=spec["reference"])
        frozen = dict(inputs=identity, predictions_sha256=hashes, **fit)
        digest = _freeze(out / "thresholds.json", frozen)
        truth, scores, physical = _diagnose(h["Wh"][evaluation], pred, evaluation, source["evaluation"])

    zero = {arm: [0.0] * truth.shape[1] for arm in scores}
    stats = dict(physical=physical, strict_zero=_compare(truth, scores, zero, spec),
                 screening=_compare(truth, scores, fit["thresholds"], spec))
    metrics = _freeze(out / "metrics.json", stats)
    _freeze(out / "results.json", dict(
        usage="independent_screening_diagnostic", calibration_cells=len(cal),
        evaluation_cells=len(evaluation), inputs=identity, thresholds_sha256=digest,
        metrics_sha256=metrics, test_executed=False, trained=False, promotion=False,
    ))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    print(run(args.config, args.run_dir))

"""Replay frozen band-edge correction heads across two archived candidate pools."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from dataclasses import asdict
from pathlib import Path
from time import perf_counter_ns

import numpy as np
import yaml

from phc2d.forward.evaluation.edge_calibration import fit_edge_correction
from phc2d.forward.evaluation.pool_ranking import evaluate_margin_ranking


def _read_pool(path, pool_size):
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = sorted(csv.DictReader(file), key=lambda row: int(row["pool_index"]))
    if [int(row["pool_index"]) for row in rows] != list(range(pool_size)):
        raise ValueError(f"incomplete or duplicated candidate IDs in {path}")
    hashes = [row["geometry_sha256"] for row in rows]
    if len(set(hashes)) != pool_size or any(len(key) != 64 for key in hashes):
        raise ValueError(f"invalid geometry identities in {path}")
    return rows


def _matrix(rows, prefix):
    return np.array([[float(row[prefix + "_lower"]), float(row[prefix + "_upper"])]
                     for row in rows], dtype=np.float64)


def _flags(rows, name):
    parse = {"true": True, "false": False, "1": True, "0": False}
    return np.array([parse[row[name].lower()] for row in rows], dtype=bool)


def _margin(edges, frequency):
    return np.minimum(frequency - edges[:, 0], edges[:, 1] - frequency)


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _assess(rows, observed, predicted, frequency, budget):
    scores = _margin(predicted, frequency)
    truth = _margin(observed, frequency)
    positive = truth > 0
    if not np.array_equal(positive, _flags(rows, "coarse_hit")):
        raise ValueError("CSV coarse labels disagree with physical-frequency edges")
    selection = evaluate_margin_ranking(
        np.arange(len(rows)), scores, positive, _flags(rows, "dense_confirmed"),
        _flags(rows, "dense_reviewed"), budget=budget,
    )
    decision = scores > 0
    return {
        "edge_mae": np.abs(predicted - observed).mean(axis=0).tolist(),
        "edge_bias": (predicted - observed).mean(axis=0).tolist(),
        "margin_mae": float(np.abs(scores - truth).mean()),
        "threshold": {"tp": int(sum(positive & decision)), "fn": int(sum(positive & ~decision)),
                      "fp": int(sum(~positive & decision)), "tn": int(sum(~positive & ~decision))},
        "ranking": selection,
    }


def _time_head(head, edges):
    for _ in range(10):
        head.predict(edges)
    durations = []
    for _ in range(100):
        start = perf_counter_ns()
        head.predict(edges)
        durations.append((perf_counter_ns() - start) / 1000)
    return float(np.median(durations))


def run(config_path, output):
    config_text = config_path.read_text(encoding="utf-8")
    config = yaml.safe_load(config_text)
    reference = Path(config["reference_run"])
    frozen = Path(config["frozen_selection"])
    selection = json.loads(frozen.read_text(encoding="utf-8"))
    fit_archive = reference / config["fit_subdir"] / "results.json"
    fit_identity = json.loads(fit_archive.read_text(encoding="utf-8"))
    if (_sha256(frozen) != config["frozen_selection_sha256"]
            or selection["experiment_id"] != config["fit_pool"]
            or selection["source_pool_sha256"] != fit_identity["candidate_npz_sha256"]
            or (fit_identity["protocol"]["band"], fit_identity["protocol"]["f"], fit_identity["protocol"]["k_count"])
            != (config["target"]["lower_band"], config["target"]["frequency"], config["target"]["wavevectors"])):
        raise ValueError("selection, calibration pool or solver target identity mismatch")
    chosen = selection["arms"][config["fit_arm"]]
    if (not selection["selection_before_mpb"] or len(set(chosen)) != config["fit_count"]
            or len(chosen) != config["fit_count"]
            or any(i not in range(config["pool_size"]) for i in chosen)):
        raise ValueError("calibration selection identity disagrees with the frozen protocol")
    metrics, predictions = {}, {}
    manifest = {"input_sha256": {}, "calibration_indices": chosen}
    first_keys = None
    for model in config["models"]:
        fit_path = reference / config["fit_subdir"] / f"{model}.csv"
        eval_path = reference / config["evaluation_subdir"] / f"{model}.csv"
        eval_archive = eval_path.with_suffix(".json")
        eval_identity = json.loads(eval_archive.read_text(encoding="utf-8"))
        if (_sha256(fit_path) != fit_identity["arms"][model]["csv_sha256"]
                or _sha256(eval_path) != config["evaluation_csv_sha256"][model]
                or fit_identity["arms"][model]["sha256"] != eval_identity["checkpoint_sha256"]):
            raise ValueError(f"{model}: checkpoint or pool predictions differ from frozen inputs")
        fit_rows = _read_pool(fit_path, config["pool_size"])
        fit_rows = [fit_rows[i] for i in chosen]
        eval_rows = _read_pool(eval_path, config["pool_size"])
        keys = tuple(tuple((r["geometry_sha256"], float(r["true_lower"]), float(r["true_upper"]),
                            r.get("coarse_hit"), r.get("dense_reviewed"), r.get("dense_confirmed"))
                           for r in rows) for rows in (fit_rows, eval_rows))
        if {t[0] for t in keys[0]} & {t[0] for t in keys[1]}:
            raise ValueError("calibration and evaluation contain identical geometry")
        if first_keys is not None and keys != first_keys:
            raise ValueError("models disagree on candidate identities or reference edges")
        first_keys = keys
        for path in (config_path, frozen, fit_archive, eval_archive, fit_path, eval_path):
            manifest["input_sha256"][path.as_posix()] = _sha256(path)
        fit_x, fit_y = _matrix(fit_rows, "pred"), _matrix(fit_rows, "true")
        eval_x, eval_y = _matrix(eval_rows, "pred"), _matrix(eval_rows, "true")
        fits = {}
        for method in config["heads"]:
            head = fit_edge_correction(fit_x, fit_y, method=method, ridge_strength=config["ridge_strength"])
            corrected = head.predict(eval_x)
            result = _assess(eval_rows, eval_y, corrected, config["target"]["frequency"], config["query_budget"])
            result["coefficients"] = {name: value.tolist() for name, value in asdict(head).items()}
            result["head_only_cpu_p50_us_per_pool"] = _time_head(head, eval_x)
            fits[method] = result
            predictions[f"{model}_{method}"] = corrected
        ref = fits["identity"]
        for method, result in fits.items():
            if method != "identity":
                result["worth_confirming"] = bool(
                    result["margin_mae"] < ref["margin_mae"]
                    and all(result["ranking"][key] >= ref["ranking"][key]
                            for key in ("coarse_hits", "dense_confirmed"))
                )
        metrics[model] = fits
    output.mkdir(parents=True, exist_ok=True)
    (output / "config.resolved.yaml").write_text(config_text, encoding="utf-8")
    decisions = {model: {method: outcome["worth_confirming"] for method, outcome in fits.items()
                         if method != "identity"} for model, fits in metrics.items()}
    for name, payload in (("run.meta", manifest), ("metrics", metrics), ("results", decisions)):
        (output / f"{name}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    np.savez_compressed(output / "predictions.npz", **predictions)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    for name, outcomes in run(args.config, args.output).items():
        for label, metrics in outcomes.items():
            print(name, label, metrics["margin_mae"], metrics["ranking"]["coarse_hits"],
                  metrics["ranking"]["dense_confirmed"], metrics.get("worth_confirming"))

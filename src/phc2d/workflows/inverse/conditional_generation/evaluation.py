"""Run fixed-budget MPB replay for frozen multi-band diffusion candidates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from phc2d.inverse.generative.mask_selection import freeze_candidates
from phc2d.replay.generated_masks import select_for_refinement


def freeze_protocol(calibrations: list[Path], output: Path) -> dict:
    """Freeze a numerical protocol only after independent development checks."""
    if len(calibrations) < 2:
        raise ValueError("at least two development calibration structures are required")
    if output.exists():
        raise FileExistsError(output)
    sources, settings, band_pairs = [], set(), set()
    for directory in calibrations:
        identity_path, result_path = directory / "identity.json", directory / "refinement.json"
        identity = json.loads(identity_path.read_text(encoding="utf8"))
        result = json.loads(result_path.read_text(encoding="utf8"))
        settings.add((int(identity["base_resolution"]), tuple(identity["resolution_levels"]),
                      bool(identity["fine_sampling_gate"]), float(identity["tolerance"]),
                      tuple(identity.get("grid_sides", (9, 17, 25)))))
        band_pairs.add(int(identity["lower_band"]))
        sources.append({"identity_sha256": hashlib.sha256(identity_path.read_bytes()).hexdigest(),
                        "result_sha256": hashlib.sha256(result_path.read_bytes()).hexdigest(),
                        "lower_band": identity["lower_band"], "numerical_gate": result["numerical_gate"],
                        "sampling_error": result["sampling_error"],
                        "resolution_error": result["resolution_error"]})
    if len(settings) != 1 or len(band_pairs) < 2:
        raise ValueError("calibrations need matching protocol and distinct band pairs")
    base, levels, fine_gate, tolerance, grid_sides = next(iter(settings))
    passed = all(row["numerical_gate"] for row in sources) and fine_gate and tolerance == .0005
    result = {"status": "calibrated" if passed else "calibration_failed",
              "base_resolution": base, "resolution_levels": levels,
              "grid_sides": grid_sides,
              "fine_sampling_gate": fine_gate, "tolerance": tolerance,
              "interpretation": "finite grid and local extremum evidence",
              "development_calibrations": sources}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def _plot_validation(mask: Path, spectrum: Path, destination: Path, *, lower_band: int,
                     frequency: float) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cell = np.load(mask)
    with np.load(spectrum) as data:
        bands = data["bands"]
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.4))
    axes[0].imshow(cell, cmap="gray", vmin=0, vmax=1)
    axes[0].set_title("Generated unit cell")
    axes[0].axis("off")
    for band in range(bands.shape[1]):
        color = "tab:blue" if band in (lower_band - 1, lower_band) else ".7"
        axes[1].plot(bands[:, band], ".", markersize=1.4, color=color)
    axes[1].axhline(frequency, color="tab:red", linestyle="--", linewidth=1)
    axes[1].set(xlabel="Sampled BZ point index", ylabel="Frequency (a/λ)",
                title=f"B{lower_band}–B{lower_band + 1}")
    fig.tight_layout()
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def _bounded_solver(command: list[str], log: Path, *, cpu_seconds: float, workers: int,
                    progress=None) -> dict:
    """Bound solver CPU conservatively by wall seconds times worker count."""
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    started = time.monotonic()
    # Reserve a two-poll shutdown margin so monitoring and termination do not
    # themselves push the conservative wall-times-workers bound past budget.
    stop_limit = max(0., cpu_seconds - 2 * workers)
    if stop_limit == 0:
        return {"status": "cpu_budget_exhausted", "cpu_seconds_upper_bound": 0.}
    with log.open("w", encoding="utf8") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                   env=env, start_new_session=True)
        last_update = 0.
        while process.poll() is None:
            elapsed = time.monotonic() - started
            if progress is not None and elapsed - last_update >= 15:
                progress(min(cpu_seconds, (elapsed + 15) * workers))
                last_update = elapsed
            if elapsed * workers >= stop_limit:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait()
                return {"status": "cpu_budget_exhausted",
                        "cpu_seconds_upper_bound": (time.monotonic() - started) * workers}
            time.sleep(1)
    return {"status": "complete" if process.returncode == 0 else "failed",
            "exit_code": process.returncode,
            "cpu_seconds_upper_bound": (time.monotonic() - started) * workers}


def reconcile_solver_budget(run_root: Path, ledger: dict) -> dict:
    """Include completed exploratory and calibration MPB shard runtimes."""
    seconds = 0.
    count = 0
    for directory in run_root.iterdir():
        if not (directory.name.startswith(("sparse_b", "calibration_", "rescan_mpb", "b3_dense_probe", "b3_offset"))
                and directory.is_dir()):
            continue
        for path in directory.rglob("shards/*.json"):
            payload = json.loads(path.read_text(encoding="utf8"))
            seconds += max(0., float(payload.get("solve_time_s") or 0.))
            count += 1
    estimate = float(ledger["cpu_preparation_and_tests_allowance_s"]) + 1.2 * seconds
    ledger["mpb_shard_wall_seconds"] = seconds
    ledger["mpb_completed_shard_count"] = count
    ledger["cpu_reserved_or_used_upper_bound_s"] = max(
        float(ledger["cpu_reserved_or_used_upper_bound_s"]), estimate)
    return ledger


def evaluation_status(results: list[dict], expected_pairs: int, remaining: float) -> str:
    """Do not label a stopped candidate or incomplete selection as complete."""
    if (remaining <= 0 or len(results) < expected_pairs
            or any(row.get("status") == "cpu_budget_exhausted" for row in results)):
        return "cpu_budget_exhausted"
    return "evaluation_complete"


def run_evaluation(samples: Path, data: Path, targets: Path, protocol: Path,
                   ledger_path: Path, output: Path, *, workers: int = 4,
                   pairs: list[int] | None = None) -> dict:
    """Freeze, coarse replay, and refine candidates under one CPU budget."""
    target_manifest = json.loads(targets.read_text(encoding="utf8"))
    chosen_pairs = list(range(1, len(target_manifest["target_frequencies"]) + 1)) if pairs is None else pairs
    if (len(set(chosen_pairs)) != len(chosen_pairs) or not chosen_pairs
            or any(p < 1 or p > len(target_manifest["target_frequencies"]) for p in chosen_pairs)):
        raise ValueError("pair selection must contain unique valid lower-band indices")
    sampling = json.loads((samples / "metrics.json").read_text(encoding="utf8"))
    calibration = json.loads(protocol.read_text(encoding="utf8"))
    if sampling["status"] != "sampling_complete" or target_manifest["status"] != "frozen":
        raise ValueError("sampling and target support must be complete")
    if hashlib.sha256(targets.read_bytes()).hexdigest() != sampling["targets_sha256"]:
        raise ValueError("sampling and evaluation target manifests differ")
    if calibration["status"] != "calibrated":
        raise ValueError("the numerical protocol must pass development calibration")
    if output.exists():
        raise FileExistsError(output)
    ledger = reconcile_solver_budget(ledger_path.parent,
                                     json.loads(ledger_path.read_text(encoding="utf8")))
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf8")
    remaining = float(ledger["cpu_core_budget_s"]) - float(ledger["cpu_reserved_or_used_upper_bound_s"])
    if remaining <= 0:
        raise ValueError("no CPU budget remains")
    output.mkdir(parents=True)
    with np.load(data / "geometry.npz") as dataset:
        masks = dataset["binary_mask"]
        train = np.flatnonzero(dataset["split"] == "train")
        np.savez_compressed(output / "training_adapter.npz", binary_mask=masks, idx_train=train)
    results = []
    def record_progress(used: float) -> None:
        ledger["cpu_reserved_or_used_upper_bound_s"] = float(ledger["cpu_core_budget_s"]) - remaining + used
        temporary = ledger_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(ledger, indent=2), encoding="utf8")
        temporary.replace(ledger_path)

    for pair in chosen_pairs:
        frequency = target_manifest["target_frequencies"][pair - 1]
        pair_dir = output / f"b{pair}_b{pair + 1}"
        pair_dir.mkdir()
        source = samples / pair_dir.name / "samples.npz"
        selection = freeze_candidates(source, output / "training_adapter.npz",
                                      pair_dir / "selection", 16, min_component_pixels=4)
        result = {"lower_band": pair, "frequency": frequency,
                  "generated": selection["candidate_count"], "selected": selection["selected_count"],
                  "refinements": []}
        if not selection["selected_count"]:
            result["status"] = "no_valid_candidates"
            results.append(result)
            continue
        selected = pair_dir / "selection" / "selected.npz"
        command = [sys.executable, "-u", "-m", "phc2d.replay.generated_masks", "coarse",
                   "--input", str(selected), "--output", str(pair_dir / "coarse"),
                   "--workers", str(workers), "--lower-band", str(pair), "--frequency", str(frequency)]
        run = _bounded_solver(command, pair_dir / "coarse.log", cpu_seconds=remaining,
                              workers=workers, progress=record_progress)
        remaining -= run["cpu_seconds_upper_bound"]
        ledger["cpu_reserved_or_used_upper_bound_s"] = float(ledger["cpu_core_budget_s"]) - remaining
        ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf8")
        result["coarse"] = run
        if run["status"] != "complete":
            result["status"] = run["status"]
            results.append(result)
            if run["status"] == "cpu_budget_exhausted":
                break
            continue
        coarse_scores = json.loads((pair_dir / "coarse" / "scores.json").read_text(encoding="utf8"))
        computed = [row for row in coarse_scores if row.get("status") == "computed" and "gap" in row]
        result["coarse_computed"] = len(computed)
        result["coarse_target_hits"] = sum(bool(row["gap"]["sampled_target_hit"]) for row in computed)
        result["coarse_max_gap_ratio"] = max((row["gap"]["gap_ratio"] for row in computed
                                               if row["gap"]["gap_ratio"] is not None), default=None)
        picked = select_for_refinement(selected, pair_dir / "coarse" / "scores.json",
                                       pair_dir / "refinement_selection", limit=2)
        for candidate in picked["selected"]:
            if remaining <= 0:
                result["status"] = "cpu_budget_exhausted"
                break
            candidate_id = candidate["coarse_id"]
            output_dir = pair_dir / candidate_id
            mask = pair_dir / "refinement_selection" / candidate["mask_file"]
            command = [sys.executable, "-u", "-m", "phc2d.replay.generated_masks", "refine",
                       "--mask", str(mask), "--output", str(output_dir), "--lower-band", str(pair),
                       "--frequency", str(frequency), "--base-resolution", str(calibration["base_resolution"]),
                       "--resolution-levels", *[str(x) for x in calibration["resolution_levels"]],
                       "--grid-sides", *[str(x) for x in calibration["grid_sides"]],
                       "--fine-sampling-gate"]
            run = _bounded_solver(command, pair_dir / f"{candidate_id}.log",
                                  cpu_seconds=remaining, workers=1, progress=record_progress)
            remaining -= run["cpu_seconds_upper_bound"]
            ledger["cpu_reserved_or_used_upper_bound_s"] = float(ledger["cpu_core_budget_s"]) - remaining
            ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf8")
            record = {"candidate_id": candidate_id, "solver": run}
            if run["status"] == "complete":
                record["validation"] = json.loads((output_dir / "refinement.json").read_text(encoding="utf8"))
                _plot_validation(mask, output_dir / "refined_spectrum.npz",
                                 pair_dir / f"{candidate_id}_bands.png",
                                 lower_band=pair, frequency=float(frequency))
            result["refinements"].append(record)
            if run["status"] == "cpu_budget_exhausted":
                result["status"] = run["status"]
                break
        result.setdefault("status", "completed")
        result["passed"] = sum(bool(r.get("validation", {}).get("target_hit")) for r in result["refinements"])
        results.append(result)
        (output / "partial_results.json").write_text(json.dumps(results, indent=2), encoding="utf8")
        print(json.dumps(result), flush=True)
        if result["status"] == "cpu_budget_exhausted":
            break
    consumed = float(ledger["cpu_core_budget_s"]) - remaining
    ledger["cpu_reserved_or_used_upper_bound_s"] = consumed
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf8")
    summary = {"targets": results, "all_nine_pass": len(results) == 9 and all(r.get("passed", 0) >= 1 for r in results),
               "coarse_candidate_calls": sum(r.get("coarse_computed", 0) for r in results),
               "refinement_candidate_calls": sum(len(r.get("refinements", [])) for r in results),
               "cpu_seconds_upper_bound_total": consumed,
               "status": evaluation_status(results, len(chosen_pairs), remaining)}
    (output / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    for name in ("samples", "data", "targets", "protocol", "ledger"):
        parser.add_argument(f"--{name}", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--calibrations", type=Path, nargs="+")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--pairs", type=int, nargs="+")
    args = parser.parse_args()
    if args.calibrations:
        result = freeze_protocol(args.calibrations, args.output)
    else:
        if any(x is None for x in (args.samples, args.data, args.targets, args.protocol, args.ledger)):
            parser.error("evaluation requires samples, data, targets, protocol, and ledger")
        result = run_evaluation(args.samples, args.data, args.targets, args.protocol,
                                args.ledger, args.output, workers=args.workers, pairs=args.pairs)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

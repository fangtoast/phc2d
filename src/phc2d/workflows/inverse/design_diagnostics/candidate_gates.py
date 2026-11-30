"""Check candidate and solver metrics against inverse-design acceptance thresholds."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Mapping

import yaml

from phc2d.runs import (
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_metrics,
    write_resolved_config,
    write_results,
)
from phc2d.workflows.inverse.design_diagnostics.evidence import (
    _as_mapping,
    _experiment_id,
    _read_csv,
    _read_json,
    _read_yaml,
    _source_config_from_run_meta,
    _to_bool,
    _to_float,
    _write_csv,
)


def _evaluate_min(value: float | None, threshold: float | None) -> tuple[bool, str | None]:
    if threshold is None:
        return True, None
    if value is None:
        return False, f"missing >= {threshold}"
    return value >= threshold, None if value >= threshold else f"{value} < {threshold}"


def _evaluate_max(value: float | None, threshold: float | None) -> tuple[bool, str | None]:
    if threshold is None:
        return True, None
    if value is None:
        return False, f"missing <= {threshold}"
    return value <= threshold, None if value <= threshold else f"{value} > {threshold}"


def _candidate_gate(sample_dir: Path, thresholds: Mapping[str, Any]) -> tuple[dict[str, Any], list[str]]:
    metrics = _read_json(sample_dir / "metrics.json")
    failures: list[str] = []

    validity = _to_float(metrics.get("validity_rate"))
    unique = _to_float(metrics.get("unique_rate"))
    p10 = _to_float(metrics.get("nearest_neighbor_hamming_p10"))
    best = _to_float(metrics.get("best_of_k_surrogate_mre_bands_2_10"))

    checks = [
        ("validity_rate", *_evaluate_min(validity, _to_float(thresholds.get("validity_rate_min")))),
        ("unique_rate", *_evaluate_min(unique, _to_float(thresholds.get("unique_rate_min")))),
        (
            "nearest_neighbor_hamming_p10",
            *_evaluate_min(p10, _to_float(thresholds.get("nearest_neighbor_hamming_p10_min"))),
        ),
        (
            "best_of_k_surrogate_mre_bands_2_10",
            *_evaluate_max(best, _to_float(thresholds.get("best_of_k_surrogate_mre_bands_2_10_max"))),
        ),
    ]
    for key, passed, reason in checks:
        if not passed:
            failures.append(f"{key}: {reason}")

    row = {
        "row_id": "candidate_preflight",
        "gate": "candidate_health",
        "evidence_type": "surrogate_side_sample",
        "source_run_dir": str(sample_dir),
        "experiment_id": _experiment_id(sample_dir, "inverse_sample"),
        "validation_boundary": "surrogate_side_no_mpb_meep",
        "diagnostic_only": False,
        "preflight_override": False,
        "gate_pass": not failures,
        "gate_status": "pass" if not failures else "fail",
        "failure_reasons": "; ".join(failures),
        "targets": _to_float(metrics.get("targets")),
        "target_seed_evaluations": _to_float(metrics.get("target_seed_evaluations")),
        "candidate_dim": _to_float(metrics.get("candidate_dim")),
        "validity_rate": validity,
        "validity_rate_min": _to_float(thresholds.get("validity_rate_min")),
        "unique_rate": unique,
        "unique_rate_min": _to_float(thresholds.get("unique_rate_min")),
        "nearest_neighbor_hamming_p10": p10,
        "nearest_neighbor_hamming_p10_min": _to_float(thresholds.get("nearest_neighbor_hamming_p10_min")),
        "nearest_neighbor_hamming_mean": _to_float(metrics.get("nearest_neighbor_hamming_mean")),
        "duplicate_cluster_count": _to_float(metrics.get("duplicate_cluster_count")),
        "largest_duplicate_cluster_fraction": _to_float(metrics.get("largest_duplicate_cluster_fraction")),
        "best_of_k_surrogate_mre_bands_2_10": best,
        "best_of_k_surrogate_mre_bands_2_10_max": _to_float(
            thresholds.get("best_of_k_surrogate_mre_bands_2_10_max")
        ),
        "surrogate_replay_gap_bands_2_10_pct": None,
        "best_of_k_replay_mre_bands_2_10_pct": None,
        "gap_f1": None,
        "mpb_replay_success_rate": None,
        "replay_backend": None,
    }
    return row, failures


def _replay_gate(replay_dir: Path, thresholds: Mapping[str, Any]) -> tuple[dict[str, Any], list[str]]:
    metrics = _read_json(replay_dir / "metrics.json")
    source_config = _source_config_from_run_meta(replay_dir)
    replay_cfg = _as_mapping(source_config.get("replay"), name="source replay config")
    failures: list[str] = []

    backend = str(metrics.get("replay_backend", replay_cfg.get("backend", "")))
    success = _to_float(metrics.get("mpb_replay_success_rate"))
    diagnostic_only = _to_bool(replay_cfg.get("diagnostic_only"), default=False)
    preflight_override = _to_bool(replay_cfg.get("preflight_override"), default=False)

    if _to_bool(thresholds.get("require_real_mpb"), default=True) and backend != "real_mpb":
        failures.append(f"replay_backend: {backend} != real_mpb")
    min_success = _to_float(thresholds.get("mpb_replay_success_rate_min"), 1.0)
    success_pass, success_reason = _evaluate_min(success, min_success)
    if not success_pass:
        failures.append(f"mpb_replay_success_rate: {success_reason}")
    if _to_bool(thresholds.get("require_not_diagnostic_for_pass"), default=True):
        if diagnostic_only:
            failures.append("diagnostic_only replay cannot promote stage gate")
        if preflight_override:
            failures.append("preflight_override replay cannot promote stage gate")

    status = "diagnostic_only" if diagnostic_only or preflight_override else ("pass" if not failures else "fail")
    row = {
        "row_id": "real_mpb_replay",
        "gate": "replay_validation",
        "evidence_type": "real_mpb_replay" if backend == "real_mpb" else "non_physical_or_proxy_replay",
        "source_run_dir": str(replay_dir),
        "experiment_id": _experiment_id(replay_dir, "inverse_replay"),
        "validation_boundary": metrics.get("validation_boundary"),
        "diagnostic_only": diagnostic_only,
        "preflight_override": preflight_override,
        "gate_pass": not failures,
        "gate_status": status,
        "failure_reasons": "; ".join(failures),
        "targets": _to_float(metrics.get("targets")),
        "target_seed_evaluations": None,
        "candidate_dim": None,
        "validity_rate": None,
        "validity_rate_min": None,
        "unique_rate": None,
        "unique_rate_min": None,
        "nearest_neighbor_hamming_p10": None,
        "nearest_neighbor_hamming_p10_min": None,
        "nearest_neighbor_hamming_mean": None,
        "duplicate_cluster_count": None,
        "largest_duplicate_cluster_fraction": None,
        "best_of_k_surrogate_mre_bands_2_10": None,
        "best_of_k_surrogate_mre_bands_2_10_max": None,
        "best_of_k_surrogate_mre_bands_2_10_pct": _to_float(
            metrics.get("best_of_k_surrogate_mre_bands_2_10_pct")
        ),
        "best_of_k_replay_mre_bands_2_10_pct": _to_float(metrics.get("best_of_k_replay_mre_bands_2_10_pct")),
        "surrogate_replay_gap_bands_2_10_pct": _to_float(metrics.get("surrogate_replay_gap_bands_2_10_pct")),
        "gap_f1": _to_float(metrics.get("gap_f1")),
        "gap_precision": _to_float(metrics.get("gap_precision")),
        "gap_recall": _to_float(metrics.get("gap_recall")),
        "mpb_replay_success_rate": success,
        "replay_backend": backend,
    }
    return row, failures


def _candidate_failures(sample_dir: Path, thresholds: Mapping[str, Any], *, limit: int) -> list[dict[str, Any]]:
    rows = _read_csv(sample_dir / "ranked_candidates.csv")
    p10_threshold = _to_float(thresholds.get("nearest_neighbor_hamming_p10_min"))
    unique_threshold = _to_float(thresholds.get("unique_rate_min"))
    best_threshold = _to_float(thresholds.get("best_of_k_surrogate_mre_bands_2_10_max"))
    out: list[dict[str, Any]] = []
    for row in rows:
        reasons: list[str] = []
        p10 = _to_float(row.get("nearest_neighbor_hamming_p10"))
        unique = _to_float(row.get("unique_rate"))
        best = _to_float(row.get("best_of_k_surrogate_mre_bands_2_10"))
        if p10_threshold is not None and (p10 is None or p10 < p10_threshold):
            reasons.append("nearest_neighbor_hamming_p10_below_threshold")
        if unique_threshold is not None and (unique is None or unique < unique_threshold):
            reasons.append("unique_rate_below_threshold")
        if best_threshold is not None and (best is None or best > best_threshold):
            reasons.append("surrogate_mre_above_threshold")
        if reasons:
            out.append(
                {
                    "source": "candidate_preflight",
                    "target_id": row.get("target_id"),
                    "target_index": row.get("target_index"),
                    "sample_id": row.get("sample_id"),
                    "failure_reason": ";".join(reasons),
                    "unique_rate": unique,
                    "nearest_neighbor_hamming_p10": p10,
                    "best_of_k_surrogate_mre_bands_2_10": best,
                    "duplicate_cluster_count": _to_float(row.get("duplicate_cluster_count")),
                    "largest_duplicate_cluster_fraction": _to_float(row.get("largest_duplicate_cluster_fraction")),
                }
            )
    out.sort(
        key=lambda item: (
            item.get("nearest_neighbor_hamming_p10") if item.get("nearest_neighbor_hamming_p10") is not None else -1.0,
            item.get("unique_rate") if item.get("unique_rate") is not None else -1.0,
            -(item.get("best_of_k_surrogate_mre_bands_2_10") or 0.0),
        )
    )
    return out[: max(int(limit), 0)]


def _replay_failures(replay_dir: Path, *, limit: int) -> list[dict[str, Any]]:
    rows = _read_csv(replay_dir / "per_target_replay_metrics.csv")
    failures: list[dict[str, Any]] = []
    for row in rows:
        replay_mre = _to_float(row.get("best_of_k_replay_mre_bands_2_10_pct"))
        gap = _to_float(row.get("surrogate_replay_gap_bands_2_10_pct"))
        failures.append(
            {
                "source": "real_mpb_replay",
                "target_id": row.get("target_id"),
                "target_index": row.get("target_index"),
                "sample_id": row.get("sample_id"),
                "failure_reason": "largest_replay_mre_or_surrogate_replay_gap",
                "best_of_k_replay_mre_bands_2_10_pct": replay_mre,
                "best_of_k_surrogate_mre_bands_2_10_pct": _to_float(
                    row.get("best_of_k_surrogate_mre_bands_2_10_pct")
                ),
                "surrogate_replay_gap_bands_2_10_pct": gap,
                "candidate_count_selected": _to_float(row.get("candidate_count_selected")),
                "selected_indices": row.get("selected_indices"),
            }
        )
    failures.sort(
        key=lambda item: (
            -(item.get("best_of_k_replay_mre_bands_2_10_pct") or 0.0),
            -(item.get("surrogate_replay_gap_bands_2_10_pct") or 0.0),
        )
    )
    return failures[: max(int(limit), 0)]


def run_inverse_diagnose(config_path: str | Path) -> Path:
    """Build a reproducible inverse-design gate ledger from existing artifacts.

    Parameters
    ----------
    config_path:
        YAML config containing sample/replay run directories and gate thresholds.
    Returns
    -------
    pathlib.Path
        The newly created diagnostic run directory.
    """

    wall_start = time.perf_counter()
    source_path = Path(config_path)
    raw = _read_yaml(source_path)
    experiment_cfg = _as_mapping(raw.get("experiment"), name="experiment")
    sample_cfg = _as_mapping(raw.get("sample"), name="sample")
    replay_cfg = _as_mapping(raw.get("replay"), name="replay")
    gates_cfg = _as_mapping(raw.get("gates"), name="gates")
    failure_cfg = _as_mapping(raw.get("failure_cases"), name="failure_cases")
    output_cfg = _as_mapping(raw.get("output"), name="output")

    experiment_id = str(experiment_cfg.get("experiment_id", "inverse_diagnostic_ledger"))
    run_dir = make_run_dir(
        experiment_id,
        runs_dir=output_cfg.get("runs_dir", "runs"),
        run_dir=output_cfg.get("run_dir"),
    )
    logger = setup_logging(
        log_file=run_dir / "run.log",
        run_meta={
            "script": "phc2d inverse diagnose",
            "config_path": str(source_path),
            "validation_boundary": "artifact_diagnostic_no_training_no_solver",
        },
    )
    logger.info("Building inverse diagnostic ledger from existing artifacts.")
    write_resolved_config(run_dir, yaml.safe_dump(raw, sort_keys=False, allow_unicode=True))
    ensure_figures_dir(run_dir)

    sample_dir = Path(str(sample_cfg.get("run_dir", "")))
    replay_dir = Path(str(replay_cfg.get("run_dir", ""))) if replay_cfg.get("run_dir") else None
    if not sample_dir.is_dir():
        raise FileNotFoundError(f"sample.run_dir does not exist: {sample_dir}")

    candidate_thresholds = _as_mapping(gates_cfg.get("candidate"), name="gates.candidate")
    replay_thresholds = _as_mapping(gates_cfg.get("replay"), name="gates.replay")

    ledger: list[dict[str, Any]] = []
    sample_row, sample_failures = _candidate_gate(sample_dir, candidate_thresholds)
    ledger.append(sample_row)

    replay_failures: list[str] = []
    replay_row: dict[str, Any] | None = None
    if replay_dir is not None:
        if not replay_dir.is_dir():
            raise FileNotFoundError(f"replay.run_dir does not exist: {replay_dir}")
        replay_row, replay_failures = _replay_gate(replay_dir, replay_thresholds)
        ledger.append(replay_row)

    overall_failures = list(sample_failures) + list(replay_failures)
    if replay_row is None:
        overall_failures.append("missing replay run")
    overall_pass = not overall_failures
    ledger.append(
        {
            "row_id": "overall_stage_gate",
            "gate": "stage_a_promotion",
            "evidence_type": "combined_artifact_diagnostic",
            "source_run_dir": f"{sample_dir}; {replay_dir}" if replay_dir else str(sample_dir),
            "experiment_id": experiment_id,
            "validation_boundary": "artifact_diagnostic_no_training_no_solver",
            "diagnostic_only": bool(replay_row.get("diagnostic_only")) if replay_row else False,
            "preflight_override": bool(replay_row.get("preflight_override")) if replay_row else False,
            "gate_pass": overall_pass,
            "gate_status": "pass" if overall_pass else "fail",
            "failure_reasons": "; ".join(overall_failures),
            "targets": sample_row.get("targets"),
            "candidate_dim": sample_row.get("candidate_dim"),
            "validity_rate": sample_row.get("validity_rate"),
            "unique_rate": sample_row.get("unique_rate"),
            "nearest_neighbor_hamming_p10": sample_row.get("nearest_neighbor_hamming_p10"),
            "best_of_k_surrogate_mre_bands_2_10": sample_row.get("best_of_k_surrogate_mre_bands_2_10"),
            "best_of_k_replay_mre_bands_2_10_pct": replay_row.get("best_of_k_replay_mre_bands_2_10_pct")
            if replay_row
            else None,
            "surrogate_replay_gap_bands_2_10_pct": replay_row.get("surrogate_replay_gap_bands_2_10_pct")
            if replay_row
            else None,
            "gap_f1": replay_row.get("gap_f1") if replay_row else None,
            "mpb_replay_success_rate": replay_row.get("mpb_replay_success_rate") if replay_row else None,
            "replay_backend": replay_row.get("replay_backend") if replay_row else None,
        }
    )

    candidate_limit = int(failure_cfg.get("candidate_max_rows", failure_cfg.get("max_rows", 25)))
    replay_limit = int(failure_cfg.get("replay_max_rows", failure_cfg.get("max_rows", 25)))
    failure_cases = _candidate_failures(sample_dir, candidate_thresholds, limit=candidate_limit)
    if replay_dir is not None:
        failure_cases.extend(_replay_failures(replay_dir, limit=replay_limit))

    _write_csv(run_dir / "inverse_gate_ledger.csv", ledger)
    _write_csv(run_dir / "failure_cases.csv", failure_cases)
    _write_csv(run_dir / "history.csv", ledger)
    (run_dir / "inverse_gate_ledger.json").write_text(
        json.dumps(ledger, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    elapsed = float(time.perf_counter() - wall_start)
    metrics = {
        "overall_gate_pass": float(1.0 if overall_pass else 0.0),
        "candidate_gate_pass": float(1.0 if sample_row["gate_pass"] else 0.0),
        "replay_gate_pass": float(1.0 if replay_row and replay_row["gate_pass"] else 0.0),
        "diagnostic_only": float(1.0 if replay_row and replay_row.get("diagnostic_only") else 0.0),
        "preflight_override": float(1.0 if replay_row and replay_row.get("preflight_override") else 0.0),
        "validity_rate": sample_row.get("validity_rate"),
        "unique_rate": sample_row.get("unique_rate"),
        "nearest_neighbor_hamming_p10": sample_row.get("nearest_neighbor_hamming_p10"),
        "best_of_k_surrogate_mre_bands_2_10": sample_row.get("best_of_k_surrogate_mre_bands_2_10"),
        "best_of_k_replay_mre_bands_2_10_pct": replay_row.get("best_of_k_replay_mre_bands_2_10_pct")
        if replay_row
        else None,
        "surrogate_replay_gap_bands_2_10_pct": replay_row.get("surrogate_replay_gap_bands_2_10_pct")
        if replay_row
        else None,
        "gap_f1": replay_row.get("gap_f1") if replay_row else None,
        "failure_case_count": len(failure_cases),
        "wall_time_total_s": elapsed,
    }
    results = {
        "action": "inverse diagnose",
        "stage": "artifact_diagnostic_no_training_no_solver",
        "run_dir": str(run_dir),
        "experiment_id": experiment_id,
        "sample_run_dir": str(sample_dir),
        "replay_run_dir": str(replay_dir) if replay_dir else None,
        "ledger_path": "inverse_gate_ledger.csv",
        "ledger_json_path": "inverse_gate_ledger.json",
        "failure_cases_path": "failure_cases.csv",
        "overall_gate_pass": overall_pass,
        "decision": "stage_gate_pass" if overall_pass else "stage_gate_fail",
        "failure_reasons": overall_failures,
        "note": "Diagnostic-only replays and preflight overrides never promote the stage gate.",
    }
    write_metrics(run_dir, metrics)
    write_results(run_dir, results)
    logger.info("Inverse diagnostic ledger written to %s", run_dir)
    return run_dir

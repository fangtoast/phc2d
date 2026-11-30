"""Reconcile candidate provenance, objective histories, and comparison tables."""

from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np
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
    _read_csv,
    _read_json,
    _read_yaml,
    _source_config_from_run_meta,
    _to_bool,
    _to_float,
    _to_jsonable,
    _write_csv,
)


def _optional_existing_dir(value: Any, *, name: str) -> Path | None:
    if value is None or value == "":
        return None
    path = Path(str(value))
    if not path.is_dir():
        raise FileNotFoundError(f"{name} does not exist: {path}")
    return path


def _extract_seed(target: Mapping[str, Any]) -> int | None:
    target_id = str(target.get("target_id", ""))
    marker = "_seed"
    if marker in target_id:
        tail = target_id.split(marker, 1)[1]
        digits = ""
        for char in tail:
            if char.isdigit() or (char == "-" and not digits):
                digits += char
            else:
                break
        if digits:
            try:
                return int(digits)
            except ValueError:
                return None
    for key in ("candidate_seed", "seed", "generator_seed"):
        value = target.get(key)
        if value is not None:
            try:
                return int(value)
            except (TypeError, ValueError):
                pass
    metrics = _as_mapping(target.get("surrogate_metrics"), name="surrogate_metrics")
    value = metrics.get("candidate_seed")
    if value is not None:
        try:
            return int(value)
        except (TypeError, ValueError):
            pass
    return None


def _json_compact(value: Any) -> str:
    return json.dumps(_to_jsonable(value), ensure_ascii=False, separators=(",", ":"))


def _load_dataset_distribution(dataset_path: Path | None, *, threshold: float) -> dict[str, Any]:
    if dataset_path is None or not dataset_path.is_file():
        return {"available": False, "reason": "dataset path missing"}
    try:
        from phc2d.data import load_forward_dataset

        bundle = load_forward_dataset(dataset_path)
    except Exception as exc:  # pragma: no cover - defensive diagnostic downgrade.
        return {"available": False, "reason": f"failed to load dataset: {exc}"}

    train_idx = np.asarray(bundle.idx_train, dtype=np.int64)
    rho = np.asarray(bundle.rho, dtype=np.float32).reshape(int(bundle.rho.shape[0]), -1)
    if train_idx.size == 0:
        return {"available": False, "reason": "empty train split"}
    train = rho[train_idx]
    fill = np.mean(train >= float(threshold), axis=1)
    return {
        "available": True,
        "dataset_path": str(dataset_path),
        "train_count": int(train.shape[0]),
        "candidate_dim": int(train.shape[1]),
        "feature_min": np.min(train, axis=0).astype(float),
        "feature_max": np.max(train, axis=0).astype(float),
        "fill_min": float(np.min(fill)),
        "fill_p01": float(np.percentile(fill, 1.0)),
        "fill_p99": float(np.percentile(fill, 99.0)),
        "fill_max": float(np.max(fill)),
    }


def _distribution_flags(candidate: np.ndarray, distribution: Mapping[str, Any], *, threshold: float) -> dict[str, Any]:
    if not distribution.get("available"):
        return {
            "training_distribution_available": False,
            "feature_ood_count": None,
            "feature_ood_fraction": None,
            "fill_fraction": float(np.mean(candidate.reshape(-1) >= float(threshold))),
            "fill_ood": None,
        }
    feature_min = np.asarray(distribution["feature_min"], dtype=np.float32)
    feature_max = np.asarray(distribution["feature_max"], dtype=np.float32)
    flat = np.asarray(candidate, dtype=np.float32).reshape(-1)
    dim = min(int(flat.shape[0]), int(feature_min.shape[0]), int(feature_max.shape[0]))
    if dim == 0:
        feature_ood = np.asarray([], dtype=bool)
    else:
        feature_ood = (flat[:dim] < feature_min[:dim]) | (flat[:dim] > feature_max[:dim])
    fill_fraction_value = float(np.mean(flat >= float(threshold))) if flat.size else 0.0
    fill_ood = fill_fraction_value < float(distribution["fill_p01"]) or fill_fraction_value > float(
        distribution["fill_p99"]
    )
    return {
        "training_distribution_available": True,
        "feature_ood_count": int(np.sum(feature_ood)),
        "feature_ood_fraction": float(np.mean(feature_ood)) if feature_ood.size else 0.0,
        "fill_fraction": fill_fraction_value,
        "fill_ood": bool(fill_ood),
    }


def _selected_errors(target: Mapping[str, Any]) -> list[float | None]:
    metrics = _as_mapping(target.get("surrogate_metrics"), name="surrogate_metrics")
    raw = metrics.get("selected_reconstruction_errors", target.get("selected_reconstruction_errors", []))
    if not isinstance(raw, list):
        return []
    out: list[float | None] = []
    for item in raw:
        out.append(_to_float(item))
    return out


def _selected_predictions(target: Mapping[str, Any]) -> list[Any]:
    raw = target.get("selected_surrogate_predictions")
    if raw is None:
        raw = _as_mapping(target.get("surrogate_metrics"), name="surrogate_metrics").get("selected_surrogate_predictions")
    return raw if isinstance(raw, list) else []


def _target_condition(target: Mapping[str, Any], condition_target: str) -> Any:
    condition = _as_mapping(target.get("condition"), name="condition")
    return condition.get(condition_target, condition.get("Wh"))


def _build_design_diagnostic_tables(
    *,
    targets: list[Mapping[str, Any]],
    condition_target: str,
    design_bounds: tuple[float, float],
    threshold: float,
    distribution: Mapping[str, Any],
    include_design_variables: bool,
    include_target_output: bool,
    include_prediction_output: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    selected_rows: list[dict[str, Any]] = []
    target_rows: list[dict[str, Any]] = []
    lo, hi = design_bounds
    for target in targets:
        target_id = str(target.get("target_id", "unknown"))
        target_index = int(_to_float(target.get("target_index"), 0.0) or 0)
        seed = _extract_seed(target)
        candidates = np.asarray(target.get("candidates", []), dtype=np.float32)
        if candidates.ndim < 2 or int(candidates.shape[0]) == 0:
            continue
        selected_indices = target.get("selected_indices", [])
        if not isinstance(selected_indices, list):
            selected_indices = []
        errors = _selected_errors(target)
        predictions = _selected_predictions(target)
        target_output = _target_condition(target, condition_target)
        metrics = _as_mapping(target.get("surrogate_metrics"), name="surrogate_metrics")
        filtered = _as_mapping(target.get("filtered_metrics"), name="filtered_metrics")
        best_error = None

        for selected_rank, raw_index in enumerate(selected_indices):
            try:
                candidate_index = int(raw_index)
            except (TypeError, ValueError):
                continue
            if candidate_index < 0 or candidate_index >= int(candidates.shape[0]):
                continue
            candidate = np.asarray(candidates[candidate_index], dtype=np.float32)
            flat = candidate.reshape(-1)
            below = flat < float(lo)
            above = flat > float(hi)
            bound_violations = int(np.sum(below | above))
            dist = _distribution_flags(candidate, distribution, threshold=threshold)
            error = errors[selected_rank] if selected_rank < len(errors) else None
            if error is not None:
                best_error = error if best_error is None else min(float(best_error), float(error))
            predicted_output = predictions[selected_rank] if selected_rank < len(predictions) else None
            row: dict[str, Any] = {
                "target_id": target_id,
                "target_index": target_index,
                "seed": seed,
                "selected_rank": int(selected_rank),
                "candidate_index": candidate_index,
                "selected_surrogate_mre": error,
                "prediction_available": predicted_output is not None,
                "design_dim": int(flat.shape[0]),
                "design_min": float(np.min(flat)) if flat.size else None,
                "design_max": float(np.max(flat)) if flat.size else None,
                "design_mean": float(np.mean(flat)) if flat.size else None,
                "design_std": float(np.std(flat)) if flat.size else None,
                "lower_bound": float(lo),
                "upper_bound": float(hi),
                "bound_violation_count": bound_violations,
                "bound_violation_fraction": float(bound_violations / max(int(flat.shape[0]), 1)),
                **dist,
            }
            if include_design_variables:
                row["design_variables_json"] = _json_compact(flat.tolist())
            if include_target_output:
                row["target_output_json"] = _json_compact(target_output)
            if include_prediction_output:
                row["predicted_output_json"] = _json_compact(predicted_output) if predicted_output is not None else ""
            selected_rows.append(row)

        target_rows.append(
            {
                "target_id": target_id,
                "target_index": target_index,
                "seed": seed,
                "candidate_count": int(candidates.shape[0]),
                "selected_count": int(len(selected_indices)),
                "best_selected_surrogate_mre": best_error,
                "unique_rate": _to_float(filtered.get("unique_rate")),
                "nearest_neighbor_hamming_p10": _to_float(filtered.get("nearest_neighbor_hamming_p10")),
                "nearest_neighbor_hamming_mean": _to_float(filtered.get("nearest_neighbor_hamming_mean")),
                "duplicate_cluster_count": _to_float(filtered.get("duplicate_cluster_count")),
                "largest_duplicate_cluster_fraction": _to_float(filtered.get("largest_duplicate_cluster_fraction")),
                "best_of_k_surrogate_mre": _to_float(metrics.get("best_of_k_surrogate_mre")),
                "best_of_k_surrogate_mre_bands_2_10": _to_float(metrics.get("best_of_k_surrogate_mre_bands_2_10")),
                "cross_surrogate_disagreement_bands_2_10": _to_float(
                    metrics.get("cross_surrogate_disagreement_bands_2_10")
                ),
                "gap_descriptor_error": _to_float(metrics.get("gap_descriptor_error")),
            }
        )
    multi_rows = _multi_start_rows(selected_rows)
    return selected_rows, target_rows, multi_rows


def _multi_start_rows(selected_rows: list[Mapping[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[int, list[Mapping[str, Any]]] = {}
    for row in selected_rows:
        grouped.setdefault(int(row["target_index"]), []).append(row)
    out: list[dict[str, Any]] = []
    for target_index, rows in sorted(grouped.items()):
        seeds = sorted({int(row["seed"]) for row in rows if row.get("seed") is not None})
        scored = [row for row in rows if row.get("selected_surrogate_mre") is not None]
        best = min(scored, key=lambda row: float(row["selected_surrogate_mre"])) if scored else None
        out.append(
            {
                "target_index": int(target_index),
                "seed_count": int(len(seeds)),
                "seeds": _json_compact(seeds),
                "selected_candidate_count": int(len(rows)),
                "best_seed": int(best["seed"]) if best is not None and best.get("seed") is not None else None,
                "best_candidate_index": int(best["candidate_index"]) if best is not None else None,
                "best_selected_surrogate_mre": float(best["selected_surrogate_mre"]) if best is not None else None,
                "all_selected_bound_clean": bool(
                    all(int(row.get("bound_violation_count") or 0) == 0 for row in rows)
                ),
                "any_fill_ood": bool(any(bool(row.get("fill_ood")) for row in rows if row.get("fill_ood") is not None)),
            }
        )
    return out


def _copy_objective_history(objective_dir: Path | None, run_dir: Path) -> tuple[list[dict[str, str]], str | None]:
    if objective_dir is None:
        return [], None
    source = objective_dir / "history.csv"
    if not source.is_file():
        return [], None
    rows = _read_csv(source)
    shutil.copyfile(source, run_dir / "optimization_history.csv")
    return rows, "optimization_history.csv"


def _write_design_report(
    path: Path,
    *,
    sample_dir: Path,
    objective_dir: Path | None,
    replay_dir: Path | None,
    metrics: Mapping[str, Any],
    results: Mapping[str, Any],
) -> None:
    lines = [
        "<!--",
        "  Inverse design diagnostic report.",
        "  Author: fangtoast",
        "  Email: fangtoast@foxmail.com",
        "  Copyright (c) 2026 fangtoast. All rights reserved.",
        "-->",
        "",
        "# Inverse Design Diagnostic Report",
        "",
        "## Evidence Boundary",
        "",
        "- This report audits existing inverse artifacts; it does not train a model or run MPB/Meep.",
        f"- Sample run: `{sample_dir}`",
        f"- Objective-train run: `{objective_dir}`" if objective_dir else "- Objective-train run: `not provided`",
        f"- Replay run: `{replay_dir}`" if replay_dir else "- Replay run: `not provided`",
        "",
        "## Key Metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
    ]
    for key in (
        "targets",
        "selected_candidate_count",
        "n_seeds_detected",
        "multi_start_target_count",
        "design_bound_violation_rate",
        "selected_design_feature_ood_rate",
        "selected_design_fill_ood_rate",
        "prediction_available_rate",
        "objective_history_rows",
        "real_replay_available",
        "diagnostic_only",
        "preflight_override",
        "best_selected_surrogate_mre_mean",
        "best_selected_surrogate_mre_min",
    ):
        lines.append(f"| `{key}` | `{metrics.get(key)}` |")
    lines.extend(
        [
            "",
            "## Generated Artifacts",
            "",
            f"- `selected_candidate_trace.csv`: {results.get('selected_candidate_trace_path')}",
            f"- `target_summary.csv`: {results.get('target_summary_path')}",
            f"- `multi_start_summary.csv`: {results.get('multi_start_summary_path')}",
            f"- `optimization_history.csv`: {results.get('optimization_history_path')}",
            "",
            "## Trust Notes",
            "",
            "- `prediction_available_rate=0` means the source sample artifact did not store selected surrogate predictions.",
            "- Surrogate-side target errors are not physical validation.",
            "- A diagnostic or preflight-override replay cannot promote the stage gate.",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_inverse_design_diagnostic(config_path: str | Path) -> Path:
    """Generate an inverse-design trace report from existing train/sample/replay artifacts."""

    wall_start = time.perf_counter()
    source_path = Path(config_path)
    raw = _read_yaml(source_path)
    experiment_cfg = _as_mapping(raw.get("experiment"), name="experiment")
    sample_cfg = _as_mapping(raw.get("sample"), name="sample")
    objective_cfg = _as_mapping(raw.get("objective_train"), name="objective_train")
    replay_cfg = _as_mapping(raw.get("replay"), name="replay")
    dataset_cfg = _as_mapping(raw.get("dataset"), name="dataset")
    diagnostic_cfg = _as_mapping(raw.get("diagnostics"), name="diagnostics")
    output_cfg = _as_mapping(raw.get("output"), name="output")

    experiment_id = str(experiment_cfg.get("experiment_id", "inverse_design_diagnostic"))
    sample_dir = _optional_existing_dir(sample_cfg.get("run_dir"), name="sample.run_dir")
    if sample_dir is None:
        raise ValueError("sample.run_dir is required")
    objective_dir = _optional_existing_dir(objective_cfg.get("run_dir"), name="objective_train.run_dir")
    replay_dir = _optional_existing_dir(replay_cfg.get("run_dir"), name="replay.run_dir")

    run_dir = make_run_dir(
        experiment_id,
        runs_dir=output_cfg.get("runs_dir", "runs"),
        run_dir=output_cfg.get("run_dir"),
    )
    logger = setup_logging(
        log_file=run_dir / "run.log",
        run_meta={
            "script": "phc2d inverse design-diagnose",
            "config_path": str(source_path),
            "validation_boundary": "inverse_design_artifact_diagnostic_no_training_no_solver",
        },
    )
    logger.info("Building inverse-design trace diagnostic from existing artifacts.")
    write_resolved_config(run_dir, yaml.safe_dump(raw, sort_keys=False, allow_unicode=True))
    ensure_figures_dir(run_dir)

    sample_resolved = _read_yaml(sample_dir / "config.resolved.yaml")
    sample_inverse = _as_mapping(sample_resolved.get("inverse"), name="sample inverse")
    sample_dataset = _as_mapping(sample_resolved.get("dataset"), name="sample dataset")
    condition_target = str(dataset_cfg.get("condition_target", sample_dataset.get("condition_target", "Wh")))
    threshold = float(diagnostic_cfg.get("threshold", sample_inverse.get("threshold", 0.5)))
    raw_bounds = diagnostic_cfg.get("design_bounds", sample_inverse.get("candidate_value_range", [0.0, 1.0]))
    if not isinstance(raw_bounds, list | tuple) or len(raw_bounds) != 2:
        raise ValueError("diagnostics.design_bounds must contain exactly two values")
    design_bounds = (float(raw_bounds[0]), float(raw_bounds[1]))
    dataset_path = Path(str(dataset_cfg.get("path", sample_dataset.get("path", "")))) if dataset_cfg or sample_dataset else None
    distribution = (
        _load_dataset_distribution(dataset_path, threshold=threshold)
        if _to_bool(diagnostic_cfg.get("check_training_distribution"), default=True)
        else {"available": False, "reason": "disabled"}
    )

    payload = _read_json(sample_dir / "candidates.json")
    targets = [dict(item) for item in payload.get("targets", [])]
    max_targets = diagnostic_cfg.get("max_targets")
    if max_targets is not None:
        targets = targets[: max(int(max_targets), 0)]

    selected_rows, target_rows, multi_rows = _build_design_diagnostic_tables(
        targets=targets,
        condition_target=condition_target,
        design_bounds=design_bounds,
        threshold=threshold,
        distribution=distribution,
        include_design_variables=_to_bool(diagnostic_cfg.get("include_design_variables"), default=True),
        include_target_output=_to_bool(diagnostic_cfg.get("include_target_output"), default=True),
        include_prediction_output=_to_bool(diagnostic_cfg.get("include_prediction_output"), default=True),
    )
    objective_rows, objective_history_path = _copy_objective_history(objective_dir, run_dir)
    replay_metrics = _read_json(replay_dir / "metrics.json") if replay_dir else {}
    replay_source_cfg = _source_config_from_run_meta(replay_dir) if replay_dir else {}
    replay_source = _as_mapping(replay_source_cfg.get("replay"), name="replay source") if replay_source_cfg else {}

    _write_csv(run_dir / "selected_candidate_trace.csv", selected_rows)
    _write_csv(run_dir / "target_summary.csv", target_rows)
    _write_csv(run_dir / "multi_start_summary.csv", multi_rows)
    _write_csv(
        run_dir / "history.csv",
        [
            {
                "stage": "inverse_design_diagnostic",
                "targets": int(len(target_rows)),
                "selected_candidate_count": int(len(selected_rows)),
                "objective_history_rows": int(len(objective_rows)),
            }
        ],
    )

    selected_errors = [
        float(row["selected_surrogate_mre"])
        for row in selected_rows
        if row.get("selected_surrogate_mre") is not None
    ]
    feature_ood_values = [
        float(row["feature_ood_fraction"])
        for row in selected_rows
        if row.get("feature_ood_fraction") is not None
    ]
    fill_ood_values = [1.0 if row.get("fill_ood") else 0.0 for row in selected_rows if row.get("fill_ood") is not None]
    prediction_flags = [1.0 if row.get("prediction_available") else 0.0 for row in selected_rows]
    bound_flags = [1.0 if int(row.get("bound_violation_count") or 0) > 0 else 0.0 for row in selected_rows]
    seeds = sorted({int(row["seed"]) for row in selected_rows if row.get("seed") is not None})
    elapsed = float(time.perf_counter() - wall_start)
    metrics = {
        "targets": int(len(target_rows)),
        "selected_candidate_count": int(len(selected_rows)),
        "n_seeds_detected": int(len(seeds)),
        "multi_start_target_count": int(sum(1 for row in multi_rows if int(row.get("seed_count") or 0) > 1)),
        "design_bound_violation_rate": float(np.mean(bound_flags)) if bound_flags else 0.0,
        "selected_design_feature_ood_rate": float(np.mean([value > 0.0 for value in feature_ood_values]))
        if feature_ood_values
        else 0.0,
        "selected_design_fill_ood_rate": float(np.mean(fill_ood_values)) if fill_ood_values else 0.0,
        "prediction_available_rate": float(np.mean(prediction_flags)) if prediction_flags else 0.0,
        "objective_history_rows": int(len(objective_rows)),
        "real_replay_available": float(1.0 if replay_dir and replay_metrics.get("replay_backend") == "real_mpb" else 0.0),
        "diagnostic_only": float(1.0 if _to_bool(replay_source.get("diagnostic_only"), default=False) else 0.0),
        "preflight_override": float(1.0 if _to_bool(replay_source.get("preflight_override"), default=False) else 0.0),
        "best_selected_surrogate_mre_mean": float(np.mean(selected_errors)) if selected_errors else None,
        "best_selected_surrogate_mre_min": float(np.min(selected_errors)) if selected_errors else None,
        "best_of_k_replay_mre_bands_2_10_pct": _to_float(replay_metrics.get("best_of_k_replay_mre_bands_2_10_pct")),
        "surrogate_replay_gap_bands_2_10_pct": _to_float(replay_metrics.get("surrogate_replay_gap_bands_2_10_pct")),
        "gap_f1": _to_float(replay_metrics.get("gap_f1")),
        "wall_time_total_s": elapsed,
    }
    results = {
        "action": "inverse design-diagnose",
        "stage": "inverse_design_artifact_diagnostic_no_training_no_solver",
        "run_dir": str(run_dir),
        "experiment_id": experiment_id,
        "sample_run_dir": str(sample_dir),
        "objective_train_run_dir": str(objective_dir) if objective_dir else None,
        "replay_run_dir": str(replay_dir) if replay_dir else None,
        "selected_candidate_trace_path": "selected_candidate_trace.csv",
        "target_summary_path": "target_summary.csv",
        "multi_start_summary_path": "multi_start_summary.csv",
        "optimization_history_path": objective_history_path,
        "report_path": "inverse_design_report.md",
        "prediction_output_note": (
            "selected surrogate predictions were present"
            if metrics["prediction_available_rate"]
            else "source sample artifact did not store selected surrogate predictions"
        ),
        "trust_boundary": "surrogate trace unless replay metrics are explicitly present",
    }
    _write_design_report(
        run_dir / "inverse_design_report.md",
        sample_dir=sample_dir,
        objective_dir=objective_dir,
        replay_dir=replay_dir,
        metrics=metrics,
        results=results,
    )
    write_metrics(run_dir, metrics)
    write_results(run_dir, results)
    logger.info("Inverse-design trace diagnostic written to %s", run_dir)
    return run_dir

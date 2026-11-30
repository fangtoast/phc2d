"""Validation-only target-frequency residual diagnostic for frozen B4 PINO models.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
import math
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import yaml

from phc2d.forward.field_prediction.dense_k import (
    ROOT,
    _atomic_write_json,
    _hash,
    _json_fingerprint,
    _load_b3_structures,
    _load_checkpoint_case,
    _load_resumable_partial,
    _read_sidecar,
    _root_path,
    _source_index,
    _validate_dataset_lineage,
    _verify_v2_source_lineage,
    _write_csv,
)
from phc2d.forward.field_prediction.field_losses import (
    torch_active_complex as _torch_active_complex,
)
from phc2d.forward.field_prediction.field_samples import periodic_grid as _periodic_grid
from phc2d.forward.field_prediction.residual_calibration import (
    bootstrap_structure_ci as _bootstrap_structure_ci,
)
from phc2d.forward.field_prediction.residual_calibration import (
    calibration_rows as _calibration_rows,
)
from phc2d.forward.field_prediction.residual_calibration import (
    rank as _rank,
)
from phc2d.forward.field_prediction.residual_calibration import (
    spearman as _spearman,
)
from phc2d.forward.field_prediction.residual_calibration import (
    structure_scores as _structure_scores,
)
from phc2d.forward.field_prediction.residual_selection import (
    candidate_decision as _candidate_decision,
)
from phc2d.forward.field_prediction.residual_selection import (
    pilot_candidate_decision as _pilot_candidate_decision,
)
from phc2d.forward.field_prediction.validation_selection import _candidate_cases
from phc2d.physics import evaluate_te_bloch_eigen_residual_torch
from phc2d.runs import (
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_json,
    write_metrics,
    write_resolved_config,
    write_results,
    write_run_meta,
)
from phc2d.training import (
    DeviceConfig,
    collect_device_metadata,
    peak_gpu_memory_mb,
    resolve_device,
    synchronize_device,
)


def is_field_eigen_b4_target_residual_config(path: str | Path) -> bool:
    """Return whether a config selects the target-residual diagnostic."""

    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    execution = str(dict(raw.get("experiment") or {}).get("execution", "")).lower()
    return execution in {
        "field_eigen_te_b4_target_residual_64",
        "field_eigen_te_p6_seed0_target_residual_pilot",
    }


def _diagnostic_scope(raw: Mapping[str, Any]) -> str:
    """Return the explicitly isolated formal or seed-0 pilot scope."""

    execution = str(dict(raw.get("experiment") or {}).get("execution", "")).lower()
    return "seed0_pilot" if execution == "field_eigen_te_p6_seed0_target_residual_pilot" else "formal"


def _unique_k_indices(sidecar: Mapping[str, Any]) -> list[int]:
    points = np.asarray(sidecar["k_points"], dtype=np.float64)
    duplicate_indices = {
        int(index)
        for group in sidecar.get("duplicate_coordinate_groups", [])
        for index in list(group)[1:]
    }
    unique = [index for index in range(len(points)) if index not in duplicate_indices]
    if len(unique) != len(np.unique(points, axis=0)):
        raise ValueError("Frozen k-path duplicate groups do not define one row per physical coordinate.")
    return unique


def _validate_contract(raw: Mapping[str, Any]) -> tuple[str, set[int], int]:
    contract = dict(raw["validation_contract"])
    split = str(contract["evaluation_split"])
    required_seeds = {int(seed) for seed in contract["required_seeds"]}
    if split != "val" or bool(contract.get("allow_test", False)):
        raise ValueError("Target-residual diagnostic must be validation-only and reject test access.")
    scope = _diagnostic_scope(raw)
    expected_seeds = {0} if scope == "seed0_pilot" else {0, 1, 2}
    if required_seeds != expected_seeds:
        raise ValueError(
            f"Target-residual {scope} diagnostic requires frozen seeds {sorted(expected_seeds)}."
        )
    if scope == "seed0_pilot":
        if not bool(contract.get("pilot_only", False)):
            raise ValueError("Seed-0 target-residual diagnostic must declare pilot_only=true.")
        if not bool(contract.get("single_seed_inverse_admission_allowed", False)):
            raise ValueError(
                "Seed-0 target-residual diagnostic must explicitly allow conditional admission."
            )
        if bool(contract.get("formal_three_seed_claim_allowed", True)):
            raise ValueError(
                "Seed-0 target-residual diagnostic must forbid a formal three-seed claim."
            )
    resolution = int(dict(raw["evaluation"])["resolution"])
    if resolution <= 1:
        raise ValueError("Target-residual evaluation resolution must be greater than one.")
    return split, required_seeds, resolution


def _validate_p6_pilot_source(
    raw: Mapping[str, Any],
    *,
    candidates: Mapping[str, list[dict[str, Any]]],
) -> tuple[dict[str, Any], dict[str, str]]:
    """Validate the frozen P6 config/run lineage without claiming a formal B4 pass."""

    source = dict(raw["source_p6_training"])
    config_path = _root_path(str(source["config_path"]))
    config_hash = _hash(config_path)
    if config_hash != str(source["config_sha256"]).lower():
        raise ValueError("Frozen P6 source config SHA256 mismatch.")
    source_raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    training = dict(source_raw.get("training") or {})
    if str(training.get("physics_frequency_source", "")).lower() != "target":
        raise ValueError("P6 pilot source config must use target-frequency physics.")
    run_dir = _root_path(str(source["run_dir"])).resolve()
    if not run_dir.is_dir():
        raise FileNotFoundError(f"Frozen P6 source run does not exist: {run_dir}")
    for cases in candidates.values():
        for case in cases:
            checkpoint = _root_path(str(case["checkpoint_path"])).resolve()
            try:
                checkpoint.relative_to(run_dir / "cases")
            except ValueError as exc:
                raise ValueError("P6 pilot checkpoint is outside the frozen source run.") from exc
    return {
        "scope": "seed0_pilot",
        "run_dir": str(run_dir),
        "config_path": str(config_path),
        "candidate_names": sorted(candidates),
    }, {
        "source_p6_config": config_hash,
        "source_p6_run": str(run_dir),
    }


def _validate_source_decision(
    raw: Mapping[str, Any],
    *,
    candidates: Mapping[str, list[dict[str, Any]]],
) -> tuple[dict[str, Any], dict[str, str]]:
    source = dict(raw["source_b4_decision"])
    path = _root_path(str(source["path"]))
    expected_hash = str(source["sha256"]).lower()
    actual_hash = _hash(path)
    if actual_hash != expected_hash:
        raise ValueError("Frozen B4 source decision SHA256 mismatch.")
    decision = json.loads(path.read_text(encoding="utf-8"))
    source_candidates = dict(decision.get("candidate_decisions") or {})
    if set(source_candidates) != set(candidates):
        raise ValueError("Target-residual candidates do not match the frozen B4 decision.")
    for candidate in candidates:
        frequency = dict(source_candidates[candidate].get("physics_frequency_crosscheck_ready") or {})
        if str(frequency.get("status")) != "pass":
            raise ValueError(f"Candidate {candidate!r} lacks the required frozen frequency cross-check pass.")
    if str(decision.get("selection_split")) != "val":
        raise ValueError("Frozen B4 source decision is not validation-only.")
    return decision, {"source_b4_decision": actual_hash}


def _case_rows(
    *,
    case: Mapping[str, Any],
    model: Any,
    identity: Mapping[str, Any],
    structures: Mapping[str, Mapping[str, Any]],
    split: str,
    k_points: np.ndarray,
    unique_k_indices: list[int],
    bands: np.ndarray,
    truth: np.ndarray,
    resolution: int,
    residual_solver_floor_scale: float,
    normalization: Mapping[str, Any],
    batch_size: int,
    device: Any,
    torch: Any,
) -> tuple[list[dict[str, Any]], float]:
    epsilon_range = tuple(float(value) for value in normalization["epsilon_range"])
    k_scale = float(normalization["k_scale"])
    band_min, band_max = (float(value) for value in normalization["band_range_one_based"])
    condition_k_indices = np.repeat(np.asarray(unique_k_indices, dtype=np.int64), len(bands))
    condition_bands = np.tile(bands, len(unique_k_indices))
    condition_k_points = k_points[condition_k_indices]
    contexts = np.stack(
        (
            condition_k_points[:, 0] / k_scale,
            condition_k_points[:, 1] / k_scale,
            (condition_bands.astype(np.float32) - band_min) / max(band_max - band_min, 1.0),
        ),
        axis=1,
    ).astype(np.float32)
    rows: list[dict[str, Any]] = []
    synchronize_device(device, torch_module=torch)
    started = time.perf_counter()
    for source_id, payload in structures.items():
        grid = _periodic_grid(
            payload["epsilon"][None],
            resolution,
            resolution,
            include_coordinates=True,
            epsilon_range=epsilon_range,
        )
        grid_tensor = torch.as_tensor(grid, device=device)
        source_index = _source_index(source_id)
        target_values = truth[
            source_index,
            condition_k_indices,
            condition_bands - 1,
        ].astype(np.float32)
        for start in range(0, len(contexts), batch_size):
            stop = min(start + batch_size, len(contexts))
            count = stop - start
            context = torch.as_tensor(contexts[start:stop], device=device)
            target_frequency = torch.as_tensor(target_values[start:stop], device=device)
            batch_k = torch.as_tensor(condition_k_points[start:stop], device=device)
            batch_epsilon = torch.as_tensor(payload["epsilon"], device=device).expand(count, -1, -1)
            spacing = torch.full((count,), 1.0 / float(resolution), device=device)
            with torch.no_grad():
                predicted, frequency_z = model(grid_tensor.expand(count, -1, -1, -1), context)
                predicted_frequency = torch.exp(
                    frequency_z.reshape(count) * float(identity["frequency_std"])
                    + float(identity["frequency_mean"])
                )
                active = _torch_active_complex(torch, predicted)
                self_residual = evaluate_te_bloch_eigen_residual_torch(
                    active[..., :2],
                    epsilon=batch_epsilon,
                    eigenfrequency=predicted_frequency,
                    dx=spacing,
                    dy=spacing,
                    bloch_k_point=batch_k,
                )
                target_residual = evaluate_te_bloch_eigen_residual_torch(
                    active[..., :2],
                    epsilon=batch_epsilon,
                    eigenfrequency=target_frequency,
                    dx=spacing,
                    dy=spacing,
                    bloch_k_point=batch_k,
                )
            predicted_np = predicted_frequency.detach().cpu().numpy()
            target_np = target_frequency.detach().cpu().numpy()
            self_np = self_residual["relative_residual"].detach().cpu().numpy()
            target_np_residual = target_residual["relative_residual"].detach().cpu().numpy()
            rayleigh_np = target_residual["rayleigh_frequency"].detach().cpu().numpy()
            rayleigh_valid_np = target_residual["rayleigh_valid"].detach().cpu().numpy()
            for offset in range(count):
                condition = start + offset
                predicted_value = float(predicted_np[offset])
                target_value = float(target_np[offset])
                self_value = float(self_np[offset]) / residual_solver_floor_scale
                target_value_residual = float(target_np_residual[offset]) / residual_solver_floor_scale
                rayleigh_value = float(rayleigh_np[offset])
                rayleigh_valid = bool(rayleigh_valid_np[offset]) and math.isfinite(rayleigh_value)
                k_index = int(condition_k_indices[condition])
                k_point = condition_k_points[condition]
                rows.append(
                    {
                        "case": str(case["name"]),
                        "candidate": str(case["candidate"]),
                        "kind": "pino",
                        "seed": int(case["seed"]),
                        "split": split,
                        "resolution": resolution,
                        "source_sample_id": source_id,
                        "source_sample_hash": str(payload["source_hash"]),
                        "k_index": k_index,
                        "k_x": float(k_point[0]),
                        "k_y": float(k_point[1]),
                        "band_index_one_based": int(condition_bands[condition]),
                        "frequency_prediction": predicted_value,
                        "frequency_truth": target_value,
                        "frequency_mre_pct": 100.0
                        * abs(predicted_value - target_value)
                        / max(abs(target_value), 1.0e-12),
                        "self_relative_residual": self_value,
                        "target_relative_residual": target_value_residual,
                        "target_residual_score_component": math.log1p(target_value_residual**2),
                        "rayleigh_frequency": rayleigh_value if rayleigh_valid else float("nan"),
                        "rayleigh_valid": rayleigh_valid,
                        "rayleigh_target_log_error": (
                            abs(math.log(max(rayleigh_value, 1.0e-12)) - math.log(target_value))
                            if rayleigh_valid
                            else float("nan")
                        ),
                        "residual_solver_floor_scale": residual_solver_floor_scale,
                    }
                )
    synchronize_device(device, torch_module=torch)
    return rows, time.perf_counter() - started


def run_field_eigen_b4_target_residual(
    path: str | Path,
    *,
    run_dir: Path | None = None,
) -> Path:
    """Run the frozen validation-only target-frequency residual diagnostic."""

    import torch

    config_path = Path(path)
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    scope = _diagnostic_scope(raw)
    split, required_seeds, resolution = _validate_contract(raw)
    runtime = dict(raw["runtime"])
    device_info = resolve_device(DeviceConfig.from_mapping(runtime), torch_module=torch)
    device = device_info.torch_device
    output = dict(raw.get("output") or {})
    resume_value = output.get("resume_run_dir")
    if run_dir is not None and resume_value:
        raise ValueError("Specify either run_dir or output.resume_run_dir, not both.")
    out = make_run_dir(
        str(dict(raw["experiment"])["experiment_id"]),
        runs_dir=ROOT / str(output.get("runs_dir", "runs")),
        run_dir=run_dir or (_root_path(str(resume_value)) if resume_value else None),
    )
    logger = setup_logging(
        log_file=out / "run.log",
        run_meta={"stage": "field_eigen_te_b4_target_residual_64"},
    )
    ensure_figures_dir(out)
    write_resolved_config(out, yaml.safe_dump(raw, sort_keys=False, allow_unicode=True))
    started = time.perf_counter()

    dataset = dict(raw["dataset"])
    input_hashes = _validate_dataset_lineage(dataset)
    candidates = _candidate_cases(raw, required_seeds=required_seeds)
    cases: list[dict[str, Any]] = []
    for candidate, candidate_cases in candidates.items():
        for case in candidate_cases:
            cases.append({**case, "candidate": candidate})
    if scope == "seed0_pilot":
        source_decision, decision_lineage = _validate_p6_pilot_source(
            raw,
            candidates=candidates,
        )
    else:
        source_decision, decision_lineage = _validate_source_decision(
            raw,
            candidates=candidates,
        )
    input_lineage = {**input_hashes, **decision_lineage}

    sidecar = _read_sidecar(_root_path(str(dataset["k_path_sidecar_path"])))
    k_points = np.asarray(sidecar["k_points"], dtype=np.float32)
    unique_k_indices = _unique_k_indices(sidecar)
    evaluation = dict(raw["evaluation"])
    if len(k_points) != int(evaluation["path_index_count"]):
        raise ValueError("Configured path-index count does not match the frozen k-path.")
    if len(unique_k_indices) != int(evaluation["unique_coordinate_count"]):
        raise ValueError("Configured unique-coordinate count does not match the frozen k-path.")
    band_bounds = tuple(int(value) for value in dict(raw["normalization"])["band_range_one_based"])
    bands = np.arange(band_bounds[0], band_bounds[1] + 1, dtype=np.int64)

    structures = _load_b3_structures(
        _root_path(str(dataset["field_hdf5_path"])),
        splits=(split,),
    )
    if len(structures[split]) != int(evaluation["structures_per_split"]):
        raise ValueError("Configured validation structure count does not match the frozen field dataset.")
    with np.load(_root_path(str(dataset["v2_frequency_dataset_path"])), allow_pickle=True) as bundle:
        truth = np.asarray(bundle["Wh"], dtype=np.float32)
        metadata_jsonl = bundle["metadata_jsonl"].item()
    _verify_v2_source_lineage(structures, metadata_jsonl)
    if int(bands[-1]) > int(truth.shape[2]) or len(k_points) != int(truth.shape[1]):
        raise ValueError("V2 frequency target shape does not match the frozen k-path and band range.")

    floor_scale = float(evaluation["residual_solver_floor_scale"])
    if not math.isfinite(floor_scale) or floor_scale <= 0.0:
        raise ValueError("Residual solver-floor scale must be positive and finite.")
    batch_size = int(evaluation["batch_size"])
    if batch_size <= 0:
        raise ValueError("Target-residual batch size must be positive.")

    rows: list[dict[str, Any]] = []
    history: list[dict[str, Any]] = []
    identities: list[dict[str, Any]] = []
    expected_rows = len(structures[split]) * len(unique_k_indices) * len(bands)
    for case in cases:
        model, identity = _load_checkpoint_case(
            case,
            device,
            torch,
            expected_dataset_hash=input_hashes["field_hdf5"],
        )
        identities.append(
            {
                "case": case["name"],
                "candidate": case["candidate"],
                "seed": case["seed"],
                **identity,
            }
        )
        fingerprint = _json_fingerprint(
            {
                "config": {key: value for key, value in raw.items() if key != "output"},
                "input_lineage": input_lineage,
                "case": case,
                "identity": identity,
                "split": split,
                "resolution": resolution,
            }
        )
        partial = out / "partials" / f"{case['name']}__{split}__r{resolution}.json"
        case_rows = _load_resumable_partial(
            partial,
            fingerprint=fingerprint,
            expected_rows=expected_rows,
        )
        resumed = case_rows is not None
        elapsed = 0.0
        if case_rows is None:
            case_rows, elapsed = _case_rows(
                case=case,
                model=model,
                identity=identity,
                structures=structures[split],
                split=split,
                k_points=k_points,
                unique_k_indices=unique_k_indices,
                bands=bands,
                truth=truth,
                resolution=resolution,
                residual_solver_floor_scale=floor_scale,
                normalization=dict(raw["normalization"]),
                batch_size=batch_size,
                device=device,
                torch=torch,
            )
            _atomic_write_json(
                partial,
                {
                    "input_fingerprint": fingerprint,
                    "case": str(case["name"]),
                    "split": split,
                    "resolution": resolution,
                    "row_count": len(case_rows),
                    "rows": case_rows,
                },
            )
        per_condition_ms = 1000.0 * elapsed / max(len(case_rows), 1)
        for row in case_rows:
            row["eval_time_s_case"] = elapsed
            row["inference_time_per_condition_ms"] = per_condition_ms
        rows.extend(case_rows)
        history.append(
            {
                "case": case["name"],
                "candidate": case["candidate"],
                "seed": case["seed"],
                "split": split,
                "resolution": resolution,
                "row_count": len(case_rows),
                "resumed": resumed,
                "eval_time_s": elapsed,
                "inference_time_per_condition_ms": per_condition_ms,
            }
        )
        logger.info(
            "%s target-residual case %s rows=%d",
            "Resumed" if resumed else "Completed",
            case["name"],
            len(case_rows),
        )

    structure_rows = _structure_scores(rows)
    statistics = dict(raw["statistics"])
    thresholds = dict(raw["promotion_thresholds"]["target_residual_calibration"])
    calibration = _calibration_rows(
        structure_rows,
        bootstrap_seed=int(statistics["bootstrap_seed"]),
        bootstrap_repeats=int(statistics["bootstrap_repeats"]),
        thresholds=thresholds,
    )
    if scope == "seed0_pilot":
        decision = _pilot_candidate_decision(
            calibration,
            structure_rows,
            candidates=candidates,
            thresholds=thresholds,
        )
    else:
        decision = _candidate_decision(
            calibration,
            structure_rows,
            candidates=candidates,
            source_decision=source_decision,
            thresholds=thresholds,
            required_seeds=required_seeds,
        )
    wall_time = time.perf_counter() - started

    _write_csv(out / "target_residual_per_case.csv", rows)
    _write_csv(out / "target_residual_structure_scores.csv", structure_rows)
    _write_csv(out / "target_residual_calibration.csv", calibration)
    _write_csv(out / "history.csv", history)
    write_json(
        out / "lineage.json",
        {
            "inputs": input_lineage,
            "diagnostic_scope": scope,
            "source_decision": source_decision,
            "model_identities": identities,
            "evaluation_split": split,
            "resolution": resolution,
            "unique_k_indices": unique_k_indices,
            "band_indices_one_based": [int(value) for value in bands],
            "test_accessed": False,
            "mpb_accessed": False,
        },
    )
    write_json(out / "candidate_decision.json", decision)
    write_metrics(
        out,
        {
            "case_count": len(cases),
            "structure_score_count": len(structure_rows),
            "condition_row_count": len(rows),
            "partial_artifact_count": len(history),
            "resumed_partial_count": sum(bool(row["resumed"]) for row in history),
            "eval_time_s": float(sum(float(row["eval_time_s"]) for row in history)),
            "wall_time_total_s": wall_time,
            "peak_gpu_memory_mb": peak_gpu_memory_mb(device, torch_module=torch),
            "decision": decision,
        },
    )
    write_results(
        out,
        {
            "status": (
                "p6_seed0_target_residual_pilot_completed"
                if scope == "seed0_pilot"
                else "target_residual_64_diagnostic_completed"
            ),
            "decision": decision,
            "test_accessed": False,
            "mpb_accessed": False,
        },
    )
    write_run_meta(
        out,
        {
            **collect_device_metadata(device_info),
            "status": (
                "p6_seed0_target_residual_pilot_completed"
                if scope == "seed0_pilot"
                else "target_residual_64_diagnostic_completed"
            ),
            "test_accessed": False,
            "mpb_accessed": False,
            "wall_time_total_s": wall_time,
        },
    )
    return out


__all__ = [
    "is_field_eigen_b4_target_residual_config",
    "run_field_eigen_b4_target_residual",
]

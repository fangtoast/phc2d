"""Execute and record solver replay for a frozen candidate pool."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from phc2d.data import load_forward_dataset, recover_k_path
from phc2d.inverse.config import config_mapping as _mapping
from phc2d.inverse.selection import a2_candidate_band_mre
from phc2d.solvers.mpb import MpbBandSolverConfig, solve_bands_for_rho_mpb
from phc2d.solvers.mpb_parallel import (
    MPBParallelConfig,
    MPBWorkerJob,
    hash_array,
    run_mpb_worker_jobs,
)
from phc2d.workflows.inverse.generator_comparison.artifacts import write_csv as _write_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    METHODS,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config as _dataset_cfg,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    evidence_status as _evidence_status,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_objective_bridge as _is_objective_bridge,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_objective_bridge_test625 as _is_objective_bridge_test625,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    require_file_hash as _require_hash,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    solver_config as _solver_config,
)
from phc2d.workflows.inverse.generator_comparison.protocol import SolverFn


def _fake_solver(
    rho: np.ndarray,
    *,
    k_points: Sequence[Sequence[float]],
    config: MpbBandSolverConfig,
) -> tuple[np.ndarray, dict[str, Any]]:
    seed = int(hash_array(np.asarray(rho))[:8], 16)
    rng = np.random.default_rng(seed)
    bands = np.sort(
        rng.uniform(0.15, 0.85, size=(len(k_points), int(config.num_bands))),
        axis=1,
    ).astype(np.float32)
    return bands, {"backend": "fake_mpb", "seed": seed}


def run_a2_replay(
    config_path: str | Path,
    *,
    run_dir: str | Path,
    fake_mpb: bool = False,
    smoke: bool = False,
    pilot: bool = False,
    solver_fn: SolverFn | None = None,
) -> Path:
    """Replay frozen top-M candidates with structure-hash caching and shard resume."""

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    formal_candidate_dir = run / "candidates"
    candidate_dir = (
        run / "smoke_fake"
        if fake_mpb or (smoke and not (formal_candidate_dir / "candidate_manifest.frozen.json").is_file())
        else formal_candidate_dir
    )
    manifest_path = candidate_dir / "candidate_manifest.frozen.json"
    hash_path = candidate_dir / "candidate_manifest.sha256.json"
    expected_manifest_hash = json.loads(hash_path.read_text(encoding="utf-8"))["sha256"]
    _require_hash(manifest_path, expected_manifest_hash, label="frozen candidate manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if _is_objective_bridge(cfg) and not fake_mpb and not smoke:
        health_path = candidate_dir / "candidate_health_decision.json"
        health = json.loads(health_path.read_text(encoding="utf-8"))
        if str(health.get("status")) != "pass":
            raise RuntimeError("candidate-health gate did not pass; MPB replay is prohibited")
        if not pilot:
            if _is_objective_bridge_test625(cfg):
                evaluation_cfg = _mapping(cfg.get("evaluation"), name="evaluation")
                parent_path = Path(str(evaluation_cfg["parent_aggregate_results_path"]))
                _require_hash(
                    parent_path,
                    str(evaluation_cfg["parent_aggregate_results_sha256"]),
                    label="parent bridge aggregate results",
                )
                parent = json.loads(parent_path.read_text(encoding="utf-8"))
                if str(parent.get("status")) != "adjustment_pilot_full_100_completed":
                    raise RuntimeError(
                        "test625 replay requires a completed 100-target objective-bridge parent"
                    )
            else:
                promotion_path = run / "pilot" / "promotion_decision.json"
                if not promotion_path.is_file():
                    raise FileNotFoundError(
                        "objective-bridge full replay requires pilot/promotion_decision.json"
                    )
                promotion = json.loads(promotion_path.read_text(encoding="utf-8"))
                if str(promotion.get("status")) != "promote_full_100":
                    raise RuntimeError(
                        "mixture pilot did not pass; objective-bridge full replay is prohibited"
                    )
    replay_dir = run / (
        "replay_fake"
        if fake_mpb
        else ("replay_smoke" if smoke else ("replay_pilot" if pilot else "replay"))
    )
    replay_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = (run / "replay" / "structure_cache") if pilot else replay_dir / "structure_cache"
    references: list[dict[str, Any]] = []
    unique: dict[str, np.ndarray] = {}
    references_by_method: dict[str, int] = {method: 0 for method in METHODS}
    max_targets = 2 if smoke else None
    max_candidates = 2 if smoke else int(_protocol(cfg)["replay_top_m"])
    replay_cfg = _mapping(cfg.get("replay"), name="replay")
    seeded_cache_pair_count = 0
    if not fake_mpb and not smoke and not pilot:
        cache_dir.mkdir(parents=True, exist_ok=True)
        for source_value in replay_cfg.get("seed_structure_cache_dirs", ()):
            source_dir = Path(str(source_value))
            if not source_dir.is_dir():
                raise FileNotFoundError(f"seed structure cache not found: {source_dir}")
            for source_json in source_dir.glob("*.json"):
                source_npy = source_json.with_suffix(".npy")
                if not source_npy.is_file():
                    raise FileNotFoundError(
                        f"seed structure cache is missing bands array: {source_npy}"
                    )
                payload = json.loads(source_json.read_text(encoding="utf-8"))
                if str(payload.get("status")) != "computed" or str(payload.get("error", "")):
                    raise ValueError(f"seed structure cache contains a failed result: {source_json}")
                destination_json = cache_dir / source_json.name
                destination_npy = cache_dir / source_npy.name
                if not destination_json.exists():
                    shutil.copy2(source_json, destination_json)
                if not destination_npy.exists():
                    shutil.copy2(source_npy, destination_npy)
                seeded_cache_pair_count += 1
    replay_methods = (
        set(METHODS)
        if fake_mpb
        else {str(item) for item in replay_cfg.get("methods", METHODS)}
    )
    pilot_positions = {
        int(item)
        for item in _mapping(cfg.get("pilot"), name="pilot").get("target_positions", ())
    }
    for record in manifest["records"]:
        if str(record["method"]) not in replay_methods:
            continue
        if pilot and int(record["target_position"]) not in pilot_positions:
            continue
        if max_targets is not None and int(record["target_position"]) >= max_targets:
            continue
        candidates = np.asarray(record["candidates"], dtype=np.float32)
        for rank_position, candidate_index in enumerate(record["selected_indices"][:max_candidates]):
            rho = np.asarray(candidates[int(candidate_index)], dtype=np.float32).reshape(-1)
            structure_hash = hash_array(rho)
            unique.setdefault(structure_hash, rho)
            references.append(
                {
                    "record_id": record["record_id"],
                    "method": record["method"],
                    "target_index": int(record["target_index"]),
                    "rank_position": int(rank_position),
                    "candidate_index": int(candidate_index),
                    "structure_sha256": structure_hash,
                }
            )
            references_by_method[str(record["method"])] += 1
    per_method_cap = int(_mapping(cfg.get("replay"), name="replay").get("per_method_solve_cap", 500))
    for method, count in references_by_method.items():
        if count > per_method_cap:
            raise ValueError(f"{method} replay references exceed configured cap {per_method_cap}: {count}")
    bundle = load_forward_dataset(_dataset_cfg(cfg)["path"])
    k_path = recover_k_path(bundle)
    solver_config = _solver_config(cfg)
    jobs = [
        MPBWorkerJob(
            sample_id=structure_hash,
            sample_index=position,
            split="candidate",
            rho=rho,
            k_points=np.asarray(k_path.coordinates, dtype=np.float64).tolist(),
            solver_config=solver_config,
            rho_hash=structure_hash,
            geometry_hash=structure_hash,
        )
        for position, (structure_hash, rho) in enumerate(sorted(unique.items()))
    ]
    parallel = MPBParallelConfig(
        workers=int(replay_cfg.get("workers_requested", 8)),
        min_workers=1,
        max_workers=int(replay_cfg.get("workers_requested", 8)),
        worker_backend=str(replay_cfg.get("worker_backend", "isolated_subprocess")),
        fail_fast=bool(replay_cfg.get("fail_fast", True)),
        suppress_solver_output=bool(replay_cfg.get("suppress_solver_output", True)),
    )
    chosen_solver = solver_fn or (_fake_solver if fake_mpb else solve_bands_for_rho_mpb)
    results, summary = run_mpb_worker_jobs(
        jobs,
        config=parallel,
        shard_dir=cache_dir,
        solver_fn=chosen_solver,
    )
    by_hash = {result.rho_hash: result for result in results}
    replay_rows: list[dict[str, Any]] = []
    replay_band_rows: list[dict[str, Any]] = []
    records_by_id = {str(record["record_id"]): record for record in manifest["records"]}
    for reference in references:
        result = by_hash[reference["structure_sha256"]]
        target_record = records_by_id[reference["record_id"]]
        target = np.asarray(target_record["condition"]["Wh"], dtype=np.float32)
        if result.bands is None:
            shard_npy = cache_dir / f"{result.sample_id}.npy"
            if shard_npy.is_file():
                bands = np.asarray(np.load(shard_npy, allow_pickle=False), dtype=np.float32)
            else:
                bands = np.empty((0, 0), dtype=np.float32)
        else:
            bands = np.asarray(result.bands, dtype=np.float32)
        error = float(a2_candidate_band_mre(bands[None, :, :], target)[0]) if bands.size else None
        replay_rows.append(
            {
                **reference,
                "status": result.status,
                "resumed": bool(result.resumed),
                "mpb_replay_mre": error,
                "mpb_replay_time_s": float(result.solve_time_s),
                "worker_pid": int(result.pid),
                "solver_metadata": result.solve_metadata,
            }
        )
        if bands.size:
            for band_index in range(int(bands.shape[1])):
                band_delta = np.abs(
                    np.asarray(bands[:, band_index], dtype=np.float64)
                    - np.asarray(target[:, band_index], dtype=np.float64)
                )
                band_relative = band_delta / np.maximum(
                    np.abs(np.asarray(target[:, band_index], dtype=np.float64)),
                    1.0e-8,
                )
                replay_band_rows.append(
                    {
                        **reference,
                        "band_one_based": int(band_index + 1),
                        "mpb_replay_mre": float(np.mean(band_relative)),
                        "mpb_replay_mae": float(np.mean(band_delta)),
                    }
                )
    _atomic_json(replay_dir / "replay_references.json", references)
    _write_csv(replay_dir / "replay_candidates.csv", replay_rows)
    _write_csv(replay_dir / "per_candidate_band_metrics.csv", replay_band_rows)
    _atomic_json(replay_dir / "worker_summary.json", summary)
    _atomic_json(
        replay_dir / "metrics.json",
        {
            **summary,
            "reference_count": len(references),
            "unique_structure_count": len(unique),
            "structure_cache_hit_count": len(references) - len(unique),
            "seeded_structure_cache_pair_count": seeded_cache_pair_count,
            "evidence_status": "fake_mpb_smoke"
            if fake_mpb
            else (
                "real_mpb_smoke"
                if smoke
                else ("single_seed_adjustment_pilot_replay" if pilot else _evidence_status(cfg))
            ),
        },
    )
    _atomic_json(
        replay_dir / "results.json",
        {
            "status": "replay_completed" if summary["failed_count"] == 0 else "replay_failed",
            "fake_mpb": bool(fake_mpb),
            "smoke": bool(smoke),
            "pilot": bool(pilot),
        },
    )
    if smoke and not fake_mpb and summary["failed_count"] == 0:
        total_solver_time = float(sum(float(result.solve_time_s) for result in results))
        resolved_workers = max(int(summary["workers_resolved"]), 1)
        preflight_path = run / "preflight_decision.json"
        preflight = json.loads(preflight_path.read_text(encoding="utf-8"))
        preflight.update(
            {
                "status": "ready_to_execute",
                "next_status": "a2_1_training",
                "real_mpb_smoke_pass": True,
                "real_mpb_smoke_unique_structures": len(unique),
                "real_mpb_smoke_solver_time_s_total": total_solver_time,
                "real_mpb_smoke_solver_time_per_candidate_s": total_solver_time / max(len(results), 1),
                "real_mpb_smoke_parallel_wall_lower_bound_s": total_solver_time / resolved_workers,
                "real_mpb_smoke_last_invocation_wall_time_s": float(summary["worker_wall_time_s"]),
                "real_mpb_smoke_last_invocation_resumed_count": int(summary["resumed_count"]),
            }
        )
        _atomic_json(preflight_path, preflight)
    return replay_dir

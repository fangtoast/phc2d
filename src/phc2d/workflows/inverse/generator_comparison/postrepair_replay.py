"""Replay the fixed post-repair sample with the declared solver."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import yaml

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.workflows.inverse.generator_comparison import stage_configs
from phc2d.workflows.inverse.generator_comparison.artifacts import read_csv as _read_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config as _dataset_cfg,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    require_file_hash as _require_hash,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)
from phc2d.workflows.inverse.generator_comparison.protocol import SolverFn
from phc2d.workflows.inverse.generator_comparison.surrogate_replay import _is_wsl_meep_env


def _postrepair_fixed_manifest(
    cfg: Mapping[str, Any],
    *,
    positions: Sequence[int],
    path: Path,
    policy: str,
) -> list[int]:
    all_indices = _target_indices(cfg)
    indices = [all_indices[int(position)] for position in positions]
    _atomic_json(
        path,
        {
            "version": 2,
            "selection_unit": "target_index",
            "selection_policy": policy,
            "dataset_sha256": str(_dataset_cfg(cfg)["expected_sha256"]),
            "dataset_split": "val",
            "target_indices": indices,
        },
    )
    return indices


def run_a2_postrepair_smoke_replay(
    config_path: str | Path,
    *,
    run_dir: str | Path,
    solver_fn: SolverFn | None = None,
) -> Path:
    """Run and decide the fixed two-target real-MPB gate for healthy recipes only."""

    from phc2d.replay import run_replay_mpb

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    manifest_path = run / "candidate_pool_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not bool(manifest.get("real_mpb_smoke_authorized")):
        raise RuntimeError("candidate-health selection did not authorize real-MPB smoke")
    candidates_path = Path(str(manifest["strategy_candidates_path"]))
    _require_hash(
        candidates_path,
        str(manifest["strategy_candidates_sha256"]),
        label="post-repair strategy candidates",
    )
    smoke = _mapping(cfg.get("smoke"), name="smoke")
    positions = [int(item) for item in smoke["target_positions"]]
    target_manifest = run / "real_mpb_smoke_target_manifest.json"
    _postrepair_fixed_manifest(
        cfg,
        positions=positions,
        path=target_manifest,
        policy="fixed_two_target_postrepair_smoke",
    )
    replay_dir = run / "real_mpb_smoke"
    replay_cfg = stage_configs.postrepair_replay_config(
        cfg,
        candidates_path=candidates_path,
        target_manifest_path=target_manifest,
        run_dir=replay_dir,
        top_m=int(smoke["top_m"]),
        n_targets=len(positions),
        stage="postrepair_real_mpb_smoke",
    )
    replay_path = run / "real_mpb_smoke.yaml"
    replay_path.write_text(
        yaml.safe_dump(replay_cfg, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    if solver_fn is None and not _is_wsl_meep_env():
        raise RuntimeError(
            "post-repair real-MPB smoke must run inside WSL Ubuntu with CONDA_DEFAULT_ENV=meep_env"
        )
    run_replay_mpb(replay_path, solver_fn=solver_fn)
    metrics = json.loads((replay_dir / "metrics.json").read_text(encoding="utf-8"))
    strategy_rows = _read_csv(replay_dir / "per_strategy_replay_metrics.csv")
    finite = all(
        math.isfinite(float(value))
        for row in strategy_rows
        for key, value in row.items()
        if key != "strategy_id" and str(value).strip() != ""
    )
    gaps = [
        abs(float(row["surrogate_replay_gap_bands_2_10_pct"])) for row in strategy_rows
    ]
    failures: list[str] = []
    if float(metrics.get("mpb_replay_success_rate", 0.0)) != 1.0:
        failures.append("solver_failure_nonzero")
    if not finite:
        failures.append("non_finite_replay_metric")
    if float(np.mean(gaps)) > float(smoke["mean_surrogate_replay_gap_max_pct"]):
        failures.append(
            f"mean_absolute_surrogate_replay_gap_pct:{float(np.mean(gaps))}>"
            f"{float(smoke['mean_surrogate_replay_gap_max_pct'])}"
        )
    decision = {
        "status": "pass" if not failures else "blocked",
        "evidence_status": "two_target_real_mpb_pipeline_smoke",
        "conclusion_scope": str(smoke["conclusion_scope"]),
        "selected_variant_count": len(strategy_rows),
        "target_count": len(positions),
        "solver_failure_count": 0
        if float(metrics.get("mpb_replay_success_rate", 0.0)) == 1.0
        else 1,
        "metrics_finite": finite,
        "mean_absolute_surrogate_replay_gap_pct": float(np.mean(gaps)),
        "failures": failures,
        "pilot_replay_authorized": not failures,
        "model_superiority_claim_authorized": False,
    }
    _atomic_json(run / "real_mpb_smoke_decision.json", decision)
    return replay_dir


def run_a2_postrepair_pilot_replay(
    config_path: str | Path,
    *,
    run_dir: str | Path,
    solver_fn: SolverFn | None = None,
) -> Path:
    """Run the fixed four-stratum 20-target Top-5 pilot after a passing smoke."""

    from phc2d.replay import run_replay_mpb

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    smoke_path = run / "real_mpb_smoke_decision.json"
    if not smoke_path.is_file():
        raise FileNotFoundError("real_mpb_smoke_decision.json is required before the pilot")
    smoke = json.loads(smoke_path.read_text(encoding="utf-8"))
    if str(smoke.get("status")) != "pass" or not bool(smoke.get("pilot_replay_authorized")):
        raise RuntimeError("20-target pilot is blocked by the real-MPB smoke decision")
    manifest = json.loads((run / "candidate_pool_manifest.json").read_text(encoding="utf-8"))
    candidates_path = Path(str(manifest["strategy_candidates_path"]))
    pilot = _mapping(cfg.get("pilot"), name="pilot")
    positions = [int(item) for item in pilot["target_positions"]]
    target_manifest = run / "pilot_target_manifest.json"
    _postrepair_fixed_manifest(
        cfg,
        positions=positions,
        path=target_manifest,
        policy="fixed_four_strata_20_target_postrepair_pilot",
    )
    replay_dir = run / "pilot_replay"
    replay_cfg = stage_configs.postrepair_replay_config(
        cfg,
        candidates_path=candidates_path,
        target_manifest_path=target_manifest,
        run_dir=replay_dir,
        top_m=int(pilot["top_m"]),
        n_targets=len(positions),
        stage="postrepair_single_seed_20_target_pilot",
    )
    replay_path = run / "pilot_replay.yaml"
    replay_path.write_text(
        yaml.safe_dump(replay_cfg, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    if solver_fn is None and not _is_wsl_meep_env():
        raise RuntimeError(
            "post-repair 20-target pilot must run inside WSL Ubuntu with CONDA_DEFAULT_ENV=meep_env"
        )
    return run_replay_mpb(replay_path, solver_fn=solver_fn)

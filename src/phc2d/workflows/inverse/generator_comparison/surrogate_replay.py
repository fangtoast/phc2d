"""Replay selected surrogate variants under pilot and smoke budgets."""

from __future__ import annotations

import json
import os
from pathlib import Path

import yaml

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.workflows.inverse.generator_comparison import stage_configs
from phc2d.workflows.inverse.generator_comparison.artifacts import write_json as _atomic_json
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config as _dataset_cfg,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)
from phc2d.workflows.inverse.generator_comparison.protocol import SolverFn


def _is_wsl_meep_env() -> bool:
    return bool(os.environ.get("WSL_DISTRO_NAME")) and os.environ.get("CONDA_DEFAULT_ENV") == "meep_env"


def run_a2_surrogate_pilot_replay(
    config_path: str | Path,
    *,
    run_dir: str | Path,
    solver_fn: SolverFn | None = None,
) -> Path:
    """Replay the deduplicated union of seven Top-M selections on validation targets."""

    from phc2d.replay import run_replay_mpb

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    strategy_candidates_path = run / "screen" / "strategy_candidates.json"
    if not strategy_candidates_path.is_file():
        raise FileNotFoundError("screen/strategy_candidates.json is required before pilot replay")
    pilot = _mapping(cfg.get("pilot"), name="pilot")
    all_indices = _target_indices(cfg)
    candidate_manifest_path = run / "candidate_pool_manifest.json"
    if not candidate_manifest_path.is_file():
        raise FileNotFoundError(
            "candidate_pool_manifest.json is required before pilot replay"
        )
    candidate_manifest = json.loads(candidate_manifest_path.read_text(encoding="utf-8"))
    candidate_targets = list(candidate_manifest.get("targets", ()))
    replay_top_m = int(_protocol(cfg)["replay_top_m"])
    coverage_shortfalls = [
        {
            "target_position": int(position),
            "target_index": int(candidate_targets[int(position)]["target_index"]),
            "effective_k": int(candidate_targets[int(position)]["candidate_count"]),
            "required_top_m": replay_top_m,
        }
        for position in pilot["target_positions"]
        if int(candidate_targets[int(position)]["candidate_count"]) < replay_top_m
    ]
    if coverage_shortfalls:
        _atomic_json(
            run / "pilot_replay_blocked.json",
            {
                "status": "blocked_candidate_coverage",
                "reason": "one or more fixed pilot targets cannot supply Top-M candidates",
                "shortfalls": coverage_shortfalls,
                "real_mpb_started": False,
            },
        )
        raise RuntimeError(
            "20-target pilot replay is blocked because the frozen candidate pool "
            "does not provide Top-M candidates for every fixed pilot target"
        )
    pilot_indices = [all_indices[int(position)] for position in pilot["target_positions"]]
    pilot_manifest_path = run / "pilot_target_manifest.json"
    _atomic_json(
        pilot_manifest_path,
        {
            "version": 1,
            "selection_unit": "target_index",
            "selection_policy": "fixed_four_validation_strata_positions",
            "dataset_sha256": str(_dataset_cfg(cfg)["expected_sha256"]),
            "dataset_split": "val",
            "target_indices": pilot_indices,
        },
    )
    replay_dir = run / "pilot_replay"
    replay_config = stage_configs.surrogate_pilot_replay_config(
        cfg,
        strategy_candidates_path=strategy_candidates_path,
        target_indices_path=pilot_manifest_path,
        run_dir=replay_dir,
    )
    if solver_fn is None and not _is_wsl_meep_env():
        raise RuntimeError(
            "real-MPB surrogate pilot replay must run inside WSL Ubuntu "
            "with CONDA_DEFAULT_ENV=meep_env"
        )
    config_out = run / "pilot_replay.yaml"
    config_out.write_text(
        yaml.safe_dump(replay_config, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    return run_replay_mpb(config_out, solver_fn=solver_fn)


def run_a2_surrogate_smoke_replay(
    config_path: str | Path,
    *,
    run_dir: str | Path,
    real_mpb: bool,
    solver_fn: SolverFn | None = None,
) -> Path:
    """Run the fixed two-target, two-candidate replay gate for seven strategies."""

    from phc2d.replay import run_replay_mpb

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    strategy_candidates_path = run / "screen" / "strategy_candidates.json"
    if not strategy_candidates_path.is_file():
        raise FileNotFoundError("screen/strategy_candidates.json is required before replay smoke")
    pilot = _mapping(cfg.get("pilot"), name="pilot")
    all_indices = _target_indices(cfg)
    smoke_positions = [int(item) for item in pilot["target_positions"][:2]]
    smoke_indices = [all_indices[position] for position in smoke_positions]
    smoke_name = "real_mpb_smoke" if real_mpb else "fake_mpb_smoke"
    smoke_manifest_path = run / f"{smoke_name}_target_manifest.json"
    _atomic_json(
        smoke_manifest_path,
        {
            "version": 1,
            "selection_unit": "target_index",
            "selection_policy": "first_two_fixed_pilot_positions",
            "dataset_sha256": str(_dataset_cfg(cfg)["expected_sha256"]),
            "dataset_split": "val",
            "target_indices": smoke_indices,
        },
    )
    smoke_dir = run / smoke_name
    replay_config = stage_configs.surrogate_pilot_replay_config(
        cfg,
        strategy_candidates_path=strategy_candidates_path,
        target_indices_path=smoke_manifest_path,
        run_dir=smoke_dir,
    )
    replay_config["experiment"]["experiment_id"] = f"{_protocol(cfg)['id']}_{smoke_name}"
    replay_config["experiment"]["stage"] = (
        "inverse_strategy_candidate_real_mpb_smoke"
        if real_mpb
        else "inverse_strategy_candidate_fake_mpb_smoke"
    )
    replay_config["replay"].update(
        {
            "backend": "real_mpb" if real_mpb else "fake_mpb",
            "require_real_mpb": bool(real_mpb),
            "n_targets": 2,
            "replay_top_m": 2,
            "environment": (
                "WSL Ubuntu + conda meep_env"
                if real_mpb
                else "deterministic fake-MPB test boundary"
            ),
        }
    )
    if real_mpb and solver_fn is None and not _is_wsl_meep_env():
        raise RuntimeError(
            "two-target real-MPB smoke must run inside WSL Ubuntu "
            "with CONDA_DEFAULT_ENV=meep_env"
        )
    config_out = run / f"{smoke_name}.yaml"
    config_out.write_text(
        yaml.safe_dump(replay_config, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    return run_replay_mpb(config_out, solver_fn=solver_fn)

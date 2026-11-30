"""Dispatch a requested generator-comparison stage under its frozen protocol."""

from __future__ import annotations

from pathlib import Path

from phc2d.workflows.inverse.generator_comparison.aggregate import run_a2_aggregate
from phc2d.workflows.inverse.generator_comparison.checkpoint_selection import (
    run_a2_postrepair_select,
)
from phc2d.workflows.inverse.generator_comparison.derive_configs import (
    run_a2_surrogate_derive_formal,
    run_a2_surrogate_derive_objective,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_postrepair_validation as _is_postrepair_validation,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    is_surrogate_ablation as _is_surrogate_ablation,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.pilot_summary import run_a2_pilot_aggregate
from phc2d.workflows.inverse.generator_comparison.postrepair_promotion import (
    run_a2_postrepair_promote,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_replay import (
    run_a2_postrepair_pilot_replay,
    run_a2_postrepair_smoke_replay,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_screen import run_a2_postrepair_screen
from phc2d.workflows.inverse.generator_comparison.preflight import run_a2_preflight
from phc2d.workflows.inverse.generator_comparison.protocol import SolverFn
from phc2d.workflows.inverse.generator_comparison.replay import run_a2_replay
from phc2d.workflows.inverse.generator_comparison.sampling import run_a2_sample
from phc2d.workflows.inverse.generator_comparison.surrogate_promotion import (
    run_a2_surrogate_promote,
)
from phc2d.workflows.inverse.generator_comparison.surrogate_replay import (
    run_a2_surrogate_pilot_replay,
    run_a2_surrogate_smoke_replay,
)
from phc2d.workflows.inverse.generator_comparison.surrogate_screen import (
    run_a2_surrogate_sample,
    run_a2_surrogate_screen,
)
from phc2d.workflows.inverse.generator_comparison.training import run_a2_train


def run_a2_benchmark(
    config_path: str | Path,
    *,
    stage: str,
    run_dir: str | Path | None = None,
    solver_fn: SolverFn | None = None,
) -> Path:
    """Run one resumable A2 stage: preflight/train/sample/replay/aggregate/smoke."""

    normalized = str(stage).strip().lower()
    cfg = _read_yaml(config_path)
    surrogate_ablation = _is_surrogate_ablation(cfg)
    postrepair_validation = _is_postrepair_validation(cfg)
    if normalized == "preflight":
        return run_a2_preflight(config_path, run_dir=run_dir)
    if run_dir is None:
        raise ValueError(f"--run-dir is required for A2 stage {normalized!r}")
    if postrepair_validation:
        if normalized == "sample":
            return run_a2_postrepair_select(config_path, run_dir=run_dir)
        if normalized == "screen":
            return run_a2_postrepair_screen(config_path, run_dir=run_dir)
        if normalized == "real-smoke":
            return run_a2_postrepair_smoke_replay(
                config_path,
                run_dir=run_dir,
                solver_fn=solver_fn,
            )
        if normalized == "pilot-replay":
            return run_a2_postrepair_pilot_replay(
                config_path,
                run_dir=run_dir,
                solver_fn=solver_fn,
            )
        if normalized == "promote":
            return run_a2_postrepair_promote(config_path, run_dir=run_dir)
        raise ValueError(f"unknown A2 post-repair validation stage: {stage!r}")
    if surrogate_ablation:
        if normalized == "fake-smoke":
            return run_a2_surrogate_smoke_replay(
                config_path,
                run_dir=run_dir,
                real_mpb=False,
                solver_fn=solver_fn,
            )
        if normalized == "real-smoke":
            return run_a2_surrogate_smoke_replay(
                config_path,
                run_dir=run_dir,
                real_mpb=True,
                solver_fn=solver_fn,
            )
        if normalized == "sample":
            return run_a2_surrogate_sample(config_path, run_dir=run_dir)
        if normalized == "screen":
            return run_a2_surrogate_screen(config_path, run_dir=run_dir)
        if normalized == "pilot-replay":
            return run_a2_surrogate_pilot_replay(
                config_path,
                run_dir=run_dir,
                solver_fn=solver_fn,
            )
        if normalized == "promote":
            return run_a2_surrogate_promote(config_path, run_dir=run_dir)
        if normalized == "derive-objective":
            return run_a2_surrogate_derive_objective(config_path, run_dir=run_dir)
        if normalized == "derive-formal":
            return run_a2_surrogate_derive_formal(config_path, run_dir=run_dir)
        raise ValueError(f"unknown A2 surrogate-ablation stage: {stage!r}")
    if normalized == "train":
        return run_a2_train(config_path, run_dir=run_dir)
    if normalized == "sample":
        return run_a2_sample(config_path, run_dir=run_dir)
    if normalized == "pilot-replay":
        return run_a2_replay(config_path, run_dir=run_dir, pilot=True, solver_fn=solver_fn)
    if normalized == "pilot-aggregate":
        return run_a2_pilot_aggregate(config_path, run_dir=run_dir)
    if normalized == "replay":
        return run_a2_replay(config_path, run_dir=run_dir, solver_fn=solver_fn)
    if normalized == "aggregate":
        return run_a2_aggregate(config_path, run_dir=run_dir)
    if normalized == "fake-smoke":
        run_a2_sample(config_path, run_dir=run_dir, fake_models=True, target_limit=2)
        run_a2_replay(config_path, run_dir=run_dir, fake_mpb=True, solver_fn=solver_fn)
        return Path(run_dir) / "replay_fake"
    if normalized == "real-smoke":
        return run_a2_replay(config_path, run_dir=run_dir, smoke=True, solver_fn=solver_fn)
    raise ValueError(f"unknown A2 benchmark stage: {stage!r}")

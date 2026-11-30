"""Train a single full-cell forward predictor from a frozen experiment configuration."""

from __future__ import annotations

import argparse
import os
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

from phc2d.forward.training.contracts import (
    resolve_full_cell_training_config as _validate_and_resolve,
)
from phc2d.forward.training.fit import fit_epochs
from phc2d.forward.training.report import publish_training
from phc2d.forward.training.session import TrainingRun, prepare_training
from phc2d.forward.training.snapshots import save_terminal_checkpoints
from phc2d.runs import (
    RUN_LOG_NAME,
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_resolved_config,
)


def _load_yaml(path: Path) -> dict[str, Any]:
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(payload, Mapping):
        raise TypeError("Full-cell forward config must be a mapping")
    return dict(payload)


def run_full_cell_forward(
    config_path: str | Path,
    *,
    model_name: str,
    seed: int,
    run_dir: str | Path | None = None,
    admission_probe: bool = False,
    threshold: float | None = None,
    resolution: int | None = None,
    train_size: int | None = None,
    max_epochs: int | None = None,
    head_kind: str | None = None,
    warm_start_run: str | Path | None = None,
) -> Path:
    """Run one isolated model-plus-seed job from a frozen wave config."""

    config_file = Path(config_path)
    raw_config = _load_yaml(config_file)
    if warm_start_run is not None:
        raw_config.setdefault("continuation", {})["source_run"] = str(
            Path(warm_start_run).resolve()
        )
    resolved = _validate_and_resolve(
        raw_config,
        model_name=model_name,
        seed=seed,
        admission_probe=admission_probe,
        threshold_override=threshold,
        resolution_override=resolution,
        train_size_override=train_size,
        max_epochs_override=max_epochs,
        head_kind_override=head_kind,
    )
    experiment = dict(resolved["experiment"])
    output = dict(resolved["output"])
    task = str(experiment["experiment_id"])
    out = make_run_dir(task, runs_dir=output.get("runs_dir", "runs"), run_dir=run_dir)
    logger = setup_logging(
        log_file=out / RUN_LOG_NAME,
        run_meta={
            "script": "python -m phc2d.forward.full_cell",
            "config_path": str(config_file),
            "model": model_name,
            "seed": int(seed),
            "validation_boundary": "12_job_admission_probe"
            if admission_probe
            else "formal_full_cell_forward_training",
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
        },
    )
    write_resolved_config(out, yaml.safe_dump(resolved, sort_keys=False, allow_unicode=True))
    ensure_figures_dir(out)
    wall_start = time.perf_counter()

    run = TrainingRun(
        resolved, model_name, seed, config_file, admission_probe, out, logger, wall_start
    )
    session = prepare_training(run)
    history = fit_epochs(run, session)
    terminal = save_terminal_checkpoints(run, session, history)
    return publish_training(run, session, history, terminal)


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--admission-probe", action="store_true")
    parser.add_argument("--threshold", type=float)
    parser.add_argument("--resolution", type=int)
    parser.add_argument("--train-size", type=int)
    parser.add_argument("--max-epochs", type=int)
    parser.add_argument("--head-kind", choices=("dense", "k_conditioned"))
    parser.add_argument("--warm-start-run", type=Path)
    args = parser.parse_args(argv)
    print(
        run_full_cell_forward(
            args.config,
            model_name=args.model,
            seed=args.seed,
            run_dir=args.run_dir,
            admission_probe=args.admission_probe,
            threshold=args.threshold,
            resolution=args.resolution,
            train_size=args.train_size,
            max_epochs=args.max_epochs,
            head_kind=args.head_kind,
            warm_start_run=args.warm_start_run,
        )
    )


if __name__ == "__main__":
    main()

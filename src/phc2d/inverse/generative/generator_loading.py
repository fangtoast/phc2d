"""Locate, reconstruct and validate trained conditional generators.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

from phc2d.inverse.config import GenerativeInverseConfig
from phc2d.inverse.generator_runtime import (
    MockConditionalGenerator,
    TrainedConditionalGenerator,
)


def find_latest_generator_checkpoint(cfg: GenerativeInverseConfig) -> Path | None:
    if cfg.run_dir is not None:
        run_dir_model = cfg.run_dir / "model.pt"
        if run_dir_model.is_file():
            return run_dir_model
        run_dir_seed = cfg.run_dir / f"model_seed{int(cfg.seed)}.pt"
        if run_dir_seed.is_file():
            return run_dir_seed
        run_dir_objective_seed = cfg.run_dir / f"objective_model_seed{int(cfg.seed)}.pt"
        if run_dir_objective_seed.is_file():
            return run_dir_objective_seed
    if cfg.generator_checkpoint_path is not None:
        return cfg.generator_checkpoint_path
    runs_root = cfg.runs_dir
    if not runs_root.exists():
        return None
    candidates: list[Path] = []
    for path in runs_root.rglob(f"model_seed{int(cfg.seed)}.pt"):
        if path.parent.name.startswith(cfg.experiment_id):
            candidates.append(path)
    for path in runs_root.rglob("model.pt"):
        if path.parent.name.startswith(cfg.experiment_id):
            candidates.append(path)
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.stat().st_mtime)


def find_latest_experiment_model_checkpoint(cfg: GenerativeInverseConfig) -> Path | None:
    runs_root = cfg.runs_dir
    if not runs_root.exists():
        return None
    candidates: list[Path] = []
    for name in ("model.pt", f"objective_model_seed{int(cfg.seed)}.pt", f"model_seed{int(cfg.seed)}.pt"):
        for path in runs_root.rglob(name):
            parent = path.parent.name
            if parent.startswith(cfg.experiment_id) and "_sample_" not in parent:
                candidates.append(path)
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.stat().st_mtime)


def prepare_sample_config(cfg: GenerativeInverseConfig) -> GenerativeInverseConfig:
    if cfg.experiment_id.endswith("_sample"):
        return cfg
    if not str(cfg.stage).startswith("inverse_objective_train"):
        return cfg
    checkpoint = find_latest_experiment_model_checkpoint(cfg) or cfg.generator_checkpoint_path
    return replace(
        cfg,
        experiment_id=f"{cfg.experiment_id}_sample",
        stage="inverse_sample_surrogate_side_no_mpb_meep",
        generator_checkpoint_path=checkpoint,
    )


def build_generator(cfg: GenerativeInverseConfig, *, candidate_dim: int, torch: Any, device: Any) -> Any:
    checkpoint = find_latest_generator_checkpoint(cfg)
    if checkpoint is not None and checkpoint.is_file():
        return TrainedConditionalGenerator(cfg, checkpoint, torch=torch, device=device)
    if not cfg.allow_mock_generator:
        raise ValueError(
            "Formal inverse sampling requires a trained generator checkpoint. "
            "Run `phc2d inverse train --config ...` first or set inverse.generator_checkpoint_path."
        )
    return MockConditionalGenerator(
        cfg=cfg,
        dim=candidate_dim,
        target_seed_anchor=0.0,
        seed=int(cfg.seed),
        torch=torch,
        device=device,
    )


def resolve_sample_run(cfg: GenerativeInverseConfig) -> Path | None:
    if cfg.run_dir is not None and (cfg.run_dir / "candidates.json").exists():
        return cfg.run_dir

    runs_root = cfg.runs_dir
    if not runs_root.exists():
        return None

    candidates: list[Path] = []
    for path in runs_root.rglob("candidates.json"):
        if path.parent.name.startswith(cfg.experiment_id):
            candidates.append(path.parent)
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.stat().st_mtime)

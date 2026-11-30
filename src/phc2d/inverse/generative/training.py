"""Train conditional generators against paired structural examples.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import os
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.data import load_forward_dataset
from phc2d.inverse.config import (
    GenerativeInverseConfig,
    load_inverse_run_config,
)
from phc2d.inverse.generative.run_artifacts import (
    finalize_run_meta,
    write_history,
)
from phc2d.inverse.generative.training_config import (
    configured_learning_rates,
    device_metadata_with_peak,
    make_inverse_optimizer,
    resolve_runtime_device,
    seed_lr_suffix,
)
from phc2d.inverse.generator_models import (
    _generator_kind,
    _make_generator_network,
)
from phc2d.inverse.runtime_support import require_torch
from phc2d.runs import (
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_metrics,
    write_resolved_config,
    write_results,
)
from phc2d.training import (
    ResolvedDeviceInfo,
    collect_device_metadata,
    reset_peak_gpu_memory,
    synchronize_device,
)


def train_one_generator(
    cfg: GenerativeInverseConfig,
    *,
    seed: int,
    run_dir: Path,
    torch: Any,
    device_info: ResolvedDeviceInfo,
) -> tuple[Path, list[dict[str, Any]], dict[str, Any]]:
    bundle = load_forward_dataset(cfg.dataset_path)
    train_indices = np.asarray(bundle.idx_train, dtype=np.int64)
    if train_indices.size == 0:
        raise ValueError(f"No train split available in {cfg.dataset_path}")
    condition = np.asarray(bundle.Wh[train_indices], dtype=np.float32).reshape(int(train_indices.size), -1)
    target = np.asarray(bundle.rho[train_indices], dtype=np.float32).reshape(int(train_indices.size), -1)
    device = device_info.torch_device
    torch.manual_seed(int(seed))
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(int(seed))
    x = torch.as_tensor(condition, dtype=torch.float32, device=device)
    y = torch.as_tensor(target, dtype=torch.float32, device=device)
    net = _make_generator_network(
        cfg,
        condition_dim=int(x.shape[1]),
        candidate_dim=int(y.shape[1]),
        torch=torch,
    ).to(device)
    optimizer = make_inverse_optimizer(cfg, net.parameters(), torch=torch)
    loss_fn = torch.nn.MSELoss()
    generator = torch.Generator(device=str(device))
    generator.manual_seed(int(seed))
    history: list[dict[str, Any]] = []
    start = time.perf_counter()
    n = int(x.shape[0])
    batch_size = max(1, int(cfg.train_batch_size))
    suffix = seed_lr_suffix(cfg, seed)
    for epoch in range(int(cfg.train_epochs)):
        order = torch.randperm(n, generator=generator, device=device)
        losses: list[float] = []
        net.train()
        for batch_start in range(0, n, batch_size):
            idx = order[batch_start : batch_start + batch_size]
            xb = x.index_select(0, idx)
            yb = y.index_select(0, idx)
            optimizer.zero_grad(set_to_none=True)
            pred = net.reconstruct(xb, torch)
            loss = loss_fn(pred, yb)
            loss.backward()
            optimizer.step()
            losses.append(float(loss.detach().cpu().item()))
        history.append(
            {
                "stage": "train",
                "seed": int(seed),
                "learning_rate": float(cfg.learning_rate),
                "epoch": int(epoch + 1),
                "train_loss": float(np.mean(losses) if losses else 0.0),
            }
        )
        if int(epoch + 1) in set(cfg.checkpoint_epochs):
            torch.save(
                {
                    "model_name": cfg.model_name,
                    "generator_kind": _generator_kind(cfg),
                    "seed": int(seed),
                    "condition_dim": int(x.shape[1]),
                    "candidate_dim": int(y.shape[1]),
                    "latent_dim": int(cfg.latent_dim),
                    "hidden_dim": int(cfg.hidden_dim),
                    "depth": int(cfg.depth),
                    "mode_count": int(cfg.mode_count),
                    "learning_rate": float(cfg.learning_rate),
                    "optimizer": cfg.optimizer,
                    "weight_decay": float(cfg.weight_decay),
                    "state_dict": net.state_dict(),
                    "dataset_path": str(cfg.dataset_path),
                    "condition_target": cfg.condition_target,
                    "output_repr": cfg.output_repr,
                    "epoch": int(epoch + 1),
                },
                run_dir / f"checkpoint_epoch_{int(epoch + 1)}_{suffix}.pt",
            )
    synchronize_device(device, torch_module=torch)
    train_time_s = float(time.perf_counter() - start)
    checkpoint = run_dir / f"model_{suffix}.pt"
    torch.save(
        {
            "model_name": cfg.model_name,
            "generator_kind": _generator_kind(cfg),
            "seed": int(seed),
            "condition_dim": int(x.shape[1]),
            "candidate_dim": int(y.shape[1]),
            "latent_dim": int(cfg.latent_dim),
            "hidden_dim": int(cfg.hidden_dim),
            "depth": int(cfg.depth),
            "mode_count": int(cfg.mode_count),
            "learning_rate": float(cfg.learning_rate),
            "optimizer": cfg.optimizer,
            "weight_decay": float(cfg.weight_decay),
            "state_dict": net.state_dict(),
            "dataset_path": str(cfg.dataset_path),
            "condition_target": cfg.condition_target,
            "output_repr": cfg.output_repr,
        },
        checkpoint,
    )
    metrics = {
        "seed": int(seed),
        "learning_rate": float(cfg.learning_rate),
        "train_time_s": train_time_s,
        "final_train_loss": float(history[-1]["train_loss"] if history else 0.0),
        "checkpoint_path": str(checkpoint),
    }
    return checkpoint, history, metrics


def run_inverse_train(config_path: str | Path) -> Path:
    cfg = load_inverse_run_config(config_path)
    torch = require_torch()
    device_info = resolve_runtime_device(cfg, torch)
    run_dir = make_run_dir(cfg.experiment_id, runs_dir=cfg.runs_dir, run_dir=cfg.run_dir)
    run_start = datetime.now().astimezone()
    run_meta = {
        "script": "phc2d inverse train",
        "config_path": str(cfg.source_path),
        "dataset_path": str(cfg.dataset_path),
        "experiment_id": cfg.experiment_id,
        "validation_boundary": "inverse_generator_train_surrogate_side_no_mpb_meep",
        "pid": os.getpid(),
        "start_timestamp": run_start.isoformat(),
        **collect_device_metadata(device_info, cfg.runtime),
    }
    logger = setup_logging(log_file=run_dir / "run.log", run_meta=run_meta)
    write_resolved_config(run_dir, cfg.to_resolved_yaml())
    ensure_figures_dir(run_dir)
    reset_peak_gpu_memory(device_info.torch_device, torch_module=torch)

    wall_start = time.perf_counter()
    history: list[dict[str, Any]] = []
    seed_rows: list[dict[str, Any]] = []
    checkpoints: list[str] = []
    learning_rates = configured_learning_rates(cfg)
    for learning_rate in learning_rates:
        for seed in cfg.seeds:
            checkpoint, rows, metrics = train_one_generator(
                replace(cfg, seed=int(seed), learning_rate=float(learning_rate), seeds=(int(seed),)),
                seed=int(seed),
                run_dir=run_dir,
                torch=torch,
                device_info=device_info,
            )
            history.extend(rows)
            seed_rows.append(metrics)
            checkpoints.append(str(checkpoint))
    if checkpoints:
        latest_payload = torch.load(checkpoints[0], map_location=device_info.torch_device, weights_only=False)
        torch.save(latest_payload, run_dir / "model.pt")

    train_time_s = float(sum(float(row["train_time_s"]) for row in seed_rows))
    metrics_payload = {
        "status": "ok",
        "stage": "inverse_train",
        "seeds": [int(seed) for seed in cfg.seeds],
        "n_seeds": int(len(cfg.seeds)),
        "learning_rates": [float(item) for item in learning_rates],
        "n_learning_rates": int(len(learning_rates)),
        "train_time_s": train_time_s,
        "wall_time_total_s": float(time.perf_counter() - wall_start),
        "final_train_loss_mean": float(np.mean([float(row["final_train_loss"]) for row in seed_rows]))
        if seed_rows
        else 0.0,
        "checkpoint_paths": checkpoints,
        **device_metadata_with_peak(device_info, torch),
    }
    write_history(run_dir / "history.csv", history)
    write_history(run_dir / "seed_metrics.csv", seed_rows)
    write_metrics(run_dir, metrics_payload)
    write_results(
        run_dir,
        {
            "action": "inverse train",
            "stage": "inverse_train",
            "run_dir": str(run_dir),
            "experiment_id": cfg.experiment_id,
            "dataset_path": str(cfg.dataset_path),
            "checkpoint_paths": checkpoints,
            "learning_rates": [float(item) for item in learning_rates],
            "surrogate_side_no_mpb_meep": True,
        },
    )
    logger.info("Inverse train finished: %s", run_dir)
    run_meta.update(metrics_payload)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    return run_dir

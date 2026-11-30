"""Train inverse generators through frozen surrogate objectives.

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
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.data import load_forward_dataset
from phc2d.inverse.config import (
    GenerativeInverseConfig,
    load_inverse_run_config,
)
from phc2d.inverse.generative.condition_ids import stable_seed
from phc2d.inverse.generative.generator_loading import (
    find_latest_generator_checkpoint,
)
from phc2d.inverse.generative.run_artifacts import (
    finalize_run_meta,
    torch_save_atomic,
    write_history,
)
from phc2d.inverse.generative.surrogate_ranking import (
    build_objective_secondary_surrogate,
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
from phc2d.inverse.objectives.generator_losses import objective_loss_components
from phc2d.inverse.runtime_support import (
    _as_mapping,
    _read_csv_rows,
    learning_rate_label,
    require_torch,
)
from phc2d.inverse.surrogate_runtime import build_surrogate
from phc2d.runs import (
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_metrics,
    write_resolved_config,
    write_results,
)
from phc2d.surrogates import predict_bands_torch
from phc2d.training import (
    ResolvedDeviceInfo,
    collect_device_metadata,
    reset_peak_gpu_memory,
    synchronize_device,
)


def surrogate_predict_for_objective(surrogate: Any, candidates: Any) -> Any:
    predictions = predict_bands_torch(surrogate, candidates)
    if not bool(getattr(predictions, "requires_grad", False)):
        raise ValueError(
            "Objective-driven inverse training requires a differentiable surrogate path. "
            "Use a mock differentiable surrogate for smoke tests or a rho_wedge forward surrogate "
            "that preserves gradients."
        )
    return predictions


def objective_training_candidates(
    net: Any,
    xb: Any,
    yb: Any,
    *,
    objective: Mapping[str, Any],
    seed: int,
    epoch: int,
    batch_start: int,
    torch: Any,
    device: Any,
) -> tuple[Any, Any, Any, int]:
    group_size = max(1, int(objective.get("n_objective_candidates", objective.get("candidate_group_size", 1)) or 1))
    if group_size <= 1 or int(getattr(net, "latent_dim", 0)) <= 0:
        return net.reconstruct(xb, torch), xb, yb, 1

    generator = torch.Generator(device=str(device))
    generator.manual_seed(stable_seed(seed, "objective_train", epoch, batch_start))
    condition = xb.repeat_interleave(group_size, dim=0)
    reference = yb.repeat_interleave(group_size, dim=0)
    noise = torch.randn(
        (int(condition.shape[0]), int(net.latent_dim)),
        generator=generator,
        dtype=xb.dtype,
        device=device,
    )
    if hasattr(net, "module"):
        candidates = net.module(torch.cat([condition, noise], dim=1))
    elif hasattr(net, "_decode"):
        mode_count = max(1, int(getattr(net, "mode_count", 1)))
        per_condition_modes = torch.arange(group_size, device=device, dtype=torch.long) % mode_count
        mode_ids = per_condition_modes.repeat(int(xb.shape[0]))
        candidates = net._decode(condition, noise, mode_ids, torch)
    else:
        return net.reconstruct(xb, torch), xb, yb, 1
    return candidates, condition, reference, group_size


def latent_input_gradient_norm(net: Any, *, torch: Any) -> Any:
    """Return the gradient norm of decoder columns connected to latent noise."""

    latent_dim = max(0, int(getattr(net, "latent_dim", 0)))
    if latent_dim <= 0:
        return torch.zeros((), dtype=torch.float32)
    first_layer = None
    if hasattr(net, "decoder"):
        first_layer = net.decoder[0]
    elif hasattr(net, "module"):
        first_layer = net.module[0]
    gradient = None if first_layer is None else getattr(first_layer.weight, "grad", None)
    if gradient is None:
        parameter = next(iter(net.parameters()))
        return parameter.new_zeros(())
    return torch.linalg.vector_norm(gradient[:, -latent_dim:])


def latest_objective_checkpoint(run_dir: Path, *, suffix: str) -> tuple[Path | None, int]:
    candidates: list[tuple[int, Path]] = []
    prefix = "objective_checkpoint_epoch_"
    marker = f"_{suffix}.pt"
    for path in run_dir.glob(f"{prefix}*{marker}"):
        name = path.name
        try:
            epoch = int(name[len(prefix) : -len(marker)])
        except ValueError:
            continue
        candidates.append((epoch, path))
    if not candidates:
        return None, 0
    epoch, path = max(candidates, key=lambda item: item[0])
    return path, int(epoch)


def train_one_objective_generator(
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
    target_rho = np.asarray(bundle.rho[train_indices], dtype=np.float32).reshape(int(train_indices.size), -1)
    device = device_info.torch_device
    torch.manual_seed(int(seed))
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(int(seed))
    x = torch.as_tensor(condition, dtype=torch.float32, device=device)
    y = torch.as_tensor(target_rho, dtype=torch.float32, device=device)
    net = _make_generator_network(
        cfg,
        condition_dim=int(x.shape[1]),
        candidate_dim=int(y.shape[1]),
        torch=torch,
    ).to(device)

    objective_cfg = _as_mapping(cfg.ranking.get("objective"))
    if not objective_cfg:
        objective_cfg = {
            "surrogate_weight": float(cfg.ranking.get("surrogate_weight", 1.0)),
            "reconstruction_weight": float(cfg.ranking.get("reconstruction_weight", 0.05)),
            "band_start_one_based": float(cfg.ranking.get("band_start_one_based", 2)),
        }
    suffix = (
        f"seed{int(seed)}_{learning_rate_label(cfg.learning_rate)}"
        if bool(objective_cfg.get("checkpoint_name_include_lr", False))
        else seed_lr_suffix(cfg, seed)
    )
    resume_checkpoint, resume_epoch = latest_objective_checkpoint(run_dir, suffix=suffix)
    checkpoint = resume_checkpoint or find_latest_generator_checkpoint(cfg)
    checkpoint_payload = None
    if checkpoint is not None and checkpoint.is_file():
        checkpoint_payload = torch.load(checkpoint, map_location=device, weights_only=False)
        net.load_state_dict(checkpoint_payload["state_dict"])

    surrogate = build_surrogate(
        cfg,
        input_dim=int(y.shape[1]),
        target_shape=(int(x.shape[1]),),
        torch=torch,
        device=device,
    )
    optimizer = make_inverse_optimizer(cfg, net.parameters(), torch=torch)
    if resume_checkpoint is not None and checkpoint_payload is not None:
        optimizer_state = checkpoint_payload.get("optimizer_state_dict")
        if optimizer_state is not None:
            optimizer.load_state_dict(optimizer_state)
    secondary_surrogate = build_objective_secondary_surrogate(
        cfg,
        objective_cfg,
        input_dim=int(y.shape[1]),
        target_shape=(int(x.shape[1]),),
        torch=torch,
        device=device,
    )

    history_path = run_dir / "history.csv"
    history = [
        dict(row)
        for row in _read_csv_rows(history_path)
        if int(row.get("epoch", 0)) <= int(resume_epoch)
    ]
    start = time.perf_counter()
    n = int(x.shape[0])
    batch_size = max(1, int(cfg.train_batch_size))
    for epoch in range(int(resume_epoch), int(cfg.train_epochs)):
        epoch_generator = torch.Generator(device=str(device))
        epoch_generator.manual_seed(stable_seed(seed, "objective_order", epoch))
        order = torch.randperm(n, generator=epoch_generator, device=device)
        rows: list[dict[str, float]] = []
        net.train()
        for batch_start in range(0, n, batch_size):
            idx = order[batch_start : batch_start + batch_size]
            xb = x.index_select(0, idx)
            yb = y.index_select(0, idx)
            optimizer.zero_grad(set_to_none=True)
            candidates, objective_target, objective_reference, group_size = objective_training_candidates(
                net,
                xb,
                yb,
                objective=objective_cfg,
                seed=int(seed),
                epoch=int(epoch),
                batch_start=int(batch_start),
                torch=torch,
                device=device,
            )
            predictions = surrogate_predict_for_objective(surrogate, candidates)
            secondary_predictions = None
            secondary_primary_predictions = None
            if secondary_surrogate is not None:
                cross_per_condition = max(
                    1,
                    min(
                        group_size,
                        int(objective_cfg.get("cross_surrogate_candidates_per_condition", group_size)),
                    ),
                )
                if cross_per_condition == group_size:
                    cross_indices = torch.arange(
                        int(candidates.shape[0]),
                        dtype=torch.long,
                        device=device,
                    )
                else:
                    cross_generator = torch.Generator(device=str(device))
                    cross_generator.manual_seed(
                        stable_seed(seed, "cross_surrogate", epoch, batch_start)
                    )
                    offsets = torch.stack(
                        [
                            torch.randperm(
                                group_size,
                                generator=cross_generator,
                                device=device,
                            )[:cross_per_condition]
                            for _ in range(int(xb.shape[0]))
                        ],
                        dim=0,
                    )
                    bases = (
                        torch.arange(int(xb.shape[0]), device=device, dtype=torch.long)
                        * group_size
                    ).reshape(-1, 1)
                    cross_indices = (bases + offsets).reshape(-1)
                cross_candidates = candidates.index_select(0, cross_indices)
                secondary_primary_predictions = predictions.index_select(0, cross_indices)
                secondary_predictions = surrogate_predict_for_objective(
                    secondary_surrogate,
                    cross_candidates,
                )
            batch_objective_cfg = dict(objective_cfg)
            batch_objective_cfg["candidate_group_size"] = int(group_size)
            loss, components = objective_loss_components(
                predictions=predictions,
                secondary_predictions=secondary_predictions,
                secondary_primary_predictions=secondary_primary_predictions,
                target=objective_target,
                candidates=candidates,
                reconstruction=candidates,
                reference=objective_reference,
                torch=torch,
                n_bands=int(bundle.nb),
                objective=batch_objective_cfg,
            )
            loss.backward()
            components["latent_input_gradient_norm"] = float(
                latent_input_gradient_norm(net, torch=torch).detach().cpu().item()
            )
            mode_count = max(1, int(getattr(net, "mode_count", 1)))
            components["mode_coverage_fraction"] = float(
                min(group_size, mode_count) / mode_count
            )
            optimizer.step()
            rows.append(components)
        epoch_keys = sorted({key for row in rows for key in row})
        epoch_metrics = {key: float(np.mean([row[key] for row in rows])) if rows else 0.0 for key in epoch_keys}
        history.append(
            {
                "stage": "objective_train",
                "seed": int(seed),
                "learning_rate": float(cfg.learning_rate),
                "epoch": int(epoch + 1),
                **epoch_metrics,
            }
        )
        write_history(history_path, history)
        if int(epoch + 1) in set(cfg.checkpoint_epochs):
            torch_save_atomic(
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
                    "optimizer_state_dict": optimizer.state_dict(),
                    "dataset_path": str(cfg.dataset_path),
                    "condition_target": cfg.condition_target,
                    "output_repr": cfg.output_repr,
                    "objective": dict(objective_cfg),
                    "validation_boundary": "inverse_objective_training_surrogate_side_no_mpb_meep",
                    "epoch": int(epoch + 1),
                },
                run_dir / f"objective_checkpoint_epoch_{int(epoch + 1)}_{suffix}.pt",
                torch=torch,
            )
    synchronize_device(device, torch_module=torch)
    train_time_s = float(time.perf_counter() - start)
    out_checkpoint = run_dir / f"objective_model_{suffix}.pt"
    torch_save_atomic(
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
            "objective": dict(objective_cfg),
            "validation_boundary": "inverse_objective_training_surrogate_side_no_mpb_meep",
        },
        out_checkpoint,
        torch=torch,
    )
    metrics = {
        "seed": int(seed),
        "learning_rate": float(cfg.learning_rate),
        "train_time_s": train_time_s,
        "final_objective_total_loss": float(history[-1]["objective_total_loss"] if history else 0.0),
        "final_surrogate_objective_loss": float(history[-1]["surrogate_objective_loss"] if history else 0.0),
        "final_cross_surrogate_disagreement_bands_2_10": float(
            history[-1].get("cross_surrogate_disagreement_bands_2_10", 0.0) if history else 0.0
        ),
        "final_gap_descriptor_error": float(history[-1].get("gap_descriptor_error", 0.0) if history else 0.0),
        "final_diversity_hamming": float(history[-1].get("diversity_hamming", 0.0) if history else 0.0),
        "final_diversity_loss": float(history[-1].get("diversity_loss", 0.0) if history else 0.0),
        "final_binary_diversity_hamming": float(history[-1].get("binary_diversity_hamming", 0.0) if history else 0.0),
        "final_binary_diversity_loss": float(history[-1].get("binary_diversity_loss", 0.0) if history else 0.0),
        "final_latent_response_std": float(history[-1].get("latent_response_std", 0.0) if history else 0.0),
        "final_latent_response_loss": float(history[-1].get("latent_response_loss", 0.0) if history else 0.0),
        "final_latent_input_gradient_norm": float(
            history[-1].get("latent_input_gradient_norm", 0.0) if history else 0.0
        ),
        "final_mode_coverage_fraction": float(
            history[-1].get("mode_coverage_fraction", 0.0) if history else 0.0
        ),
        "final_quality_weighted_collision_loss": float(
            history[-1].get("quality_weighted_collision_loss", 0.0) if history else 0.0
        ),
        "final_nearest_neighbor_hamming_min": float(history[-1].get("nearest_neighbor_hamming_min", 0.0) if history else 0.0),
        "final_nearest_neighbor_hamming_p10": float(history[-1].get("nearest_neighbor_hamming_p10", 0.0) if history else 0.0),
        "final_nearest_neighbor_hamming_mean": float(
            history[-1].get("nearest_neighbor_hamming_mean", 0.0) if history else 0.0
        ),
        "final_reconstruction_loss": float(history[-1]["reconstruction_loss"] if history else 0.0),
        "checkpoint_path": str(out_checkpoint),
        "resumed_from_checkpoint": resume_checkpoint is not None,
        "resumed_checkpoint_epoch": int(resume_epoch),
    }
    return out_checkpoint, history, metrics


def run_inverse_objective_train(config_path: str | Path) -> Path:
    cfg = load_inverse_run_config(config_path)
    torch = require_torch()
    device_info = resolve_runtime_device(cfg, torch)
    run_dir = make_run_dir(cfg.experiment_id, runs_dir=cfg.runs_dir, run_dir=cfg.run_dir)
    run_start = datetime.now().astimezone()
    run_meta = {
        "script": "phc2d inverse objective-train",
        "config_path": str(cfg.source_path),
        "dataset_path": str(cfg.dataset_path),
        "experiment_id": cfg.experiment_id,
        "validation_boundary": "inverse_objective_training_surrogate_side_no_mpb_meep",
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
            checkpoint, rows, metrics = train_one_objective_generator(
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
        "stage": "inverse_objective_train",
        "validation_boundary": "inverse_objective_training_surrogate_side_no_mpb_meep",
        "surrogate_side_no_mpb_meep": True,
        "seeds": [int(seed) for seed in cfg.seeds],
        "n_seeds": int(len(cfg.seeds)),
        "learning_rates": [float(item) for item in learning_rates],
        "n_learning_rates": int(len(learning_rates)),
        "train_time_s": train_time_s,
        "wall_time_total_s": float(time.perf_counter() - wall_start),
        "final_objective_total_loss_mean": float(np.mean([float(row["final_objective_total_loss"]) for row in seed_rows]))
        if seed_rows
        else 0.0,
        "final_surrogate_objective_loss_mean": float(
            np.mean([float(row["final_surrogate_objective_loss"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_cross_surrogate_disagreement_bands_2_10_mean": float(
            np.mean([float(row["final_cross_surrogate_disagreement_bands_2_10"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_gap_descriptor_error_mean": float(
            np.mean([float(row["final_gap_descriptor_error"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_diversity_hamming_mean": float(np.mean([float(row["final_diversity_hamming"]) for row in seed_rows]))
        if seed_rows
        else 0.0,
        "final_diversity_loss_mean": float(np.mean([float(row["final_diversity_loss"]) for row in seed_rows]))
        if seed_rows
        else 0.0,
        "final_binary_diversity_hamming_mean": float(
            np.mean([float(row["final_binary_diversity_hamming"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_binary_diversity_loss_mean": float(
            np.mean([float(row["final_binary_diversity_loss"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_latent_response_std_mean": float(np.mean([float(row["final_latent_response_std"]) for row in seed_rows]))
        if seed_rows
        else 0.0,
        "final_latent_response_loss_mean": float(np.mean([float(row["final_latent_response_loss"]) for row in seed_rows]))
        if seed_rows
        else 0.0,
        "final_latent_input_gradient_norm_mean": float(
            np.mean([float(row["final_latent_input_gradient_norm"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_mode_coverage_fraction_mean": float(
            np.mean([float(row["final_mode_coverage_fraction"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_quality_weighted_collision_loss_mean": float(
            np.mean([float(row["final_quality_weighted_collision_loss"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_nearest_neighbor_hamming_min_mean": float(
            np.mean([float(row["final_nearest_neighbor_hamming_min"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_nearest_neighbor_hamming_p10_mean": float(
            np.mean([float(row["final_nearest_neighbor_hamming_p10"]) for row in seed_rows])
        )
        if seed_rows
        else 0.0,
        "final_nearest_neighbor_hamming_mean_mean": float(
            np.mean([float(row["final_nearest_neighbor_hamming_mean"]) for row in seed_rows])
        )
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
            "action": "inverse objective-train",
            "stage": "inverse_objective_train",
            "run_dir": str(run_dir),
            "experiment_id": cfg.experiment_id,
            "dataset_path": str(cfg.dataset_path),
            "checkpoint_paths": checkpoints,
            "learning_rates": [float(item) for item in learning_rates],
            "surrogate_side_no_mpb_meep": True,
            "mpb_meep_validation": False,
        },
    )
    logger.info("Inverse objective train finished: %s", run_dir)
    run_meta.update(metrics_payload)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    return run_dir

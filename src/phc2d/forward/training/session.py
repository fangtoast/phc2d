"""Prepare full-cell training data, a model, and optional continuation weights."""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.forward.datasets import FullCellH5Dataset, read_full_cell_contract
from phc2d.forward.inference import forward_full_cell_model, full_cell_lane_index
from phc2d.forward.losses.sampled_edges import make_full_cell_loss
from phc2d.models import build_model, get_model_spec
from phc2d.training import DeviceConfig, resolve_device


@dataclass(frozen=True)
class TrainingRun:
    """Resolved experiment and destination for one model and seed."""

    resolved: dict[str, Any]
    model_name: str
    seed: int
    config_file: Path
    admission_probe: bool
    out: Path
    logger: logging.Logger
    wall_start: float


@dataclass(frozen=True)
class PreparedTraining:
    """Model, optimizer and data prepared from a single validated dataset contract."""

    contract: dict[str, Any]
    final_fit: bool
    input_shape: tuple[int, ...]
    model_spec: Any
    model: Any
    device_info: Any
    device: Any
    optimizer: Any
    adaptive: Any
    loss_fn: Any
    warm_start: dict[str, Any] | None
    generator: Any
    train_loader: Any
    val_loader: Any
    mean_t: Any
    std_t: Any
    k_points_t: Any
    lane_index: int | None
    predict_batch: Any
    accumulation: int


@dataclass(frozen=True)
class EpochHistory:
    """Training history and gate outcomes used to select and evaluate checkpoints."""

    history: list[dict[str, Any]]
    best_mre: float
    best_epoch: int
    optimizer_steps: int
    samples_seen: int
    train_time: float
    gate_record: dict[str, Any] | None
    gate_enabled: bool
    epoch100_snapshot: Path | None
    continuation_convergence: dict[str, Any] | None


@dataclass(frozen=True)
class TerminalEvidence:
    """Checkpoint and convergence identities after the last epoch."""

    stop_epoch: int
    stop_snapshot: Path | None
    required_stop_epoch: int | None
    terminal_checkpoint: Path | None
    convergence: dict[str, Any] | None


def prepare_training(run: TrainingRun) -> PreparedTraining:
    """Resolve the frozen dataset, weight initialization and loaders for one run."""
    experiment = run.resolved["experiment"]
    representation = run.resolved["representation"]
    training = run.resolved["training"]
    runtime = run.resolved["runtime"]
    import torch
    from torch.utils.data import DataLoader

    random.seed(run.seed)
    np.random.seed(run.seed)
    torch.manual_seed(run.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(run.seed)
    device_cfg = DeviceConfig.from_mapping(runtime)
    device_info = resolve_device(device_cfg, torch_module=torch)
    device = device_info.torch_device
    contract = read_full_cell_contract(run.resolved)
    target_pair = run.resolved.get("evaluation", {}).get("target_pair")
    if target_pair and target_pair["lower_band"] >= contract["target_shape"][-1]:
        raise ValueError("evaluation.target_pair exceeds the dataset band count")
    final_fit = bool(contract["full_dataset_final_fit"])
    layout = str(representation["layout"])
    model_spec = get_model_spec(run.model_name)
    input_shape = (
        contract["grid_shape"] if layout == "image" else (int(np.prod(contract["grid_shape"])),)
    )
    model_kwargs = dict(run.resolved["model"]["params"])
    if model_spec.accepts_k_points:
        model_kwargs["k_points"] = contract["k_points"]
    model = build_model(
        run.model_name,
        input_shape=input_shape,
        output_shape=contract["target_shape"],
        **model_kwargs,
    ).to(device)
    basis_rank = model_kwargs.get("spectral_basis_rank")
    if basis_rank is not None:
        from phc2d.forward.training.spectral_basis import install_frozen_basis

        if final_fit or run.resolved.get("continuation"):
            raise ValueError("spectral basis training requires an isolated training split")
        install_frozen_basis(model, run.resolved.get("spectral_basis"), contract, basis_rank)
    warm_start: dict[str, Any] | None = None
    if run.resolved.get("continuation"):
        from phc2d.forward.training.warm_start import load_weight_only_warm_start

        source_run = run.resolved["continuation"].get("source_run")
        if not source_run:
            raise ValueError("continuation source_run is required")
        warm_start = load_weight_only_warm_start(
            source_run,
            expected_model=run.model_name,
            expected_seed=run.seed,
            torch_module=torch,
            expected_source_experiment=run.resolved["continuation"].get("source_experiment"),
            source_epoch=int(run.resolved["continuation"].get("source_epoch", 200)),
            checkpoint_role="best_validation"
            if run.resolved.get("adaptive_optimization")
            else "terminal",
        )
        model.load_state_dict(warm_start["terminal_payload"]["state_dict"])
        if run.resolved.get("adaptive_optimization"):
            from phc2d.forward.training.adaptive_checkpoints import verify_warm_start_contract

            verify_warm_start_contract(warm_start, run.resolved, contract, torch)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(training["learning_rate"]),
        weight_decay=float(training.get("weight_decay", 1.0e-5)),
    )
    adaptive = None
    if run.resolved.get("adaptive_optimization"):
        from phc2d.forward.training.adaptive import AdaptiveOptimization

        adaptive = AdaptiveOptimization(
            optimizer, run.resolved["adaptive_optimization"], training["learning_rate"], torch
        )
    dataset_kwargs = {
        "path": contract["path"],
        "grid_field": contract["grid_field"],
        "layout": layout,
        "sampling": representation.get("sampling", "continuous"),
        "threshold": representation.get("threshold"),
        "target_mean": contract["target_mean"],
        "target_std": contract["target_std"],
        "cache_in_memory": bool(runtime.get("cache_in_memory", False)),
    }
    train_dataset = FullCellH5Dataset(indices=contract["selected_train"], **dataset_kwargs)
    val_dataset = FullCellH5Dataset(indices=contract["idx_val"], **dataset_kwargs)
    generator = torch.Generator().manual_seed(run.seed)
    loader_kwargs = {
        "batch_size": int(training.get("micro_batch_size", 64)),
        "num_workers": int(device_info.num_workers),
        "pin_memory": bool(device_info.pin_memory),
    }
    if runtime.get("persistent_workers") and loader_kwargs["num_workers"] > 0:
        loader_kwargs["persistent_workers"] = True
    train_loader = DataLoader(train_dataset, shuffle=True, generator=generator, **loader_kwargs)
    val_loader = DataLoader(val_dataset, shuffle=False, **loader_kwargs)
    mean_t = torch.as_tensor(contract["target_mean"], dtype=torch.float32, device=device)
    std_t = torch.as_tensor(contract["target_std"], dtype=torch.float32, device=device)
    if run.model_name == "hybrid_bloch_pwe_gl_v1":
        model.set_normalization(mean_t, std_t)
    loss_fn = make_full_cell_loss(training.get("loss"), mean=mean_t, std=std_t, torch=torch)
    k_points_t = (
        torch.as_tensor(contract["k_points"], dtype=torch.float32, device=device)
        if model_spec.accepts_k_points and contract["k_points"] is not None
        else None
    )
    lane_index = (
        full_cell_lane_index(experiment.get("lane")) if model_spec.accepts_lane_id else None
    )
    predict_batch = partial(
        forward_full_cell_model,
        model_spec=model_spec,
        k_points=k_points_t,
        lane_index=lane_index,
        torch=torch,
    )
    accumulation = int(training.get("effective_batch_size", 64)) // int(
        training.get("micro_batch_size", 64)
    )
    if accumulation < 1 or int(training.get("effective_batch_size", 64)) % int(
        training.get("micro_batch_size", 64)
    ):
        raise ValueError("effective_batch_size must be an integer multiple of micro_batch_size")
    return PreparedTraining(
        contract=contract,
        final_fit=final_fit,
        input_shape=input_shape,
        model_spec=model_spec,
        model=model,
        device_info=device_info,
        device=device,
        optimizer=optimizer,
        adaptive=adaptive,
        loss_fn=loss_fn,
        warm_start=warm_start,
        generator=generator,
        train_loader=train_loader,
        val_loader=val_loader,
        mean_t=mean_t,
        std_t=std_t,
        k_points_t=k_points_t,
        lane_index=lane_index,
        predict_batch=predict_batch,
        accumulation=accumulation,
    )

"""Formal full-cell Full-Wh forward training on lazy HDF5 datasets.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import subprocess
import time
from functools import partial
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.checkpoints import read_full_cell_weights
# Compatibility names for historical full_cell callers.
from phc2d.forward.datasets import (
    FullCellH5Dataset as _FullCellH5Dataset,
    read_full_cell_contract as _read_contract,
    select_full_cell_train_indices as _nested_train_indices,
    split_index_hash as _sha256_array,  # noqa: F401 - historical import path
)
from phc2d.forward.inference import (
    evaluate_full_cell_model as _evaluate,
    forward_full_cell_model as _forward_model,
    full_cell_lane_index as _lane_index,
)
from phc2d.forward.full_cell_training import (
    epoch_100_continue_decision as _epoch_100_continue_decision,
    terminal_convergence_record as _convergence_record,
    train_full_cell_epoch,
)
from phc2d.forward.full_cell_training_contracts import (
    resolve_full_cell_training_config as _validate_and_resolve,
)

from phc2d.models import build_model, describe_model_identity, get_model_spec
from phc2d.runs import (
    RUN_LOG_NAME,
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    validate_run_artifacts,
    write_metrics,
    write_resolved_config,
    write_results,
    write_run_meta,
)
from phc2d.training import DeviceConfig, resolve_device


def _sha256_file(path: Path) -> str:
    return file_sha256(path)


def _sha256_checkpoint(path: Path) -> str:
    return _sha256_file(path)


def _write_history(path: Path, rows: list[Mapping[str, Any]]) -> None:
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(str(key))
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def _load_yaml(path: Path) -> dict[str, Any]:
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(payload, Mapping):
        raise TypeError("Full-cell forward config must be a mapping")
    return dict(payload)


def _git_commit() -> str | None:
    deployed = os.environ.get("PHC2D_DEPLOYED_GIT_COMMIT")
    if deployed:
        return deployed.strip()
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


def _plot_history(
    run_dir: Path,
    history: list[Mapping[str, Any]],
    *,
    monitor_label: str = "validation",
) -> None:
    import matplotlib.pyplot as plt

    epochs = [int(row["epoch"]) for row in history]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(epochs, [float(row["train_loss"]) for row in history], label="train normalized MSE")
    axes[0].plot(
        epochs,
        [float(row["val_loss"]) for row in history],
        label=f"{monitor_label} normalized MSE",
    )
    axes[0].set_yscale("log")
    axes[0].set_xlabel("epoch")
    axes[0].legend()
    axes[1].plot(epochs, [float(row["val_bands_2_10_mre_pct"]) for row in history])
    axes[1].set_xlabel("epoch")
    axes[1].set_ylabel(f"{monitor_label} bands 2-10 MRE (%)")
    fig.tight_layout()
    for suffix in ("png", "pdf"):
        fig.savefig(run_dir / "figures" / f"training_curve.{suffix}", dpi=180)
    plt.close(fig)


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
        raw_config.setdefault("continuation", {})["source_run"] = str(Path(warm_start_run).resolve())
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
    representation = dict(resolved["representation"])
    training = dict(resolved["training"])
    runtime = dict(resolved["runtime"])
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
            "validation_boundary": "12_job_admission_probe" if admission_probe else "formal_full_cell_forward_training",
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
        },
    )
    write_resolved_config(out, yaml.safe_dump(resolved, sort_keys=False, allow_unicode=True))
    ensure_figures_dir(out)
    wall_start = time.perf_counter()

    import torch
    from torch.utils.data import DataLoader

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    device_cfg = DeviceConfig.from_mapping(runtime)
    device_info = resolve_device(device_cfg, torch_module=torch)
    device = device_info.torch_device
    contract = _read_contract(resolved)
    final_fit = bool(contract["full_dataset_final_fit"])
    layout = str(representation["layout"])
    model_spec = get_model_spec(model_name)
    input_shape = contract["grid_shape"] if layout == "image" else (int(np.prod(contract["grid_shape"])),)
    model_kwargs = dict(resolved["model"]["params"])
    if model_spec.accepts_k_points:
        model_kwargs["k_points"] = contract["k_points"]
    model = build_model(
        model_name,
        input_shape=input_shape,
        output_shape=contract["target_shape"],
        **model_kwargs,
    ).to(device)
    warm_start: dict[str, Any] | None = None
    if resolved.get("continuation"):
        from phc2d.forward.full_cell_warm_start import (
            load_weight_only_warm_start,
            public_warm_start_metadata,
        )

        source_run = resolved["continuation"].get("source_run")
        if not source_run:
            raise ValueError("continuation source_run is required")
        warm_start = load_weight_only_warm_start(
            source_run,
            expected_model=model_name,
            expected_seed=seed,
            torch_module=torch,
            expected_source_experiment=resolved["continuation"].get("source_experiment"),
            source_epoch=int(resolved["continuation"].get("source_epoch", 200)),
            checkpoint_role="best_validation" if resolved.get("adaptive_optimization") else "terminal",
        )
        model.load_state_dict(warm_start["terminal_payload"]["state_dict"])
        if resolved.get("adaptive_optimization"):
            from phc2d.forward.adaptive_training_evidence import verify_warm_start_contract
            verify_warm_start_contract(warm_start, resolved, contract, torch)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(training["learning_rate"]),
        weight_decay=float(training.get("weight_decay", 1.0e-5)),
    )
    adaptive = None
    if resolved.get("adaptive_optimization"):
        from phc2d.forward.adaptive_convergence import AdaptiveOptimization
        adaptive = AdaptiveOptimization(optimizer, resolved["adaptive_optimization"], training["learning_rate"], torch)
    loss_fn = torch.nn.MSELoss()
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
    train_dataset = _FullCellH5Dataset(indices=contract["selected_train"], **dataset_kwargs)
    val_dataset = _FullCellH5Dataset(indices=contract["idx_val"], **dataset_kwargs)
    generator = torch.Generator().manual_seed(seed)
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
    k_points_t = (
        torch.as_tensor(contract["k_points"], dtype=torch.float32, device=device)
        if model_spec.accepts_k_points and contract["k_points"] is not None
        else None
    )
    lane_index = _lane_index(experiment.get("lane")) if model_spec.accepts_lane_id else None
    predict_batch = partial(
        _forward_model, model_spec=model_spec, k_points=k_points_t, lane_index=lane_index, torch=torch
    )
    accumulation = int(training.get("effective_batch_size", 64)) // int(training.get("micro_batch_size", 64))
    if accumulation < 1 or int(training.get("effective_batch_size", 64)) % int(training.get("micro_batch_size", 64)):
        raise ValueError("effective_batch_size must be an integer multiple of micro_batch_size")

    history: list[dict[str, Any]] = [] if warm_start is None else list(warm_start["source_history"])
    best_mre = float("inf") if warm_start is None else min(float(row["val_bands_2_10_mre_pct"]) for row in history)
    best_epoch = 0 if warm_start is None else int(warm_start["source_result"]["best_epoch"])
    stale_epochs = 0
    train_start = time.perf_counter()
    max_batches = training.get("max_train_batches")
    optimizer_steps = 0 if warm_start is None else int(history[-1]["optimizer_steps"])
    samples_seen = 0 if warm_start is None else int(history[-1]["samples_seen"])
    wall_time_offset = 0.0 if warm_start is None else float(history[-1]["wall_time_s"])
    continuation_convergence: dict[str, Any] | None = None
    if warm_start is not None:
        from phc2d.forward.full_cell_warm_start import seed_derivative_best_checkpoint

        seed_derivative_best_checkpoint(warm_start, out)
    gate_enabled = bool(training.get("epoch_100_continue_gate", False)) and not admission_probe
    gate_record: dict[str, Any] | None = None
    epoch100_snapshot: Path | None = None
    start_epoch = 1 if warm_start is None else int(warm_start["source_epoch"]) + 1
    for epoch in range(start_epoch, int(training["max_epochs"]) + 1):
        if adaptive is not None:
            if epoch == int(resolved["adaptive_optimization"]["start_epoch"]) + 1:
                from phc2d.forward.adaptive_training_evidence import initialize_adaptive_phase
                initialize_adaptive_phase(model, optimizer, generator, out, seed, torch)
            adaptive.before_epoch(epoch)
        epoch_start = time.perf_counter()
        trained = train_full_cell_epoch(
            model,
            train_loader,
            optimizer,
            predict_batch=predict_batch,
            loss_fn=loss_fn,
            device=device,
            torch=torch,
            epoch=epoch,
            accumulation=accumulation,
            require_finite_gradients=bool(training.get("require_finite_gradients", admission_probe)),
            max_batches=max_batches,
        )
        optimizer_steps += trained.optimizer_steps
        samples_seen += trained.samples_seen
        val = _evaluate(
            model,
            val_loader,
            device=device,
            mean=mean_t,
            std=std_t,
            model_spec=model_spec,
            k_points=k_points_t,
            lane_index=lane_index,
            torch=torch,
        )
        row = {
            "epoch": epoch,
            "train_loss": trained.mean_loss,
            "val_loss": val["normalized_mse"],
            "val_band1_mre_pct": val["band1_mre_pct"],
            "val_bands_2_10_mre_pct": val["bands_2_10_mre_pct"],
            "val_bands_1_10_mre_pct": val["bands_1_10_mre_pct"],
            "learning_rate": float(optimizer.param_groups[0]["lr"]),
            "epoch_time_s": time.perf_counter() - epoch_start,
            "wall_time_s": wall_time_offset + time.perf_counter() - wall_start,
            "optimizer_steps": optimizer_steps,
            "samples_seen": samples_seen,
        }
        history.append(row)
        logger.info(
            "epoch=%d train_loss=%.6g val_mre=%.6g%% epoch_time_s=%.3f",
            epoch,
            row["train_loss"],
            row["val_bands_2_10_mre_pct"],
            row["epoch_time_s"],
        )
        improved = float(val["bands_2_10_mre_pct"]) < best_mre
        if improved:
            best_mre = float(val["bands_2_10_mre_pct"])
            best_epoch = epoch
            stale_epochs = 0
        else:
            stale_epochs += 1
        write_checkpoint = (not final_fit and improved) or (
            final_fit and epoch == int(training["max_epochs"])
        )
        if write_checkpoint:
            checkpoint_tmp = out / "model.pt.tmp"
            torch.save(
                {
                    "state_dict": model.state_dict(),
                    "model_name": model_name,
                    "model_params": dict(resolved["model"]["params"]),
                    "model_identity": describe_model_identity(
                        model, model_name, model_spec, model_kwargs=resolved["model"]["params"]
                    ),
                    "input_shape": input_shape,
                    "output_shape": contract["target_shape"],
                    "k_points": (
                        torch.as_tensor(contract["k_points"], dtype=torch.float32)
                        if contract["k_points"] is not None
                        else None
                    ),
                    "k_points_sha256": contract["k_points_sha256"],
                    "lane_index": lane_index,
                    "target_mean": torch.as_tensor(contract["target_mean"], dtype=torch.float32),
                    "target_std": torch.as_tensor(contract["target_std"], dtype=torch.float32),
                    "epoch": epoch,
                    "selection_split": "none_final_fit" if final_fit else "validation",
                    "validation_bands_2_10_mre_pct": None if final_fit else best_mre,
                    "training_overlap_monitor_bands_2_10_mre_pct": (
                        float(val["bands_2_10_mre_pct"]) if final_fit else None
                    ),
                    "resolved_config": resolved,
                    "warm_start": None if warm_start is None else {
                        key: value for key, value in warm_start.items()
                        if key not in {"source_history", "source_result", "terminal_payload"}
                    },
                },
                checkpoint_tmp,
            )
            os.replace(checkpoint_tmp, out / "model.pt")
        _write_history(out / "history.csv", history)
        if adaptive is not None:
            stop_adaptive = adaptive.after_epoch(history)
            if epoch % 20 == 0 or stop_adaptive or epoch == int(training["max_epochs"]) or admission_probe:
                adaptive.save(out / "training_state.pt", model, generator, history, resolved)
            if stop_adaptive and not admission_probe:
                break
        if adaptive is None and warm_start is not None and epoch % int(resolved["continuation"]["check_interval"]) == 0:
            from phc2d.forward.full_cell_warm_start import rolling_convergence_record

            continuation_convergence = rolling_convergence_record(
                history,
                end_epoch=epoch,
                metric="val_bands_2_10_mre_pct",
                threshold=float(resolved["continuation"]["relative_threshold"]),
            )
            logger.info(
                "continuation convergence epoch=%d relative_change=%.8f passed=%s",
                epoch,
                continuation_convergence["relative_change"],
                continuation_convergence["passed"],
            )
            if bool(continuation_convergence["passed"]) and bool(
                resolved["continuation"].get("stop_when_converged", True)
            ):
                break
        if gate_enabled and epoch == 100:
            gate_record = _epoch_100_continue_decision(
                history,
                threshold=float(training.get("continue_gate_min_relative_improvement", 0.005)),
            )
            epoch100_snapshot = out / "epoch100.pt"
            torch.save(
                {
                    "state_dict": model.state_dict(),
                    "epoch": 100,
                    "checkpoint_role": "epoch_100_gate_snapshot",
                    "gate_record": gate_record,
                },
                epoch100_snapshot,
            )
            logger.info(
                "epoch-100 gate relative_improvement=%.8f threshold=%.8f decision=%s",
                gate_record["relative_improvement"],
                gate_record["threshold"],
                gate_record["decision"],
            )
            if gate_record["decision"] == "stop_at_100":
                break
            stale_epochs = 0
        patience = int(training.get("early_stopping_patience", 15))
        patience_active = not gate_enabled or (epoch > 100 and gate_record is not None)
        if not final_fit and not admission_probe and patience_active and patience > 0 and stale_epochs >= patience:
            logger.info("early stopping at epoch=%d best_epoch=%d", epoch, best_epoch)
            break

    train_time = time.perf_counter() - train_start
    stop_epoch = int(history[-1]["epoch"])
    stop_snapshot = epoch100_snapshot
    if gate_enabled and stop_epoch > 100:
        stop_snapshot = out / "continuation_stop.pt"
        torch.save(
            {
                "state_dict": model.state_dict(),
                "epoch": stop_epoch,
                "checkpoint_role": "post_gate_actual_stop_snapshot",
                "gate_record": gate_record,
            },
            stop_snapshot,
        )
    required_stop_epoch = training.get("required_stop_epoch")
    convergence: dict[str, Any] | None = None
    terminal_checkpoint: Path | None = None
    if adaptive is not None and not admission_probe:
        from phc2d.forward.adaptive_training_evidence import save_adaptive_terminal
        convergence = dict(adaptive.record, budget_exhausted=stop_epoch >= int(training["max_epochs"]) and not adaptive.record["passed"])
        terminal_checkpoint = save_adaptive_terminal(out, model, resolved, contract, stop_epoch, convergence, torch)
    elif required_stop_epoch is not None and not admission_probe:
        required_stop_epoch = int(required_stop_epoch)
        if stop_epoch != required_stop_epoch:
            raise RuntimeError(f"required terminal epoch {required_stop_epoch}, observed {stop_epoch}")
        convergence_window = tuple(int(value) for value in training.get("convergence_window", [181, 200]))
        expected_window = (281, 300) if required_stop_epoch == 300 else (181, 200)
        if convergence_window != expected_window:
            raise ValueError(f"terminal convergence_window must be {list(expected_window)}")
        convergence = _convergence_record(
            history,
            metric=("val_bands_2_10_mre_pct" if str(training.get("convergence_metric")) == "validation_bands_2_10_mre" else str(training.get("convergence_metric", "val_bands_2_10_mre_pct"))),
            first_window=(expected_window[0], expected_window[0] + 9),
            second_window=(expected_window[0] + 10, expected_window[1]),
            threshold=float(training.get("convergence_relative_threshold", 0.005)),
        )
        convergence["contract_metric"] = str(training.get("convergence_metric", "validation_bands_2_10_mre"))
        terminal_checkpoint = out / f"epoch{required_stop_epoch}.pt"
        terminal_tmp = terminal_checkpoint.with_suffix(terminal_checkpoint.suffix + ".tmp")
        torch.save(
            {
                "state_dict": model.state_dict(),
                "model_name": model_name,
                "model_params": dict(resolved["model"]["params"]),
                "model_identity": describe_model_identity(
                    model, model_name, model_spec, model_kwargs=resolved["model"]["params"]
                ),
                "input_shape": input_shape,
                "output_shape": contract["target_shape"],
                "k_points": torch.as_tensor(contract["k_points"], dtype=torch.float32) if contract["k_points"] is not None else None,
                "k_points_sha256": contract["k_points_sha256"],
                "lane_index": lane_index,
                "target_mean": torch.as_tensor(contract["target_mean"], dtype=torch.float32),
                "target_std": torch.as_tensor(contract["target_std"], dtype=torch.float32),
                "epoch": required_stop_epoch,
                "checkpoint_role": "terminal_epoch",
                "selection_split": "terminal_training_state",
                "convergence": convergence,
                "resolved_config": resolved,
            },
            terminal_tmp,
        )
        os.replace(terminal_tmp, terminal_checkpoint)
    elif warm_start is not None and not admission_probe:
        convergence = continuation_convergence
        if convergence is None:
            raise RuntimeError("continuation ended without a convergence checkpoint")
        terminal_checkpoint = out / f"epoch{stop_epoch}.pt"
        terminal_tmp = terminal_checkpoint.with_suffix(terminal_checkpoint.suffix + ".tmp")
        torch.save(
            {
                "state_dict": model.state_dict(),
                "model_name": model_name,
                "model_params": dict(resolved["model"]["params"]),
                "model_identity": describe_model_identity(model, model_name, model_spec, model_kwargs=resolved["model"]["params"]),
                "input_shape": input_shape,
                "output_shape": contract["target_shape"],
                "k_points": torch.as_tensor(contract["k_points"], dtype=torch.float32) if contract["k_points"] is not None else None,
                "k_points_sha256": contract["k_points_sha256"],
                "lane_index": lane_index,
                "target_mean": torch.as_tensor(contract["target_mean"], dtype=torch.float32),
                "target_std": torch.as_tensor(contract["target_std"], dtype=torch.float32),
                "epoch": stop_epoch,
                "checkpoint_role": "continuation_terminal_epoch",
                "selection_split": "terminal_training_state",
                "convergence": convergence,
                "warm_start": public_warm_start_metadata(warm_start),
                "resolved_config": resolved,
            },
            terminal_tmp,
        )
        os.replace(terminal_tmp, terminal_checkpoint)
    checkpoint = out / "model.pt"
    if not checkpoint.is_file():
        role = "final-epoch final-fit" if final_fit else "best-validation"
        raise RuntimeError(f"{role} checkpoint was not written")
    checkpoint_payload = read_full_cell_weights(checkpoint, device=device, torch=torch)
    model.load_state_dict(checkpoint_payload["state_dict"])
    final_val = _evaluate(
        model,
        val_loader,
        device=device,
        mean=mean_t,
        std=std_t,
        model_spec=model_spec,
        k_points=k_points_t,
        lane_index=lane_index,
        torch=torch,
    )
    peak_mb = float(torch.cuda.max_memory_allocated(device) / (1024**2)) if device_info.is_cuda else 0.0
    checkpoint_epoch = int(checkpoint_payload["epoch"])
    metrics = {
        **final_val,
        "best_validation_bands_2_10_mre_pct": None if final_fit else best_mre,
        "best_training_overlap_monitor_mre_pct": best_mre if final_fit else None,
        "monitor_is_unbiased_validation": not final_fit,
        "best_epoch": checkpoint_epoch if final_fit else best_epoch,
        "best_monitor_epoch": best_epoch,
        "checkpoint_epoch": checkpoint_epoch,
        "stop_epoch": stop_epoch,
        "epoch_100_continue_gate": gate_record,
        "train_time_s": train_time,
        "wall_time_total_s": time.perf_counter() - wall_start,
        "inference_time_per_sample_ms": 1000.0 * final_val["eval_time_s"] / max(len(val_dataset), 1),
        "throughput_samples_per_s": len(val_dataset) / max(final_val["eval_time_s"], 1.0e-12),
        "peak_gpu_memory_mb": peak_mb,
        "parameter_count": int(sum(parameter.numel() for parameter in model.parameters())),
        "n_train": len(train_dataset),
        "n_val": len(val_dataset),
        "effective_batch_size": int(training.get("effective_batch_size", 64)),
        "micro_batch_size": int(training.get("micro_batch_size", 64)),
        "optimizer_steps": optimizer_steps,
        "samples_seen": samples_seen,
        "train_subset_hash": contract["train_subset_hash"],
        "model_identity": describe_model_identity(
            model, model_name, model_spec, model_kwargs=resolved["model"]["params"]
        ),
        "convergence": convergence,
        "required_stop_epoch": required_stop_epoch,
        "terminal_checkpoint_path": str(terminal_checkpoint) if terminal_checkpoint else None,
        "terminal_checkpoint_sha256": _sha256_checkpoint(terminal_checkpoint) if terminal_checkpoint else None,
        "history_epoch_count": len(history),
        "warm_start": None if warm_start is None else public_warm_start_metadata(warm_start),
    }
    _plot_history(
        out,
        history,
        monitor_label="training-overlap monitor" if final_fit else "validation",
    )
    write_metrics(out, metrics)
    (out / "model_summary.json").write_text(
        json.dumps(
            {
                "model": model_name,
                "parameter_count": metrics["parameter_count"],
                "input_shape": list(input_shape),
                "output_shape": list(contract["target_shape"]),
                "best_validation_checkpoint": str(checkpoint),
                "best_validation_checkpoint_sha256": _sha256_checkpoint(checkpoint),
                "terminal_checkpoint": str(terminal_checkpoint) if terminal_checkpoint else None,
                "terminal_checkpoint_sha256": _sha256_checkpoint(terminal_checkpoint) if terminal_checkpoint else None,
                "model_identity": metrics["model_identity"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    status = (
        "full_cell_forward_admission_probe_pass"
        if admission_probe
        else "continuation_training_success"
        if warm_start is not None
        else "formal_training_success"
    )
    if not admission_probe and convergence is not None and not bool(convergence["passed"]):
        status = "training_complete_convergence_not_met"
    write_results(
        out,
        {
            "status": status,
            "formal_training_started": not admission_probe,
            "mpb_meep_used": False,
            "selection_split": "none_final_fit" if final_fit else "validation",
            "checkpoint_role": "final_epoch_final_fit" if final_fit else "best_validation",
            "validation_overlap": final_fit,
            "validation_metrics_admissible": not final_fit,
            "test_executed": False,
            "model": model_name,
            "model_identity": metrics["model_identity"],
            "seed": int(seed),
            "lane": experiment.get("lane"),
            "representation": representation,
            "train_size": len(train_dataset),
            "max_epochs": int(training["max_epochs"]),
            "train_subset_hash": contract["train_subset_hash"],
            "best_epoch": checkpoint_epoch if final_fit else best_epoch,
            "stop_epoch": stop_epoch,
            "best_monitor_epoch": best_epoch,
            "checkpoint_path": str(checkpoint),
            "checkpoint_sha256": _sha256_checkpoint(checkpoint),
            "terminal_checkpoint_path": str(terminal_checkpoint) if terminal_checkpoint else None,
            "terminal_checkpoint_sha256": _sha256_checkpoint(terminal_checkpoint) if terminal_checkpoint else None,
            "required_stop_epoch": required_stop_epoch,
            "convergence": convergence,
            "history_epoch_count": len(history),
            "warm_start": None if warm_start is None else public_warm_start_metadata(warm_start),
            "epoch_100_continue_gate": gate_record,
            "epoch_100_checkpoint_path": str(epoch100_snapshot) if epoch100_snapshot else None,
            "epoch_100_checkpoint_sha256": _sha256_checkpoint(epoch100_snapshot) if epoch100_snapshot else None,
            "actual_stop_checkpoint_path": str(stop_snapshot) if stop_snapshot else None,
            "actual_stop_checkpoint_sha256": _sha256_checkpoint(stop_snapshot) if stop_snapshot else None,
            "next_gate": (
                "wave_admission_decision"
                if admission_probe
                else "adaptive_training_evidence_audit"
                if adaptive is not None
                else "continuation_checkpoint_freeze"
                if warm_start is not None
                else "12_job_final_fit_aggregation"
                if final_fit
                else "12_job_wave_aggregation"
            ),
        },
    )
    write_run_meta(
        out,
        {
            "script": "python -m phc2d.forward.full_cell",
            "config_path": str(config_file),
            "deployed_git_commit": _git_commit(),
            "dataset_path": str(contract["path"]),
            "dataset_sha256": contract["dataset_sha256"],
            "idx_train_hash": contract["idx_train_hash"],
            "train_subset_hash": contract["train_subset_hash"],
            "train_subset_salt": contract["train_subset_salt"],
            "idx_val_hash": contract["idx_val_hash"],
            "idx_test_hash": contract["idx_test_hash"],
            "k_points_sha256": contract["k_points_sha256"],
            "full_dataset_final_fit": final_fit,
            "validation_overlap_count": contract["validation_overlap_count"],
            "test_overlap_count": contract["test_overlap_count"],
            "schema_version": contract["schema_version"],
            "model": model_name,
            "seed": int(seed),
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
            **device_info.metadata(peak_gpu_memory_mb=peak_mb),
        },
    )
    missing = validate_run_artifacts(out)
    if missing:
        raise RuntimeError(f"incomplete run artifact contract: {missing}")
    logger.info("terminal_status=%s run_dir=%s", status, out)
    return out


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


__all__ = ["_epoch_100_continue_decision", "_nested_train_indices", "run_full_cell_forward"]

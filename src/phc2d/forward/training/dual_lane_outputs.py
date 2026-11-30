"""Finalize dual-lane checkpoints and publish terminal validation evidence.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import csv
import json
import os
import time
from pathlib import Path
from typing import (
    Any,
    Mapping,
    Sequence,
)

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256 as _sha256_checkpoint
from phc2d.forward.checkpoints import read_full_cell_weights
from phc2d.forward.evaluation.frequency_weighted import evaluate_frequency_weighted_predictions
from phc2d.forward.inference import evaluate_full_cell_model
from phc2d.forward.losses.frequency_weighted import FrequencyWeightedLossConfig
from phc2d.forward.training.dual_lane_contracts import (
    LANES,
    dual_lane_convergence_record,
)
from phc2d.forward.training.dual_lane_epochs import (
    DualLaneTrainingContext,
    gap_evaluation_kwargs,
)
from phc2d.forward.training.history import (
    git_commit,
    plot_history,
)
from phc2d.models import describe_model_identity
from phc2d.runs import (
    validate_run_artifacts,
    write_metrics,
    write_results,
    write_run_meta,
)


def write_terminal_checkpoint(
    context: DualLaneTrainingContext,
    outcome: Mapping[str, Any],
) -> tuple[dict[str, Any] | None, int | None, Path | None]:
    """Write the fixed-stop or continuation terminal checkpoint."""

    resolved = context.resolved
    stop_epoch = int(outcome["stop_epoch"])
    required_stop_epoch = resolved["training"].get("required_stop_epoch")
    convergence: dict[str, Any] | None = None
    terminal_checkpoint: Path | None = None
    if required_stop_epoch is not None and not context.admission_probe:
        required_stop_epoch = int(required_stop_epoch)
        if stop_epoch != required_stop_epoch:
            raise RuntimeError(f"required terminal epoch {required_stop_epoch}, observed {stop_epoch}")
        convergence_window = tuple(int(value) for value in resolved["training"].get("convergence_window", [181, 200]))
        if convergence_window != (181, 200):
            raise ValueError("EXP-FWD-008 convergence_window must be [181, 200]")
        convergence = dual_lane_convergence_record(
            outcome["history"],
            threshold=float(resolved["training"].get("convergence_relative_threshold", 0.005)),
            contract_metric=str(resolved["training"].get("convergence_metric", "validation_bands_2_10_mre")),
        )
        checkpoint_role = "terminal_epoch"
    elif context.warm_start is not None and not context.admission_probe:
        convergence = outcome["continuation_convergence"]
        if convergence is None:
            raise RuntimeError("dual-lane continuation ended without a convergence checkpoint")
        required_stop_epoch = None
        checkpoint_role = "continuation_terminal_epoch"
    else:
        return convergence, required_stop_epoch, terminal_checkpoint
    terminal_checkpoint = context.out / f"epoch{stop_epoch}.pt"
    terminal_tmp = terminal_checkpoint.with_suffix(terminal_checkpoint.suffix + ".tmp")
    warm_start_public = None
    if context.warm_start is not None:
        from phc2d.forward.training.warm_start import public_warm_start_metadata

        warm_start_public = public_warm_start_metadata(context.warm_start)
    context.torch.save(
        {
            "state_dict": context.model.state_dict(),
            "model_name": context.spec.name,
            "model_params": dict(resolved["model"]["params"]),
            "model_identity": describe_model_identity(context.model, context.spec.name, context.spec, model_kwargs=resolved["model"]["params"]),
            "input_shape": context.reference["grid_shape"],
            "output_shape": context.reference["target_shape"],
            "k_points": context.torch.as_tensor(context.reference["k_points"], dtype=context.torch.float32),
            "k_points_sha256": context.reference["k_points_sha256"],
            "lane_mapping": {"binary": 0, "graded": 1},
            "target_normalizers": {lane: {"mean": context.torch.as_tensor(context.contracts[lane]["target_mean"]), "std": context.torch.as_tensor(context.contracts[lane]["target_std"])} for lane in LANES},
            "epoch": stop_epoch,
            "checkpoint_role": checkpoint_role,
            "selection_split": "terminal_training_state",
            "convergence": convergence,
            "warm_start": warm_start_public,
            "resolved_config": resolved,
        },
        terminal_tmp,
    )
    os.replace(terminal_tmp, terminal_checkpoint)
    return convergence, required_stop_epoch, terminal_checkpoint


def write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    """Write stable CSV evidence without introducing a report-only dependency."""

    fields: list[str] = []
    for row in rows:
        for field in row:
            if field not in fields:
                fields.append(str(field))
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_frequency_validation_artifacts(context: DualLaneTrainingContext) -> dict[str, Any]:
    """Evaluate validation only and emit the EXP-FWD-018 diagnostic artifact set."""

    if context.frequency_config is None:
        return {}
    if context.val_frequency_centers is None:
        raise RuntimeError("frequency-weighted validation centers are unavailable")
    all_band: list[dict[str, Any]] = []
    all_k: list[dict[str, Any]] = []
    all_pairs: list[dict[str, Any]] = []
    lane_metrics: dict[str, Any] = {}
    context.model.eval()
    for lane_index, lane in enumerate(LANES):
        predictions: list[np.ndarray] = []
        targets: list[np.ndarray] = []
        with context.torch.no_grad():
            for inputs, normalized_target in context.val_loaders[lane]:
                inputs = inputs.to(context.device, non_blocking=True)
                normalized_target = normalized_target.to(context.device, non_blocking=True)
                lane_id = context.torch.full((inputs.shape[0],), lane_index, dtype=context.torch.long, device=context.device)
                prediction = context.model(inputs, k_points=context.k_points, lane_id=lane_id)
                predictions.append((prediction * context.stds[lane] + context.means[lane]).detach().cpu().numpy())
                targets.append((normalized_target * context.stds[lane] + context.means[lane]).detach().cpu().numpy())
        prediction_array = np.concatenate(predictions)
        target_array = np.concatenate(targets)
        center_array = context.val_frequency_centers[lane].detach().cpu().numpy()
        metrics, per_band, per_k, pair_rows = evaluate_frequency_weighted_predictions(
            prediction_array, target_array,
            frequency_center=center_array,
            target_std=context.stds[lane].detach().cpu().numpy(), config=context.frequency_config,
        )
        np.savez_compressed(
            context.out / f"validation_predictions_{lane}.npz",
            prediction_Wh=prediction_array, target_Wh=target_array, frequency_center=center_array,
            target_std=context.stds[lane].detach().cpu().numpy(),
        )
        lane_metrics[lane] = metrics
        all_band.extend({"lane": lane, **row} for row in per_band)
        all_k.extend({"lane": lane, **row} for row in per_k)
        all_pairs.extend({"lane": lane, **row} for row in pair_rows)
    write_csv(context.out / "per_band_metrics.csv", all_band)
    write_csv(context.out / "per_k_metrics.csv", all_k)
    write_csv(context.out / "frequency_pair_diagnostics.csv", all_pairs)
    (context.out / "window_metrics.json").write_text(json.dumps(lane_metrics, indent=2) + "\n", encoding="utf-8")
    (context.out / "weight_statistics.json").write_text(
        json.dumps({lane: metrics["weight_statistics"] for lane, metrics in lane_metrics.items()}, indent=2) + "\n", encoding="utf-8"
    )
    import matplotlib.pyplot as plt

    figure, axis = plt.subplots(figsize=(7, 4))
    for lane in LANES:
        axis.plot([row["band_one_based"] for row in all_band if row["lane"] == lane],
                  [row["mre_pct"] for row in all_band if row["lane"] == lane], marker="o", label=lane)
    axis.set_xlabel("band")
    axis.set_ylabel("validation MRE (%)")
    axis.set_title("frequency-weighted validation spectrum")
    axis.legend()
    figure.tight_layout()
    for suffix in ("png", "pdf"):
        figure.savefig(context.out / "figures" / f"frequency_window_validation.{suffix}", dpi=180)
    plt.close(figure)
    return lane_metrics


def finalize_dual_lane_run(
    context: DualLaneTrainingContext,
    outcome: Mapping[str, Any],
) -> Path:
    """Evaluate the best checkpoint and write the standard run contract."""

    convergence, required_stop_epoch, terminal_checkpoint = write_terminal_checkpoint(context, outcome)
    checkpoint = context.out / "model.pt"
    if not checkpoint.is_file():
        raise RuntimeError("best-validation dual-lane checkpoint was not written")
    checkpoint_payload = read_full_cell_weights(checkpoint, device=context.device, torch=context.torch)
    context.model.load_state_dict(checkpoint_payload["state_dict"])
    evaluations = {
        lane: evaluate_full_cell_model(
            context.model,
            context.val_loaders[lane],
            device=context.device,
            mean=context.means[lane],
            std=context.stds[lane],
            model_spec=context.spec,
            k_points=context.k_points,
            lane_index=lane_index,
            torch=context.torch,
            **gap_evaluation_kwargs(context),
        )
        for lane_index, lane in enumerate(LANES)
    }
    final_score = float(np.mean([evaluations[lane]["bands_2_10_mre_pct"] for lane in LANES]))
    frequency_validation = write_frequency_validation_artifacts(context)
    peak_mb = float(context.torch.cuda.max_memory_allocated(context.device) / (1024**2)) if context.device_info.is_cuda else 0.0
    warm_start_public = None
    if context.warm_start is not None:
        from phc2d.forward.training.warm_start import public_warm_start_metadata

        warm_start_public = public_warm_start_metadata(context.warm_start)
    metrics = {
        "validation_equal_lane_bands_2_10_mre_pct": final_score,
        "binary_validation_bands_2_10_mre_pct": evaluations["binary"]["bands_2_10_mre_pct"],
        "graded_validation_bands_2_10_mre_pct": evaluations["graded"]["bands_2_10_mre_pct"],
        "best_epoch": int(checkpoint_payload["epoch"]),
        "stop_epoch": int(outcome["stop_epoch"]),
        "epoch_100_continue_gate": outcome["gate_record"],
        "train_time_s": outcome["train_time"],
        "wall_time_total_s": time.perf_counter() - context.wall_start,
        "parameter_count": int(sum(parameter.numel() for parameter in context.model.parameters())),
        "peak_gpu_memory_mb": peak_mb,
        "optimizer_steps": outcome["optimizer_steps"],
        "samples_seen": outcome["samples_seen"],
        "binary_n_train": len(context.train_loaders["binary"].dataset),
        "graded_n_train": len(context.train_loaders["graded"].dataset),
        "binary_n_val": len(context.val_datasets["binary"]),
        "graded_n_val": len(context.val_datasets["graded"]),
        "model_identity": describe_model_identity(context.model, context.spec.name, context.spec, model_kwargs=context.resolved["model"]["params"]),
        "convergence": convergence,
        "required_stop_epoch": required_stop_epoch,
        "terminal_checkpoint_path": str(terminal_checkpoint) if terminal_checkpoint else None,
        "terminal_checkpoint_sha256": _sha256_checkpoint(terminal_checkpoint) if terminal_checkpoint else None,
        "history_epoch_count": len(outcome["history"]),
        "warm_start": warm_start_public,
        "loss_contract": (
            context.loss_config.as_dict()
            if context.loss_config is not None
            else {"name": "equal_lane_normalized_full_matrix_mse"}
        ),
        "frequency_window_validation": frequency_validation or None,
    }
    if gap_evaluation_kwargs(context):
        metrics["gap_validation"] = {
            lane: {
                key: value
                for key, value in evaluations[lane].items()
                if key
                not in {
                    "mse",
                    "normalized_mse",
                    "mae",
                    "rmse",
                    "bands_2_10_mre_pct",
                    "band1_mre_pct",
                    "bands_1_10_mre_pct",
                    "eval_time_s",
                }
            }
            for lane in LANES
        }
    plot_history(context.out, outcome["history"], monitor_label="equal-lane validation")
    write_metrics(context.out, metrics)
    (context.out / "model_summary.json").write_text(
        json.dumps(
            {
                "model": context.spec.name,
                "parameter_count": metrics["parameter_count"],
                "input_shape": list(context.reference["grid_shape"]),
                "output_shape": list(context.reference["target_shape"]),
                "best_validation_checkpoint": str(checkpoint),
                "best_validation_checkpoint_sha256": _sha256_checkpoint(checkpoint),
                "terminal_checkpoint": str(terminal_checkpoint) if terminal_checkpoint else None,
                "terminal_checkpoint_sha256": _sha256_checkpoint(terminal_checkpoint) if terminal_checkpoint else None,
                "model_identity": metrics["model_identity"],
            },
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    status = "dual_lane_admission_probe_pass" if context.admission_probe else "continuation_training_success" if context.warm_start is not None else "dual_lane_training_success"
    if not context.admission_probe and convergence is not None and not all(bool(item["passed"]) for item in convergence["curves"].values()):
        status = (
            "inconclusive_nonconverged"
            if isinstance(context.loss_config, FrequencyWeightedLossConfig)
            else "training_complete_convergence_not_met"
        )
    write_results(
        context.out,
        {
            "status": status,
            "formal_training_started": not context.admission_probe,
            "mpb_meep_used": False,
            "test_executed": False,
            "model": context.spec.name,
            "model_identity": metrics["model_identity"],
            "head_kind": context.head_kind,
            "seed": context.seed,
            "lane": "joint",
            "checkpoint_path": str(checkpoint),
            "checkpoint_sha256": _sha256_checkpoint(checkpoint),
            "terminal_checkpoint_path": str(terminal_checkpoint) if terminal_checkpoint else None,
            "terminal_checkpoint_sha256": _sha256_checkpoint(terminal_checkpoint) if terminal_checkpoint else None,
            "required_stop_epoch": required_stop_epoch,
            "convergence": convergence,
            "history_epoch_count": len(outcome["history"]),
            "warm_start": warm_start_public,
            "loss_contract": metrics["loss_contract"],
            "best_epoch": int(checkpoint_payload["epoch"]),
            "stop_epoch": int(outcome["stop_epoch"]),
            "epoch_100_continue_gate": outcome["gate_record"],
            "epoch_100_checkpoint_path": str(outcome["epoch100_snapshot"]) if outcome["epoch100_snapshot"] else None,
            "epoch_100_checkpoint_sha256": _sha256_checkpoint(outcome["epoch100_snapshot"]) if outcome["epoch100_snapshot"] else None,
            "actual_stop_checkpoint_path": str(outcome["stop_snapshot"]) if outcome["stop_snapshot"] else None,
            "actual_stop_checkpoint_sha256": _sha256_checkpoint(outcome["stop_snapshot"]) if outcome["stop_snapshot"] else None,
            "selection_metric": "equal_lane_validation_bands_2_10_mre_pct",
            "next_gate": (
                "gap_aware_loss_formal_experiment_authorization"
                if context.admission_probe and context.loss_config is not None
                else "dual_lane_admission_decision"
                if context.admission_probe
                else "continuation_checkpoint_freeze"
                if context.warm_start is not None
                else "10k_head_selection"
            ),
        },
    )
    write_run_meta(
        context.out,
        {
            "script": "python -m phc2d.forward.full_cell_dual_lane",
            "config_path": str(context.config_file),
            "deployed_git_commit": git_commit(),
            "dataset_paths": {lane: str(context.contracts[lane]["path"]) for lane in LANES},
            "dataset_sha256": {lane: context.contracts[lane]["dataset_sha256"] for lane in LANES},
            "idx_train_hash": {lane: context.contracts[lane]["idx_train_hash"] for lane in LANES},
            "idx_val_hash": {lane: context.contracts[lane]["idx_val_hash"] for lane in LANES},
            "idx_test_hash": {lane: context.contracts[lane]["idx_test_hash"] for lane in LANES},
            "k_points_sha256": context.reference["k_points_sha256"],
            "model": context.spec.name,
            "head_kind": context.head_kind,
            "seed": context.seed,
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_array_task_id": os.environ.get("SLURM_ARRAY_TASK_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
            **context.device_info.metadata(peak_gpu_memory_mb=peak_mb),
        },
    )
    missing = validate_run_artifacts(context.out)
    if missing:
        raise RuntimeError(f"incomplete dual-lane run artifact contract: {missing}")
    context.logger.info("terminal_status=%s run_dir=%s", status, context.out)
    return context.out

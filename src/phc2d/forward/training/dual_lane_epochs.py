"""Balanced binary/graded training, per-lane losses and validation epochs.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.forward.inference import evaluate_full_cell_model
from phc2d.forward.losses.frequency_weighted import (
    FrequencyWeightedLossConfig,
    bounded_inverse_frequency_loss,
)
from phc2d.forward.losses.gap_aware import (
    GapAwareLossConfig,
    gap_aware_spectrum_loss,
)
from phc2d.forward.training.dual_lane_contracts import LANES
from phc2d.forward.training.epochs import epoch_100_continue_decision
from phc2d.forward.training.history import write_history
from phc2d.models import describe_model_identity


@dataclass
class DualLaneTrainingContext:
    """Objects shared by the epoch engine and artifact finalizer."""

    resolved: Mapping[str, Any]
    out: Path
    logger: Any
    model: Any
    spec: Any
    contracts: Mapping[str, Mapping[str, Any]]
    reference: Mapping[str, Any]
    optimizer: Any
    train_loaders: Mapping[str, Any]
    val_datasets: Mapping[str, Any]
    val_loaders: Mapping[str, Any]
    means: Mapping[str, Any]
    stds: Mapping[str, Any]
    k_points: Any
    device: Any
    device_info: Any
    torch: Any
    admission_probe: bool
    warm_start: Mapping[str, Any] | None
    wall_start: float
    config_file: Path
    head_kind: str
    seed: int
    loss_config: GapAwareLossConfig | FrequencyWeightedLossConfig | None
    frequency_config: FrequencyWeightedLossConfig | None
    train_frequency_centers: Mapping[str, Any] | None
    val_frequency_centers: Mapping[str, Any] | None


class FrequencyCenterDataset:
    """Attach start-of-run precomputed centers without changing HDF5 adapters."""

    def __init__(self, base: Any, centers: Any) -> None:
        self.base = base
        self.centers = centers
        if len(base) != len(centers):
            raise ValueError("frequency-center count does not match dataset length")

    def __len__(self) -> int:
        return len(self.base)

    def __getitem__(self, index: int) -> tuple[Any, Any, Any]:
        inputs, target = self.base[index]
        return inputs, target, self.centers[index]


def dual_lane_training_loss(
    context: DualLaneTrainingContext,
    prediction: Any,
    target: Any,
    *,
    binary_batch_size: int,
    frequency_centers: Any | None = None,
) -> tuple[Any, dict[str, Any]]:
    """Compute the legacy base loss or equal-lane gap-aware components."""

    if context.loss_config is None:
        base = context.torch.nn.functional.mse_loss(prediction, target)
        return base, {"full_spectrum": base}
    if binary_batch_size <= 0 or binary_batch_size >= int(target.shape[0]):
        raise ValueError("dual-lane gap-aware loss requires non-empty binary and graded batches")
    if isinstance(context.loss_config, FrequencyWeightedLossConfig):
        if frequency_centers is None:
            raise ValueError("frequency-weighted loss requires one center per training sample")
        lane_terms = {}
        start = 0
        for lane, count in (("binary", binary_batch_size), ("graded", target.shape[0] - binary_batch_size)):
            stop = start + int(count)
            lane_terms[lane] = bounded_inverse_frequency_loss(
                prediction[start:stop], target[start:stop], target_mean=context.means[lane],
                target_std=context.stds[lane], frequency_center=frequency_centers[start:stop],
                config=context.loss_config, torch_module=context.torch,
            )
            start = stop
        names = tuple(lane_terms["binary"].as_dict())
        averaged = {
            name: 0.5 * (lane_terms["binary"].as_dict()[name] + lane_terms["graded"].as_dict()[name])
            for name in names
        }
        return averaged["total"], {name: value for name, value in averaged.items() if name != "total"}
    lane_terms = {}
    start = 0
    for lane, count in (("binary", binary_batch_size), ("graded", target.shape[0] - binary_batch_size)):
        stop = start + int(count)
        lane_terms[lane] = gap_aware_spectrum_loss(
            prediction[start:stop], target[start:stop], target_mean=context.means[lane],
            target_std=context.stds[lane], config=context.loss_config, torch_module=context.torch,
        )
        start = stop
    names = tuple(lane_terms["binary"].as_dict())
    averaged = {
        name: 0.5 * (
            lane_terms["binary"].as_dict()[name] + lane_terms["graded"].as_dict()[name]
        )
        for name in names
    }
    return averaged["total"], {name: value for name, value in averaged.items() if name != "total"}


def gap_evaluation_kwargs(context: DualLaneTrainingContext) -> dict[str, int | None]:
    """Expose an explicit evaluation range without coupling metrics to the loss."""

    evaluation = dict(context.resolved.get("evaluation") or {})
    gap_decision = dict(evaluation.get("gap_decision") or {})
    if gap_decision:
        return {
            "gap_lower_band_min_one_based": int(
                gap_decision["lower_band_min_one_based"]
            ),
            "gap_lower_band_max_one_based": int(
                gap_decision["lower_band_max_one_based"]
            ),
        }
    if context.loss_config is None or isinstance(context.loss_config, FrequencyWeightedLossConfig):
        return {}
    return {
        "gap_lower_band_min_one_based": context.loss_config.lower_band_min_one_based,
        "gap_lower_band_max_one_based": context.loss_config.lower_band_max_one_based,
    }


def run_dual_lane_epochs(context: DualLaneTrainingContext) -> dict[str, Any]:
    """Execute epochs and write only training-state checkpoints/history."""

    resolved = context.resolved
    warm_start = context.warm_start
    history: list[dict[str, Any]] = [] if warm_start is None else list(warm_start["source_history"])
    best_score = float("inf") if warm_start is None else min(float(row["val_bands_2_10_mre_pct"]) for row in history)
    stale_epochs = 0
    optimizer_steps = 0 if warm_start is None else int(history[-1]["optimizer_steps"])
    samples_seen = 0 if warm_start is None else int(history[-1]["samples_seen"])
    wall_time_offset = 0.0 if warm_start is None else float(history[-1]["wall_time_s"])
    continuation_convergence: dict[str, Any] | None = None
    if warm_start is not None:
        from phc2d.forward.training.warm_start import seed_derivative_best_checkpoint

        seed_derivative_best_checkpoint(warm_start, context.out)
    train_start = time.perf_counter()
    gate_enabled = bool(resolved["training"].get("epoch_100_continue_gate", False)) and not context.admission_probe
    gate_record: dict[str, Any] | None = None
    epoch100_snapshot: Path | None = None
    start_epoch = 1 if warm_start is None else int(warm_start["source_epoch"]) + 1
    for epoch in range(start_epoch, int(resolved["training"]["max_epochs"]) + 1):
        epoch_start = time.perf_counter()
        context.model.train()
        train_sum = 0.0
        train_count = 0
        component_sums: dict[str, float] = {}
        for batch_index, (binary_batch, graded_batch) in enumerate(
            zip(context.train_loaders["binary"], context.train_loaders["graded"], strict=True),
            start=1,
        ):
            if isinstance(context.loss_config, FrequencyWeightedLossConfig):
                xb, yb, cb = binary_batch
                xg, yg, cg = graded_batch
                frequency_centers = context.torch.cat((cb, cg), dim=0).to(
                    context.device, non_blocking=True
                )
            else:
                xb, yb = binary_batch
                xg, yg = graded_batch
                frequency_centers = None
            inputs = context.torch.cat((xb, xg), dim=0).to(context.device, non_blocking=True)
            targets = context.torch.cat((yb, yg), dim=0).to(context.device, non_blocking=True)
            lane_id = context.torch.cat(
                (
                    context.torch.zeros(xb.shape[0], dtype=context.torch.long),
                    context.torch.ones(xg.shape[0], dtype=context.torch.long),
                )
            ).to(context.device, non_blocking=True)
            context.optimizer.zero_grad(set_to_none=True)
            prediction = context.model(inputs, k_points=context.k_points, lane_id=lane_id)
            loss, loss_components = dual_lane_training_loss(
                context,
                prediction,
                targets,
                binary_batch_size=int(xb.shape[0]),
                frequency_centers=frequency_centers,
            )
            if not bool(context.torch.isfinite(loss).item()):
                raise RuntimeError(f"non-finite dual-lane loss at epoch {epoch}, batch {batch_index}")
            loss.backward()
            if any(
                parameter.grad is not None and not bool(context.torch.isfinite(parameter.grad).all().item())
                for parameter in context.model.parameters()
            ):
                raise RuntimeError(f"non-finite dual-lane gradient at epoch {epoch}, batch {batch_index}")
            context.optimizer.step()
            optimizer_steps += 1
            batch_count = int(inputs.shape[0])
            train_sum += float(loss.detach().cpu()) * batch_count
            for name, value in loss_components.items():
                component_sums[name] = component_sums.get(name, 0.0) + float(
                    value.detach().cpu()
                ) * batch_count
            train_count += batch_count
            samples_seen += batch_count
            if resolved["training"].get("max_train_batches") is not None:
                break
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
        score = float(np.mean([evaluations[lane]["bands_2_10_mre_pct"] for lane in LANES]))
        row = {
            "epoch": epoch,
            "train_loss": train_sum / max(train_count, 1),
            "val_loss": float(np.mean([evaluations[lane]["normalized_mse"] for lane in LANES])),
            "val_band1_mre_pct": float(np.mean([evaluations[lane]["band1_mre_pct"] for lane in LANES])),
            "val_bands_2_10_mre_pct": score,
            "val_bands_1_10_mre_pct": float(np.mean([evaluations[lane]["bands_1_10_mre_pct"] for lane in LANES])),
            "binary_val_bands_2_10_mre_pct": evaluations["binary"]["bands_2_10_mre_pct"],
            "graded_val_bands_2_10_mre_pct": evaluations["graded"]["bands_2_10_mre_pct"],
            "learning_rate": float(resolved["training"]["learning_rate"]),
            "epoch_time_s": time.perf_counter() - epoch_start,
            "wall_time_s": wall_time_offset + time.perf_counter() - context.wall_start,
            "optimizer_steps": optimizer_steps,
            "samples_seen": samples_seen,
        }
        if gap_evaluation_kwargs(context):
            row.update(
                {
                    f"train_{name}_loss": total / max(train_count, 1)
                    for name, total in component_sums.items()
                }
            )
            for metric in (
                "band_accuracy",
                "upper_edge_k_accuracy",
                "joint_band_k_accuracy",
                "selected_frequency_mre_pct",
                "gap_width_mae",
                "gap_center_mae",
            ):
                row[f"val_gap_{metric}"] = float(
                    np.mean([evaluations[lane][metric] for lane in LANES])
                )
                for lane in LANES:
                    row[f"{lane}_val_gap_{metric}"] = evaluations[lane][metric]
        history.append(row)
        if score < best_score:
            best_score = score
            stale_epochs = 0
            checkpoint_tmp = context.out / "model.pt.tmp"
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
                    "epoch": epoch,
                    "validation_equal_lane_mre_pct": best_score,
                    "resolved_config": resolved,
                    "warm_start": None if warm_start is None else {key: value for key, value in warm_start.items() if key not in {"source_history", "source_result", "terminal_payload"}},
                },
                checkpoint_tmp,
            )
            os.replace(checkpoint_tmp, context.out / "model.pt")
        else:
            stale_epochs += 1
        write_history(context.out / "history.csv", history)
        context.logger.info(
            "epoch=%d train_loss=%.6g binary_mre=%.6g graded_mre=%.6g equal_lane_mre=%.6g",
            epoch,
            row["train_loss"],
            row["binary_val_bands_2_10_mre_pct"],
            row["graded_val_bands_2_10_mre_pct"],
            score,
        )
        if warm_start is not None and epoch % int(resolved["continuation"]["check_interval"]) == 0:
            from phc2d.forward.training.warm_start import rolling_convergence_record

            curves = {
                "binary": rolling_convergence_record(history, end_epoch=epoch, metric="binary_val_bands_2_10_mre_pct", threshold=float(resolved["continuation"]["relative_threshold"])),
                "graded": rolling_convergence_record(history, end_epoch=epoch, metric="graded_val_bands_2_10_mre_pct", threshold=float(resolved["continuation"]["relative_threshold"])),
                "equal_lane": rolling_convergence_record(history, end_epoch=epoch, metric="val_bands_2_10_mre_pct", threshold=float(resolved["continuation"]["relative_threshold"])),
            }
            continuation_convergence = {**curves["equal_lane"], "contract_metric": "validation_bands_2_10_mre", "curves": curves}
            context.logger.info(
                "dual-lane continuation convergence epoch=%d binary=%s graded=%s equal_lane=%s",
                epoch,
                curves["binary"]["passed"],
                curves["graded"]["passed"],
                curves["equal_lane"]["passed"],
            )
            if bool(resolved["continuation"].get("stop_when_converged", True)) and all(bool(item["passed"]) for item in curves.values()):
                break
        if gate_enabled and epoch == 100:
            gate_record = epoch_100_continue_decision(
                history,
                threshold=float(resolved["training"].get("continue_gate_min_relative_improvement", 0.005)),
            )
            epoch100_snapshot = context.out / "epoch100.pt"
            context.torch.save({"state_dict": context.model.state_dict(), "epoch": 100, "checkpoint_role": "epoch_100_gate_snapshot", "gate_record": gate_record}, epoch100_snapshot)
            context.logger.info(
                "epoch-100 gate relative_improvement=%.8f threshold=%.8f decision=%s",
                gate_record["relative_improvement"],
                gate_record["threshold"],
                gate_record["decision"],
            )
            if gate_record["decision"] == "stop_at_100":
                break
            stale_epochs = 0
        patience = int(resolved["training"].get("early_stopping_patience", 15))
        patience_active = not gate_enabled or (epoch > 100 and gate_record is not None)
        if not context.admission_probe and patience_active and patience > 0 and stale_epochs >= patience:
            break
    stop_epoch = int(history[-1]["epoch"])
    stop_snapshot = epoch100_snapshot
    if gate_enabled and stop_epoch > 100:
        stop_snapshot = context.out / "continuation_stop.pt"
        context.torch.save({"state_dict": context.model.state_dict(), "epoch": stop_epoch, "checkpoint_role": "post_gate_actual_stop_snapshot", "gate_record": gate_record}, stop_snapshot)
    return {
        "history": history,
        "optimizer_steps": optimizer_steps,
        "samples_seen": samples_seen,
        "train_time": time.perf_counter() - train_start,
        "stop_epoch": stop_epoch,
        "gate_record": gate_record,
        "epoch100_snapshot": epoch100_snapshot,
        "stop_snapshot": stop_snapshot,
        "continuation_convergence": continuation_convergence,
    }

"""Train and evaluate a full-cell inverse epoch with analytic and raster losses.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import time
from typing import (
    Any,
    Mapping,
    Sequence,
)

from phc2d.inverse.generative.full_cell.codec import FullCellAnalyticCodec
from phc2d.models.generative.analytic_stage_a import AnalyticStageAModel


def unit_circle_loss(prediction: Any, codec: FullCellAnalyticCodec, *, torch: Any) -> Any:
    cursor = 0
    terms: list[Any] = []
    for kind in codec.transform_kinds:
        if kind in {"periodic", "angle"}:
            terms.append(torch.square(torch.square(prediction[:, cursor]) + torch.square(prediction[:, cursor + 1]) - 1.0))
            cursor += 2
        else:
            cursor += 1
    if not terms:
        return torch.zeros((), device=prediction.device, dtype=prediction.dtype)
    return torch.mean(torch.stack([torch.mean(term) for term in terms]))


def stage_a_batch_losses(
    model: AnalyticStageAModel,
    condition: Any,
    target: Any,
    *,
    codec: FullCellAnalyticCodec,
    raster_shape: tuple[int, int],
    binary_temperature: float,
    raster_weight: float,
    unit_circle_weight: float,
    torch: Any,
) -> tuple[Any, dict[str, Any]]:
    prediction = model.reconstruct(condition, torch=torch)
    predicted_raster = codec.decode_soft_raster_tensor(
        prediction,
        grid_shape=raster_shape,
        binary_temperature=binary_temperature,
        torch=torch,
    )
    reference_raster = codec.decode_soft_raster_tensor(
        target,
        grid_shape=raster_shape,
        binary_temperature=binary_temperature,
        torch=torch,
    ).detach()
    encoded_loss = torch.mean(torch.square(prediction - target))
    raster_loss = torch.mean(torch.square(predicted_raster - reference_raster))
    circle_loss = unit_circle_loss(prediction, codec, torch=torch)
    total_loss = encoded_loss + raster_weight * raster_loss + unit_circle_weight * circle_loss
    return total_loss, {
        "encoded_loss": encoded_loss,
        "raster_loss": raster_loss,
        "unit_circle_loss": circle_loss,
        "total_loss": total_loss,
    }


def mean_loss_rows(rows: Sequence[Mapping[str, float]], prefix: str) -> dict[str, float]:
    if not rows:
        raise RuntimeError(f"No {prefix} batches were evaluated")
    keys = ("encoded_loss", "raster_loss", "unit_circle_loss", "total_loss")
    total_weight = float(sum(float(row["batch_size"]) for row in rows))
    return {
        f"{prefix}_{key}": float(
            sum(float(row[key]) * float(row["batch_size"]) for row in rows) / total_weight
        )
        for key in keys
    }


def run_epoch(model, optimizer, *, train_conditions, train_targets, val_conditions, val_targets,
               batch_size, val_batch_size, seed, epoch, device, non_blocking, loss_options, torch):
    """Update the generator and evaluate the complete validation split in fixed order."""
    order_generator = torch.Generator(device="cpu")
    order_generator.manual_seed(int(seed) * 1_000_003 + epoch)
    order = torch.randperm(int(train_conditions.shape[0]), generator=order_generator)
    train_rows: list[dict[str, float]] = []
    model.train()
    train_start = time.perf_counter()
    for offset in range(0, int(order.numel()), batch_size):
        indices = order[offset : offset + batch_size]
        condition = train_conditions.index_select(0, indices).to(
            device,
            non_blocking=non_blocking,
        )
        target = train_targets.index_select(0, indices).to(
            device,
            non_blocking=non_blocking,
        )
        optimizer.zero_grad(set_to_none=True)
        total_loss, components = stage_a_batch_losses(
            model,
            condition,
            target,
            **loss_options,
            torch=torch,
        )
        total_loss.backward()
        gradients = [
            parameter.grad.reshape(-1)
            for parameter in model.parameters()
            if parameter.grad is not None
        ]
        if not gradients:
            raise RuntimeError("Stage-A training produced no gradients")
        gradient_vector = torch.cat(gradients)
        if not bool(torch.all(torch.isfinite(gradient_vector)).item()):
            raise RuntimeError(f"Non-finite Stage-A gradient at epoch {epoch}")
        optimizer.step()
        train_rows.append(
            {
                **{key: float(value.detach().cpu()) for key, value in components.items()},
                "batch_size": float(condition.shape[0]),
            }
        )
    epoch_train_time = float(time.perf_counter() - train_start)

    val_rows: list[dict[str, float]] = []
    model.eval()
    eval_start = time.perf_counter()
    with torch.no_grad():
        for offset in range(0, int(val_conditions.shape[0]), val_batch_size):
            condition = val_conditions[offset : offset + val_batch_size].to(
                device,
                non_blocking=non_blocking,
            )
            target = val_targets[offset : offset + val_batch_size].to(
                device,
                non_blocking=non_blocking,
            )
            _, components = stage_a_batch_losses(
                model,
                condition,
                target,
                **loss_options,
                torch=torch,
            )
            val_rows.append(
                {
                    **{key: float(value.detach().cpu()) for key, value in components.items()},
                    "batch_size": float(condition.shape[0]),
                }
            )
    epoch_eval_time = float(time.perf_counter() - eval_start)
    epoch_metrics = {
        **mean_loss_rows(train_rows, "train"),
        **mean_loss_rows(val_rows, "val"),
    }
    return epoch_metrics, epoch_train_time, epoch_eval_time

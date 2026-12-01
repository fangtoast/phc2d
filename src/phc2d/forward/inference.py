"""Registered forward model reconstruction and full-cell inference dispatch.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from phc2d.forward.config import ForwardRunConfig
from phc2d.forward.evaluation.full_cell import evaluate_full_cell
from phc2d.models import ModelSpec, build_model, get_model_spec


def registered_model_params(name: str, params: Mapping[str, Any]) -> dict[str, Any]:
    """Keep parameters declared by a registered model's factory defaults."""
    try:
        spec = get_model_spec(name)
    except KeyError:
        return dict(params)
    return {key: value for key, value in params.items() if key in spec.defaults}


def build_forward_eval_model(
    config: ForwardRunConfig,
    input_shape: tuple[int, ...],
    output_shape: tuple[int, ...],
    torch: Any,
    device: Any,
    *,
    checkpoint_path: Path | None = None,
) -> tuple[Any, str]:
    """Build the native forward model and restore its state_dict when supplied."""
    model_name = config.model_name
    model_params = registered_model_params(model_name, config.model_params)
    if checkpoint_path is None:
        checkpoint_path = config.checkpoint_path
    if checkpoint_path is not None:
        payload = torch.load(checkpoint_path, map_location=device, weights_only=False)
        model_name = str(payload.get("model_name", model_name))
        model_params.update(payload.get("model_params", {}))
        model_params = registered_model_params(model_name, model_params)
    model = build_model(
        model_name, input_shape=input_shape, output_shape=output_shape, **model_params
    ).to(device)
    if checkpoint_path is not None:
        model.load_state_dict(payload["state_dict"])
    return model, model_name


def full_cell_lane_index(lane_name: Any) -> int:
    """Map the experiment lane to its model input ID."""

    normalized = str(lane_name or "").strip().lower()
    if "binary" in normalized:
        return 0
    if "graded" in normalized or "continuous" in normalized:
        return 1
    raise ValueError(f"cannot map experiment lane {lane_name!r} to binary=0 or graded=1")


def forward_full_cell_model(
    model: Any,
    xb: Any,
    *,
    model_spec: ModelSpec,
    k_points: Any,
    lane_index: int | None,
    torch: Any,
) -> Any:
    """Supply only the k points and lane IDs declared by the model spec."""

    kwargs: dict[str, Any] = {}
    if model_spec.accepts_k_points:
        kwargs["k_points"] = k_points
    if model_spec.accepts_lane_id:
        if lane_index is None:
            raise ValueError(f"model {model_spec.name!r} requires a lane id")
        kwargs["lane_id"] = torch.full(
            (int(xb.shape[0]),), lane_index, dtype=torch.long, device=xb.device
        )
    return model(xb, **kwargs)


def evaluate_full_cell_model(
    model: Any,
    loader: Any,
    *,
    device: Any,
    mean: Any,
    std: Any,
    model_spec: ModelSpec,
    k_points: Any,
    lane_index: int | None,
    torch: Any,
    gap_lower_band_min_one_based: int | None = None,
    gap_lower_band_max_one_based: int | None = None,
    target_pair: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return evaluate_full_cell(
        model,
        loader,
        device=device,
        mean=mean,
        std=std,
        model_spec=model_spec,
        k_points=k_points,
        lane_index=lane_index,
        torch_module=torch,
        forward_model=forward_full_cell_model,
        gap_lower_band_min_one_based=gap_lower_band_min_one_based,
        gap_lower_band_max_one_based=gap_lower_band_max_one_based,
        target_pair=target_pair,
    )

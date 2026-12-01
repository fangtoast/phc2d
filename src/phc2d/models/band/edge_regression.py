"""Band-edge regressors for periodic binary-cell active learning."""

from __future__ import annotations

from typing import Any

from phc2d.models.band.cnn import build_lifted_cnn
from phc2d.models.band.convnext import build_convnext_band_v1
from phc2d.models.band.factorized_operator import build_global_local_band_operator_v1


EDGE_MODEL_KINDS = ("lifted_cnn", "convnext", "global_local_edge_v1")


def build_edge_regressor(model_kind: str, *, input_shape: tuple[int, ...], pair_count: int) -> Any:
    """Predict the lower and upper gap edges of each adjacent band pair."""
    output_shape = (pair_count, 2)
    if model_kind == "global_local_edge_v1":
        # Use the geometry encoder and flat linear head; neither axis represents k.
        return build_global_local_band_operator_v1(
            input_shape=input_shape, output_shape=output_shape, head_kind="dense",
            width=32, depth=2, modes=(8, 8), factorization_rank=0.75, local_kernel=3,
            drop_path=0.0, dropout=0.0,
        )
    if model_kind == "convnext":
        return build_convnext_band_v1(
            input_shape=input_shape, output_shape=output_shape, stage_dims=(24, 48, 96),
            stage_depths=(1, 1, 2), stem_stride=2, drop_path=0.0, dropout=0.0,
        )
    if model_kind == "lifted_cnn":
        from torch import nn

        model = build_lifted_cnn(input_shape=input_shape, output_shape=output_shape, channels=32)
        for layer in model.modules():
            if isinstance(layer, nn.Conv2d):
                layer.padding_mode = "circular"
        return model
    raise ValueError(f"unsupported edge predictor model: {model_kind!r}")

"""Validated training and preflight configurations for full-cell inverse networks.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np
import yaml

from phc2d.models.generative.analytic_stage_a import FULL_CELL_STAGE_A_METHODS
from phc2d.training import DeviceConfig


def load_config(path: Path) -> dict[str, Any]:
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(payload, Mapping):
        raise TypeError("Full-cell inverse Stage-A preflight config must be a mapping")
    return dict(payload)


def validate_representation(payload: Mapping[str, Any]) -> None:
    representation = dict(payload.get("representation") or {})
    if representation.get("condition_target") != "Wh":
        raise ValueError("representation.condition_target must be Wh")
    if representation.get("output_repr") != "full_cell_analytic_params":
        raise ValueError("representation.output_repr must be full_cell_analytic_params")
    if representation.get("condition_normalization") != "route_train_per_k_band":
        raise ValueError(
            "representation.condition_normalization must be route_train_per_k_band"
        )


def validated_config(config: Mapping[str, Any]) -> dict[str, Any]:
    payload = dict(config)
    validate_representation(payload)
    datasets = dict(payload.get("datasets") or {})
    if set(datasets) != {"binary", "graded"}:
        raise ValueError("datasets must define exactly binary and graded routes")
    methods = tuple(str(item) for item in dict(payload.get("models") or {}).get("methods", ()))
    if methods != FULL_CELL_STAGE_A_METHODS:
        raise ValueError(f"models.methods must be exactly {list(FULL_CELL_STAGE_A_METHODS)}")
    training = dict(payload.get("training") or {})
    runtime = DeviceConfig.from_mapping(payload.get("runtime"))
    batch_size = int(training.get("batch_size", 0))
    raster_shape = tuple(int(item) for item in training.get("raster_shape", ()))
    if batch_size <= 0:
        raise ValueError("training.batch_size must be positive")
    if len(raster_shape) != 2 or any(item <= 0 for item in raster_shape):
        raise ValueError("training.raster_shape must contain two positive dimensions")
    if runtime.require_accelerator:
        if runtime.device not in {"cuda", "cuda:0"} or runtime.precision != "fp32":
            raise ValueError("Formal N40 preflight requires cuda:0 and fp32")
        if runtime.amp_enabled or runtime.tf32_enabled:
            raise ValueError("Formal N40 preflight forbids AMP and TF32")
        if batch_size != 64 or raster_shape != (64, 64):
            raise ValueError("Formal N40 preflight requires batch_size=64 and raster_shape=[64,64]")
        expected = {
            "direct_inverse_mlp": (512, 2, 0, 1),
            "single_mode_generator": (512, 4, 32, 1),
            "mixture_conditional_generator": (512, 4, 32, 4),
        }
        overrides = dict(dict(payload.get("models") or {}).get("overrides") or {})
        for method, values in expected.items():
            case = dict(overrides.get(method) or {})
            actual = (
                int(case.get("hidden_dim", 0)),
                int(case.get("depth", 0)),
                int(case.get("latent_dim", 0)),
                int(case.get("mode_count", 0)),
            )
            if actual != values:
                raise ValueError(f"Formal N40 network contract mismatch for {method}: {actual} != {values}")
        for route in ("binary", "graded"):
            expected_hash = str(dict(datasets[route]).get("expected_dataset_sha256", ""))
            if len(expected_hash) != 64:
                raise ValueError(
                    f"Formal N40 preflight requires datasets.{route}.expected_dataset_sha256"
                )
    return payload


def validated_train_config(config: Mapping[str, Any]) -> dict[str, Any]:
    payload = validated_config(config)
    experiment = dict(payload.get("experiment") or {})
    if experiment.get("stage") != "inverse_full_cell_stage_a_train":
        raise ValueError("experiment.stage must be inverse_full_cell_stage_a_train")
    training = dict(payload.get("training") or {})
    epochs = int(training.get("epochs", 0))
    val_batch_size = int(training.get("val_batch_size", 0))
    patience = int(training.get("early_stopping_patience", 0))
    checkpoint_epochs = tuple(int(item) for item in training.get("checkpoint_epochs", ()))
    if epochs <= 0 or val_batch_size <= 0 or patience <= 0:
        raise ValueError("epochs, val_batch_size, and early_stopping_patience must be positive")
    if any(item <= 0 or item > epochs for item in checkpoint_epochs):
        raise ValueError("checkpoint_epochs must be positive and no larger than epochs")
    learning_rates = dict(training.get("learning_rates") or {})
    if set(learning_rates) != set(FULL_CELL_STAGE_A_METHODS):
        raise ValueError("training.learning_rates must cover all three Stage-A methods")
    if any(float(value) <= 0.0 for value in learning_rates.values()):
        raise ValueError("training learning rates must be positive")
    forward_surrogate_status = str(
        dict(payload.get("gates") or {}).get("forward_surrogate_status", "")
    )
    if forward_surrogate_status not in {"not_trained", "accepted"}:
        raise ValueError(
            "gates.forward_surrogate_status must be explicitly not_trained or accepted"
        )
    runtime = DeviceConfig.from_mapping(payload.get("runtime"))
    if runtime.require_accelerator:
        if epochs != 200 or checkpoint_epochs != (50, 100, 150, 200) or patience != 20:
            raise ValueError(
                "Formal N40 Stage-A training requires epochs=200, checkpoints=50/100/150/200, patience=20"
            )
        expected_rates = {
            "direct_inverse_mlp": 3.0e-4,
            "single_mode_generator": 1.0e-4,
            "mixture_conditional_generator": 1.0e-4,
        }
        if any(
            not np.isclose(float(learning_rates[key]), value, rtol=0.0, atol=1.0e-12)
            for key, value in expected_rates.items()
        ):
            raise ValueError("Formal N40 Stage-A learning-rate contract mismatch")
        datasets = dict(payload["datasets"])
        for route in ("binary", "graded"):
            expected_hash = str(dict(datasets[route]).get("expected_dataset_sha256", ""))
            if len(expected_hash) != 64:
                raise ValueError(
                    f"Formal N40 Stage-A training requires datasets.{route}.expected_dataset_sha256"
                )
    return payload


def load_full_cell_stage_a_preflight_config(path: str | Path) -> dict[str, Any]:
    """Load and fail-closed validate a CPU or formal N40 preflight config."""

    return validated_config(load_config(Path(path)))


def load_full_cell_stage_a_train_config(path: str | Path) -> dict[str, Any]:
    """Load and fail-closed validate a Stage-A epoch training config."""

    return validated_train_config(load_config(Path(path)))

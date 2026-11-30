"""Registry entries for the external NeuralOperator band adapters."""
from __future__ import annotations
from typing import Any
from phc2d.models.registry import ModelSpec


def official_fno(**kwargs: Any) -> Any:
    from phc2d.models.band.neuraloperator import build_official_fno_band_v1
    return build_official_fno_band_v1(**kwargs)


def official_tfno(**kwargs: Any) -> Any:
    from phc2d.models.band.neuraloperator import build_official_tucker_tfno_band_v1
    return build_official_tucker_tfno_band_v1(**kwargs)


# Retain the factory identities stored in existing checkpoints.
official_fno.__phc2d_factory_identity__ = "phc2d.models.catalog.official_comparison.official_fno"
official_tfno.__phc2d_factory_identity__ = "phc2d.models.catalog.official_comparison.official_tfno"


def model_specs() -> tuple:
    defaults = dict(input_shape=(1, 64, 64), output_shape=(81, 10), width=64, depth=4, modes=(12, 12))
    entries = (
        ("official_fno_band_v1", official_fno, defaults, "NeuralOperator 2.0.0 FNO; band adaptation"),
        ("official_tucker_tfno_band_v1", official_tfno, {**defaults, "rank": .1},
         "NeuralOperator 2.0.0 Tucker-TFNO; band adaptation"),
    )
    return tuple((name, factory, ModelSpec(
        name=name, family="neural_operator", input_repr="material_weight_grid",
        output_target="Wh", input_layout="image", supports_variable_grid=True,
        defaults=params, requires=("torch", "neuralop"), source=source,
    )) for name, factory, params, source in entries)

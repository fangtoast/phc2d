"""Native channel-gated Global–Local band operator."""
from __future__ import annotations
from typing import Any
from phc2d.models.registry import ModelSpec


def channel_gate(**kwargs: Any) -> Any:
    from phc2d.models.band.channel_gate import build_global_local_channel_gate_v1
    return build_global_local_channel_gate_v1(**kwargs)


channel_gate.__phc2d_factory_identity__ = "phc2d.models.catalog.official_comparison.channel_gate"


def model_specs() -> tuple:
    name = "global_local_channel_gate_v1"
    spec = ModelSpec(
        name=name, family="neural_operator", input_repr="material_weight_grid",
        output_target="Wh", input_layout="image", supports_variable_grid=True,
        defaults=dict(input_shape=(1, 64, 64), output_shape=(81, 10), width=64,
                      depth=6, modes=(12, 12), factorization_rank=.75, norm_groups=8,
                      channel_expansion=4, local_kernel=3, drop_path=.1, dropout=.05),
        requires=("torch",), source="native GL with channel-wise softmax fusion",
    )
    return ((name, channel_gate, spec),)

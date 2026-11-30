"""Mlp model construction."""

from __future__ import annotations

from typing import Any

from phc2d.models.torch_support import numel, require_torch, shape_tuple


def build_mlp_query(
    *,
    input_shape: Any,
    output_shape: Any,
    k_dim: int = 1,
    hidden_dim: int = 64,
    depth: int = 2,
    activation: str = "gelu",
    dropout: float = 0.0,
) -> Any:
    """Build a query MLP baseline for ``epsilon_grid + k_coordinate -> band_vector``."""

    _, nn = require_torch("mlp_query")
    in_shape = shape_tuple(input_shape, name="input_shape")
    out_shape = shape_tuple(output_shape, name="output_shape")
    hidden = int(hidden_dim)
    n_layers = int(depth)
    q_dim = int(k_dim)
    if hidden <= 0 or n_layers <= 0 or q_dim <= 0:
        raise ValueError("hidden_dim, depth, and k_dim must be positive")
    activation_layer = nn.GELU if activation == "gelu" else nn.ReLU
    layers: list[Any] = [nn.Linear(numel(in_shape) + q_dim, hidden), activation_layer()]
    for _ in range(n_layers - 1):
        layers.extend([nn.Dropout(float(dropout)), nn.Linear(hidden, hidden), activation_layer()])
    layers.append(nn.Linear(hidden, numel(out_shape)))

    class MLPQuery(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.input_shape = in_shape
            self.output_shape = out_shape
            self.k_dim = q_dim
            self.net = nn.Sequential(*layers)

        def forward(self, structure: Any, k_coordinate: Any | None = None) -> Any:
            if isinstance(structure, dict):
                k_coordinate = structure["k_coordinate"]
                structure = structure["structure"]
            if k_coordinate is None:
                raise ValueError("mlp_query requires k_coordinate")
            x = structure.flatten(start_dim=1)
            k = k_coordinate.reshape(k_coordinate.shape[0], -1)
            y = self.net(__import__("torch").cat([x, k], dim=1))
            return y.reshape(structure.shape[0], *self.output_shape)

    MLPQuery.__phc2d_architecture_module__ = "phc2d.models.baselines"
    return MLPQuery()

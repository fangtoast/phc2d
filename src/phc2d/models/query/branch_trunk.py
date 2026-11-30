"""Branch trunk model construction."""

from __future__ import annotations

from typing import Any

from phc2d.models.torch_support import numel, require_torch, shape_tuple


def build_deep_onet_query(
    *,
    input_shape: Any,
    output_shape: Any,
    k_dim: int = 1,
    branch_width: int = 64,
    trunk_width: int = 64,
    latent_dim: int = 32,
    depth: int = 2,
    activation: str = "gelu",
) -> Any:
    """Build a minimal DeepONet-style query model with branch/trunk product fusion."""

    _, nn = require_torch("deep_onet_query")
    in_shape = shape_tuple(input_shape, name="input_shape")
    out_shape = shape_tuple(output_shape, name="output_shape")
    q_dim = int(k_dim)
    latent = int(latent_dim)
    branch_hidden = int(branch_width)
    trunk_hidden = int(trunk_width)
    n_layers = int(depth)
    if min(q_dim, latent, branch_hidden, trunk_hidden, n_layers) <= 0:
        raise ValueError("DeepONet query dimensions must be positive")
    activation_layer = nn.GELU if activation == "gelu" else nn.ReLU

    def _mlp(in_dim: int, hidden: int, out_dim: int) -> Any:
        layers: list[Any] = [nn.Linear(in_dim, hidden), activation_layer()]
        for _ in range(n_layers - 1):
            layers.extend([nn.Linear(hidden, hidden), activation_layer()])
        layers.append(nn.Linear(hidden, out_dim))
        return nn.Sequential(*layers)

    class DeepONetQuery(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.input_shape = in_shape
            self.output_shape = out_shape
            self.k_dim = q_dim
            self.branch = _mlp(numel(in_shape), branch_hidden, latent)
            self.trunk = _mlp(q_dim, trunk_hidden, latent)
            self.bias = nn.Parameter(__import__("torch").zeros(numel(out_shape)))
            self.band_head = nn.Linear(latent, numel(out_shape), bias=False)

        def forward(self, structure: Any, k_coordinate: Any | None = None) -> Any:
            if isinstance(structure, dict):
                k_coordinate = structure["k_coordinate"]
                structure = structure["structure"]
            if k_coordinate is None:
                raise ValueError("deep_onet_query requires k_coordinate")
            branch = self.branch(structure.flatten(start_dim=1))
            trunk = self.trunk(k_coordinate.reshape(k_coordinate.shape[0], -1))
            fused = branch * trunk
            y = self.band_head(fused) + self.bias
            return y.reshape(structure.shape[0], *self.output_shape)

    DeepONetQuery.__phc2d_architecture_module__ = "phc2d.models.baselines"
    return DeepONetQuery()

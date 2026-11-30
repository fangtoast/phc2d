"""Fourier model construction."""

from __future__ import annotations

from typing import Any

from phc2d.models.torch_support import numel, require_torch, shape_tuple


def build_fno2d_query(
    *,
    input_shape: Any,
    output_shape: Any,
    k_dim: int = 1,
    width: int = 16,
    depth: int = 2,
    modes: Any = (6, 6),
    query_hidden_dim: int = 32,
    activation: str = "gelu",
) -> Any:
    """Build a spectral-grid encoder with explicit k-query conditioning."""

    torch, nn = require_torch("fno2d_query")
    in_shape = shape_tuple(input_shape, name="input_shape")
    out_shape = shape_tuple(output_shape, name="output_shape")
    if len(in_shape) == 2:
        in_channels = 1
    elif len(in_shape) == 3:
        in_channels = int(in_shape[0])
    else:
        raise ValueError(
            "fno2d_query input_shape must be (height, width) or (channels, height, width)"
        )
    q_dim = int(k_dim)
    model_width = int(width)
    n_layers = int(depth)
    modes_y, modes_x = shape_tuple(modes, name="modes")
    query_hidden = int(query_hidden_dim)
    if min(q_dim, model_width, n_layers, query_hidden) <= 0:
        raise ValueError("fno2d_query dimensions must be positive")
    activation_layer = nn.GELU if activation == "gelu" else nn.ReLU

    class QuerySpectralConv2d(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            scale = 1.0 / max(float(model_width * model_width), 1.0)
            self.weight = nn.Parameter(
                scale * torch.randn(model_width, model_width, modes_y, modes_x, dtype=torch.cfloat)
            )

        def forward(self, x: Any) -> Any:
            batch, _, height, width_in = x.shape
            x_ft = torch.fft.rfft2(x)
            out_ft = torch.zeros(
                batch,
                model_width,
                height,
                width_in // 2 + 1,
                dtype=x_ft.dtype,
                device=x.device,
            )
            keep_y = min(modes_y, height)
            keep_x = min(modes_x, width_in // 2 + 1)
            out_ft[:, :, :keep_y, :keep_x] = torch.einsum(
                "bixy,ioxy->boxy",
                x_ft[:, :, :keep_y, :keep_x],
                self.weight[:, :, :keep_y, :keep_x],
            )
            return torch.fft.irfft2(out_ft, s=(height, width_in))

    class QueryFNOBlock(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.spectral = QuerySpectralConv2d()
            self.pointwise = nn.Conv2d(model_width, model_width, kernel_size=1)
            self.act = activation_layer()

        def forward(self, x: Any) -> Any:
            return self.act(self.spectral(x) + self.pointwise(x))

    class FNO2DQuery(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.input_shape = in_shape
            self.output_shape = out_shape
            self.k_dim = q_dim
            self.lift = nn.Conv2d(in_channels, model_width, kernel_size=1)
            self.blocks = nn.Sequential(*[QueryFNOBlock() for _ in range(n_layers)])
            self.pool = nn.AdaptiveAvgPool2d(1)
            self.query_encoder = nn.Sequential(
                nn.Linear(q_dim, query_hidden),
                activation_layer(),
                nn.Linear(query_hidden, model_width),
                nn.Sigmoid(),
            )
            self.head = nn.Sequential(
                nn.Linear(model_width * 2, query_hidden),
                activation_layer(),
                nn.Linear(query_hidden, numel(out_shape)),
            )

        def forward(self, structure: Any, k_coordinate: Any | None = None) -> Any:
            if isinstance(structure, dict):
                k_coordinate = structure["k_coordinate"]
                structure = structure["structure"]
            if k_coordinate is None:
                raise ValueError("fno2d_query requires k_coordinate")
            if structure.ndim == 3:
                structure = structure.unsqueeze(1)
            grid_features = self.blocks(self.lift(structure))
            pooled = self.pool(grid_features).flatten(start_dim=1)
            query_gate = self.query_encoder(k_coordinate.reshape(k_coordinate.shape[0], -1))
            fused = torch.cat([pooled, pooled * query_gate], dim=1)
            return self.head(fused).reshape(structure.shape[0], *self.output_shape)

    FNO2DQuery.__phc2d_architecture_module__ = "phc2d.models.baselines"
    return FNO2DQuery()

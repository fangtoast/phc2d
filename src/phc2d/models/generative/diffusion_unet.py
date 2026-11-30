"""Diffusion unet model construction."""

from __future__ import annotations

from typing import Any

from phc2d.models._field_common import _group_count, _torch
from phc2d.models.generative.grid import _validate_image_shape


def _sinusoidal_embedding(timestep: Any, *, dimension: int, torch: Any) -> Any:
    values = timestep.float().reshape(-1, 1)
    half = max(1, int(dimension) // 2)
    scale = torch.exp(
        -torch.log(torch.tensor(10000.0, device=values.device))
        * torch.arange(half, device=values.device, dtype=values.dtype)
        / max(half - 1, 1)
    )
    angles = values * scale.reshape(1, -1)
    embedding = torch.cat((torch.sin(angles), torch.cos(angles)), dim=1)
    if embedding.shape[1] < int(dimension):
        embedding = torch.nn.functional.pad(embedding, (0, int(dimension) - embedding.shape[1]))
    return embedding[:, : int(dimension)]


def _build_diffusion_unet(
    *,
    input_shape: Any,
    condition_dim: int,
    base_channels: int,
    depth: int,
    time_embedding_dim: int,
    use_attention: bool,
    use_fourier: bool,
    periodic: bool,
    output_activation: str,
) -> Any:
    torch, nn = _torch()
    input_channels, height, width = _validate_image_shape(input_shape)
    if int(depth) < 1:
        raise ValueError("depth must be positive")
    divisor = 2 ** max(int(depth) - 1, 0)
    if height % divisor or width % divisor:
        raise ValueError("input height and width must be divisible by 2**(depth-1)")
    if int(condition_dim) <= 0 or int(base_channels) <= 0:
        raise ValueError("condition_dim and base_channels must be positive")

    class SpatialConv(nn.Module):
        def __init__(self, channels_in: int, channels_out: int, kernel_size: int = 3, stride: int = 1):
            super().__init__()
            self.padding = int(kernel_size) // 2
            self.periodic = bool(periodic)
            self.conv = nn.Conv2d(
                channels_in,
                channels_out,
                kernel_size,
                stride=stride,
                padding=0 if self.periodic else self.padding,
            )

        def forward(self, values: Any) -> Any:
            if self.periodic and self.padding:
                values = torch.nn.functional.pad(values, (self.padding,) * 4, mode="circular")
            return self.conv(values)

    class ResidualBlock(nn.Module):
        def __init__(self, channels_in: int, channels_out: int, embedding_dim: int):
            super().__init__()
            self.conv1 = SpatialConv(channels_in, channels_out)
            self.conv2 = SpatialConv(channels_out, channels_out)
            self.norm1 = nn.GroupNorm(_group_count(channels_out), channels_out)
            self.norm2 = nn.GroupNorm(_group_count(channels_out), channels_out)
            self.time_projection = nn.Linear(embedding_dim, channels_out)
            self.condition_projection = nn.Linear(int(embedding_dim), channels_out)
            self.skip = nn.Conv2d(channels_in, channels_out, 1) if channels_in != channels_out else nn.Identity()

        def forward(self, values: Any, time_embedding: Any, condition_embedding: Any) -> Any:
            hidden = self.norm1(self.conv1(values))
            hidden = hidden + self.time_projection(time_embedding)[:, :, None, None]
            hidden = hidden + self.condition_projection(condition_embedding)[:, :, None, None]
            hidden = torch.nn.functional.gelu(hidden)
            hidden = self.norm2(self.conv2(hidden))
            return torch.nn.functional.gelu(hidden + self.skip(values))

    class AttentionBlock(nn.Module):
        def __init__(self, channels: int):
            super().__init__()
            self.norm = nn.GroupNorm(_group_count(channels), channels)
            self.qkv = nn.Conv2d(channels, channels * 3, 1)
            self.projection = nn.Conv2d(channels, channels, 1)
            self.scale = float(channels) ** -0.5

        def forward(self, values: Any) -> Any:
            batch, channels, height_value, width_value = values.shape
            q, k, v = self.qkv(self.norm(values)).reshape(batch, 3, channels, -1).unbind(1)
            weights = torch.softmax(torch.einsum("bcn,bcm->bnm", q, k) * self.scale, dim=-1)
            mixed = torch.einsum("bnm,bcm->bcn", weights, v).reshape(batch, channels, height_value, width_value)
            return values + self.projection(mixed)

    class FourierResidualBlock(nn.Module):
        def __init__(self, channels: int, modes: int = 8):
            super().__init__()
            self.modes = int(modes)
            self.projection = nn.Conv2d(channels, channels, 1)
            self.gate = nn.Parameter(torch.zeros(()))

        def forward(self, values: Any) -> Any:
            height_value, width_value = values.shape[-2:]
            spectrum = torch.fft.rfft2(values, norm="ortho")
            rows = min(self.modes, height_value)
            cols = min(self.modes, spectrum.shape[-1])
            mask = torch.zeros(spectrum.shape[-2:], device=values.device, dtype=values.dtype)
            mask[:rows, :cols] = 1.0
            mask[-rows:, :cols] = 1.0
            filtered = torch.fft.irfft2(spectrum * mask, s=(height_value, width_value), norm="ortho")
            return values + self.gate * self.projection(filtered)

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            widths = [int(base_channels) * (2**index) for index in range(int(depth))]
            self.input_shape = (input_channels, height, width)
            self.condition_dim = int(condition_dim)
            self.periodic = bool(periodic)
            self.prediction_type = "epsilon"
            self.time_embedding = nn.Sequential(
                nn.Linear(int(time_embedding_dim), int(time_embedding_dim) * 4),
                nn.GELU(),
                nn.Linear(int(time_embedding_dim) * 4, int(time_embedding_dim)),
            )
            self.condition_embedding = nn.Sequential(
                nn.Linear(int(condition_dim), int(time_embedding_dim)),
                nn.GELU(),
                nn.Linear(int(time_embedding_dim), int(time_embedding_dim)),
            )
            self.input_projection = SpatialConv(input_channels, widths[0])
            self.encoder = nn.ModuleList()
            self.downsample = nn.ModuleList()
            current = widths[0]
            for index, stage_width in enumerate(widths):
                self.encoder.append(
                    nn.ModuleList(
                        [
                            ResidualBlock(current, stage_width, int(time_embedding_dim)),
                            ResidualBlock(stage_width, stage_width, int(time_embedding_dim)),
                        ]
                    )
                )
                current = stage_width
                if index < len(widths) - 1:
                    self.downsample.append(SpatialConv(current, widths[index + 1], stride=2))
                    current = widths[index + 1]
            self.bottleneck = nn.ModuleList(
                [
                    ResidualBlock(current, current * 2, int(time_embedding_dim)),
                    ResidualBlock(current * 2, current * 2, int(time_embedding_dim)),
                ]
            )
            self.attention = AttentionBlock(current * 2) if use_attention else nn.Identity()
            self.fourier = FourierResidualBlock(current * 2) if use_fourier else nn.Identity()
            self.decoder = nn.ModuleList()
            self.upsample = nn.ModuleList()
            decoder_current = current * 2
            for stage_width in reversed(widths):
                self.upsample.append(nn.Conv2d(decoder_current, stage_width, 1))
                self.decoder.append(
                    nn.ModuleList(
                        [
                            ResidualBlock(stage_width * 2, stage_width, int(time_embedding_dim)),
                            ResidualBlock(stage_width, stage_width, int(time_embedding_dim)),
                        ]
                    )
                )
                decoder_current = stage_width
            self.output_projection = nn.Conv2d(decoder_current, input_channels, 1)
            self.output_activation = str(output_activation).lower()

        def forward(self, values: Any, timestep: Any, condition: Any) -> Any:
            if values.ndim != 4:
                raise ValueError("diffusion input must have shape (batch, channels, height, width)")
            if values.shape[1] != input_channels or values.shape[-2:] != (height, width):
                raise ValueError("diffusion input does not match configured input_shape")
            if condition is None:
                condition = torch.zeros((values.shape[0], int(condition_dim)), device=values.device, dtype=values.dtype)
            condition = condition.to(device=values.device, dtype=values.dtype)
            if condition.ndim != 2 or condition.shape[1] != int(condition_dim):
                raise ValueError("condition must have shape (batch, condition_dim)")
            timestep = torch.as_tensor(timestep, device=values.device).reshape(-1)
            if timestep.numel() == 1:
                timestep = timestep.expand(values.shape[0])
            if timestep.numel() != values.shape[0]:
                raise ValueError("timestep must be scalar or have one value per batch item")
            time_embedding = self.time_embedding(
                _sinusoidal_embedding(timestep, dimension=int(time_embedding_dim), torch=torch)
            )
            condition_embedding = self.condition_embedding(condition)
            hidden = self.input_projection(values)
            skips = []
            for index, blocks in enumerate(self.encoder):
                for block in blocks:
                    hidden = block(hidden, time_embedding, condition_embedding)
                skips.append(hidden)
                if index < len(self.downsample):
                    hidden = self.downsample[index](hidden)
            for block in self.bottleneck:
                hidden = block(hidden, time_embedding, condition_embedding)
            hidden = self.attention(hidden)
            hidden = self.fourier(hidden)
            for projection, blocks, skip in zip(self.upsample, self.decoder, reversed(skips)):
                hidden = torch.nn.functional.interpolate(hidden, size=skip.shape[-2:], mode="nearest")
                hidden = projection(hidden)
                hidden = torch.cat((hidden, skip), dim=1)
                for block in blocks:
                    hidden = block(hidden, time_embedding, condition_embedding)
            output = self.output_projection(hidden)
            if self.output_activation == "tanh":
                return torch.tanh(output)
            if self.output_activation == "sigmoid":
                return torch.sigmoid(output)
            return output

    Model.__phc2d_architecture_module__ = "phc2d.models.generative"
    return Model()


def build_standard_conditional_ddpm_grid(
    *,
    input_shape: Any = (1, 32, 32),
    condition_dim: int = 8,
    base_channels: int = 32,
    depth: int = 3,
    time_embedding_dim: int = 128,
    use_attention: bool = False,
    use_fourier: bool = False,
    output_activation: str = "identity",
    **_: Any,
) -> Any:
    return _build_diffusion_unet(
        input_shape=input_shape,
        condition_dim=condition_dim,
        base_channels=base_channels,
        depth=depth,
        time_embedding_dim=time_embedding_dim,
        use_attention=use_attention,
        use_fourier=use_fourier,
        periodic=False,
        output_activation=output_activation,
    )


def build_periodic_conditional_ddpm_grid(
    *,
    input_shape: Any = (1, 32, 32),
    condition_dim: int = 8,
    base_channels: int = 32,
    depth: int = 3,
    time_embedding_dim: int = 128,
    use_attention: bool = False,
    use_fourier: bool = False,
    output_activation: str = "identity",
    **_: Any,
) -> Any:
    return _build_diffusion_unet(
        input_shape=input_shape,
        condition_dim=condition_dim,
        base_channels=base_channels,
        depth=depth,
        time_embedding_dim=time_embedding_dim,
        use_attention=use_attention,
        use_fourier=use_fourier,
        periodic=True,
        output_activation=output_activation,
    )

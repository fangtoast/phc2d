"""Latent grid model construction."""

from __future__ import annotations

from typing import Any

from phc2d.models._field_common import _group_count, _torch
from phc2d.models.generative.grid import _validate_image_shape


def _build_grid_decoder(
    *,
    output_shape: tuple[int, int, int],
    condition_dim: int,
    latent_dim: int,
    base_channels: int,
    depth: int,
    torch: Any,
    nn: Any,
) -> Any:
    channels, height, width = output_shape
    divisor = 2 ** max(int(depth), 1)
    if height % divisor or width % divisor:
        raise ValueError("output height and width must be divisible by 2**depth")
    start_height, start_width = height // divisor, width // divisor
    start_channels = int(base_channels) * (2 ** max(int(depth) - 1, 0))

    class Decoder(nn.Module):
        def __init__(self):
            super().__init__()
            self.projection = nn.Linear(int(condition_dim) + int(latent_dim), start_channels * start_height * start_width)
            blocks = []
            current = start_channels
            for _ in range(max(int(depth), 1)):
                next_channels = max(int(base_channels), current // 2)
                blocks.extend(
                    [
                        nn.Conv2d(current, next_channels, 3, padding=1),
                        nn.GroupNorm(_group_count(next_channels), next_channels),
                        nn.GELU(),
                    ]
                )
                current = next_channels
            self.blocks = nn.Sequential(*blocks)
            self.head = nn.Conv2d(current, channels, 1)

        def logits(self, condition: Any, latent: Any) -> Any:
            hidden = self.projection(torch.cat((condition, latent), dim=1))
            hidden = hidden.reshape(condition.shape[0], start_channels, start_height, start_width)
            for index in range(max(int(depth), 1)):
                hidden = torch.nn.functional.interpolate(hidden, scale_factor=2, mode="nearest")
                hidden = self.blocks[index * 3 : index * 3 + 3](hidden)
            return self.head(hidden)

        def forward(self, condition: Any, latent: Any) -> Any:
            return torch.sigmoid(self.logits(condition, latent))

    return Decoder()


def build_conditional_vae_grid(
    *,
    input_shape: Any = (1, 32, 32),
    condition_dim: int = 8,
    latent_dim: int = 32,
    base_channels: int = 32,
    depth: int = 2,
    **_: Any,
) -> Any:
    torch, nn = _torch()
    output_shape = _validate_image_shape(input_shape)
    channels, height, width = output_shape
    divisor = 2 ** max(int(depth), 1)
    if height % divisor or width % divisor:
        raise ValueError("input height and width must be divisible by 2**depth")

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            layers = []
            current = channels
            for index in range(max(int(depth), 1)):
                next_channels = int(base_channels) * (2**index)
                layers.extend([nn.Conv2d(current, next_channels, 4, stride=2, padding=1), nn.GELU()])
                current = next_channels
            self.encoder = nn.Sequential(*layers)
            encoded_height, encoded_width = height // divisor, width // divisor
            self.encoded_size = current * encoded_height * encoded_width
            self.mu = nn.Linear(self.encoded_size + int(condition_dim), int(latent_dim))
            self.logvar = nn.Linear(self.encoded_size + int(condition_dim), int(latent_dim))
            self.decoder = _build_grid_decoder(
                output_shape=output_shape,
                condition_dim=int(condition_dim),
                latent_dim=int(latent_dim),
                base_channels=int(base_channels),
                depth=int(depth),
                torch=torch,
                nn=nn,
            )
            self.condition_dim = int(condition_dim)
            self.latent_dim = int(latent_dim)

        def encode(self, values: Any, condition: Any) -> tuple[Any, Any]:
            hidden = self.encoder(values).flatten(1)
            joined = torch.cat((hidden, condition), dim=1)
            return self.mu(joined), self.logvar(joined)

        def decode(self, latent: Any, condition: Any) -> Any:
            return self.decoder(condition, latent)

        def decode_logits(self, latent: Any, condition: Any) -> Any:
            return self.decoder.logits(condition, latent)

        def forward(self, values: Any, condition: Any, *, sample: bool = True, logits: bool = False) -> tuple[Any, Any, Any]:
            mu, logvar = self.encode(values, condition)
            latent = mu + torch.exp(0.5 * logvar) * torch.randn_like(mu) if sample else mu
            reconstruction = self.decode_logits(latent, condition) if logits else self.decode(latent, condition)
            return reconstruction, mu, logvar

        def sample(self, condition: Any, *, num_samples: int = 1) -> Any:
            expanded = condition.repeat_interleave(int(num_samples), dim=0)
            latent = torch.randn((expanded.shape[0], self.latent_dim), device=condition.device, dtype=condition.dtype)
            return self.decode(latent, expanded).reshape(condition.shape[0], int(num_samples), channels, height, width)

    Model.__phc2d_architecture_module__ = "phc2d.models.generative"
    return Model()


def build_conditional_gan_grid(
    *,
    input_shape: Any = (1, 32, 32),
    condition_dim: int = 8,
    latent_dim: int = 32,
    base_channels: int = 32,
    depth: int = 2,
    **_: Any,
) -> Any:
    torch, nn = _torch()
    output_shape = _validate_image_shape(input_shape)
    channels, height, width = output_shape
    decoder = _build_grid_decoder(
        output_shape=output_shape,
        condition_dim=int(condition_dim),
        latent_dim=int(latent_dim),
        base_channels=int(base_channels),
        depth=int(depth),
        torch=torch,
        nn=nn,
    )

    class Discriminator(nn.Module):
        def __init__(self):
            super().__init__()
            self.condition_projection = nn.Linear(int(condition_dim), height * width)
            self.features = nn.Sequential(
                nn.Conv2d(channels + 1, int(base_channels), 4, stride=2, padding=1),
                nn.LeakyReLU(0.2),
                nn.Conv2d(int(base_channels), int(base_channels) * 2, 4, stride=2, padding=1),
                nn.GroupNorm(_group_count(int(base_channels) * 2), int(base_channels) * 2),
                nn.LeakyReLU(0.2),
                nn.AdaptiveAvgPool2d(1),
            )
            self.head = nn.Linear(int(base_channels) * 2, 1)

        def forward(self, values: Any, condition: Any) -> Any:
            condition_map = self.condition_projection(condition).reshape(values.shape[0], 1, height, width)
            return self.head(self.features(torch.cat((values, condition_map), dim=1)).flatten(1)).squeeze(-1)

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.generator = decoder
            self.discriminator = Discriminator()
            self.latent_dim = int(latent_dim)

        def forward(self, condition: Any, latent: Any | None = None) -> Any:
            if latent is None:
                latent = torch.randn((condition.shape[0], self.latent_dim), device=condition.device, dtype=condition.dtype)
            return self.generator(condition, latent)

        def sample(self, condition: Any, *, num_samples: int = 1) -> Any:
            expanded = condition.repeat_interleave(int(num_samples), dim=0)
            latent = torch.randn((expanded.shape[0], self.latent_dim), device=condition.device, dtype=condition.dtype)
            return self.generator(expanded, latent).reshape(condition.shape[0], int(num_samples), channels, height, width)

    Model.__phc2d_architecture_module__ = "phc2d.models.generative"
    return Model()

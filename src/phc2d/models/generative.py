"""Generative model builders for inverse-design experiments."""

from __future__ import annotations

from typing import Any

from phc2d.models._field_common import _group_count, _torch


def _validate_image_shape(input_shape: Any) -> tuple[int, int, int]:
    shape = tuple(int(value) for value in input_shape)
    if len(shape) == 2:
        channels, height, width = 1, shape[0], shape[1]
    elif len(shape) == 3:
        channels, height, width = shape
    else:
        raise ValueError("input_shape must be (H, W) or (C, H, W)")
    if min(channels, height, width) <= 0:
        raise ValueError("input_shape dimensions must be positive")
    return channels, height, width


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

        def forward(self, condition: Any, latent: Any) -> Any:
            hidden = self.projection(torch.cat((condition, latent), dim=1))
            hidden = hidden.reshape(condition.shape[0], start_channels, start_height, start_width)
            for index in range(max(int(depth), 1)):
                hidden = torch.nn.functional.interpolate(hidden, scale_factor=2, mode="nearest")
                hidden = self.blocks[index * 3 : index * 3 + 3](hidden)
            return torch.sigmoid(self.head(hidden))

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

        def forward(self, values: Any, condition: Any, *, sample: bool = True) -> tuple[Any, Any, Any]:
            mu, logvar = self.encode(values, condition)
            latent = mu + torch.exp(0.5 * logvar) * torch.randn_like(mu) if sample else mu
            return self.decode(latent, condition), mu, logvar

        def sample(self, condition: Any, *, num_samples: int = 1) -> Any:
            expanded = condition.repeat_interleave(int(num_samples), dim=0)
            latent = torch.randn((expanded.shape[0], self.latent_dim), device=condition.device, dtype=condition.dtype)
            return self.decode(latent, expanded).reshape(condition.shape[0], int(num_samples), channels, height, width)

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

    return Model()


def build_mdn_parametric(
    *,
    condition_dim: int = 8,
    output_dim: int = 36,
    hidden_dim: int = 256,
    depth: int = 3,
    mixture_components: int = 8,
    **_: Any,
) -> Any:
    torch, nn = _torch()
    if min(int(condition_dim), int(output_dim), int(hidden_dim), int(mixture_components)) <= 0:
        raise ValueError("MDN dimensions must be positive")

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            layers = [nn.Linear(int(condition_dim), int(hidden_dim)), nn.GELU()]
            for _ in range(max(int(depth) - 1, 0)):
                layers.extend([nn.Linear(int(hidden_dim), int(hidden_dim)), nn.GELU()])
            self.backbone = nn.Sequential(*layers)
            self.means = nn.Linear(int(hidden_dim), int(mixture_components) * int(output_dim))
            self.log_scales = nn.Linear(int(hidden_dim), int(mixture_components) * int(output_dim))
            self.logits = nn.Linear(int(hidden_dim), int(mixture_components))
            self.output_dim = int(output_dim)
            self.mixture_components = int(mixture_components)

        def forward(self, condition: Any) -> dict[str, Any]:
            hidden = self.backbone(condition)
            batch = condition.shape[0]
            return {
                "means": self.means(hidden).reshape(batch, self.mixture_components, self.output_dim),
                "log_scales": self.log_scales(hidden).reshape(batch, self.mixture_components, self.output_dim).clamp(-8.0, 4.0),
                "logits": self.logits(hidden),
            }

        def sample(self, condition: Any, *, num_samples: int = 1) -> Any:
            params = self.forward(condition)
            components = torch.distributions.Categorical(logits=params["logits"]).sample((int(num_samples),)).transpose(0, 1)
            batch = condition.shape[0]
            indices = components.unsqueeze(-1).expand(batch, int(num_samples), self.output_dim)
            means = torch.gather(params["means"].unsqueeze(1).expand(batch, int(num_samples), self.mixture_components, self.output_dim), 2, indices.unsqueeze(2)).squeeze(2)
            scales = torch.exp(torch.gather(params["log_scales"].unsqueeze(1).expand(batch, int(num_samples), self.mixture_components, self.output_dim), 2, indices.unsqueeze(2)).squeeze(2))
            return means + scales * torch.randn_like(means)

    return Model()


def build_cinn_parametric(
    *,
    condition_dim: int = 8,
    output_dim: int = 36,
    hidden_dim: int = 256,
    depth: int = 6,
    **_: Any,
) -> Any:
    torch, nn = _torch()
    if int(output_dim) < 2 or int(depth) < 1:
        raise ValueError("cINN requires output_dim >= 2 and depth >= 1")
    split = int(output_dim) // 2
    other = int(output_dim) - split

    class Coupling(nn.Module):
        def __init__(self, swap: bool):
            super().__init__()
            self.swap = bool(swap)
            self.first_dim = other if self.swap else split
            self.second_dim = split if self.swap else other
            self.net = nn.Sequential(
                nn.Linear(self.first_dim + int(condition_dim), int(hidden_dim)),
                nn.GELU(),
                nn.Linear(int(hidden_dim), int(hidden_dim)),
                nn.GELU(),
                nn.Linear(int(hidden_dim), self.second_dim * 2),
            )

        def forward(self, values: Any, condition: Any, *, reverse: bool) -> tuple[Any, Any]:
            first, second = values[:, :split], values[:, split:]
            if self.swap:
                first, second = second, first
            scale, shift = self.net(torch.cat((first, condition), dim=1)).chunk(2, dim=1)
            scale = torch.tanh(scale)
            if reverse:
                transformed = (second - shift) * torch.exp(-scale)
                logdet = -scale.sum(dim=1)
            else:
                transformed = second * torch.exp(scale) + shift
                logdet = scale.sum(dim=1)
            joined = torch.cat((first, transformed), dim=1)
            if self.swap:
                joined = torch.cat((joined[:, self.first_dim:], joined[:, : self.first_dim]), dim=1)
            return joined, logdet

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.layers = nn.ModuleList([Coupling(index % 2 == 1) for index in range(int(depth))])
            self.output_dim = int(output_dim)

        def forward(self, values: Any, condition: Any) -> tuple[Any, Any]:
            hidden, logdet = values, torch.zeros(values.shape[0], device=values.device, dtype=values.dtype)
            for layer in self.layers:
                hidden, increment = layer(hidden, condition, reverse=False)
                logdet = logdet + increment
            return hidden, logdet

        def inverse(self, latent: Any, condition: Any) -> tuple[Any, Any]:
            hidden, logdet = latent, torch.zeros(latent.shape[0], device=latent.device, dtype=latent.dtype)
            for layer in reversed(self.layers):
                hidden, increment = layer(hidden, condition, reverse=True)
                logdet = logdet + increment
            return hidden, logdet

        def sample(self, condition: Any, *, num_samples: int = 1) -> Any:
            expanded = condition.repeat_interleave(int(num_samples), dim=0)
            latent = torch.randn((expanded.shape[0], self.output_dim), device=condition.device, dtype=condition.dtype)
            return self.inverse(latent, expanded)[0].reshape(condition.shape[0], int(num_samples), self.output_dim)

    return Model()

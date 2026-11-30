"""Parametric model construction."""

from __future__ import annotations

from typing import Any

from phc2d.models._field_common import _torch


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

    Model.__phc2d_architecture_module__ = "phc2d.models.generative"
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

    Model.__phc2d_architecture_module__ = "phc2d.models.generative"
    return Model()

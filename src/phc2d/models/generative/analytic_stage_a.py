"""Analytic full-cell direct and mode-conditioned inverse networks.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import (
    Any,
    Mapping,
)

FULL_CELL_STAGE_A_METHODS = (
    "direct_inverse_mlp",
    "single_mode_generator",
    "mixture_conditional_generator",
)


class AnalyticStageAModel:
    """Torch-lazy direct or mode-conditioned network with an unbounded output head."""

    def __init__(
        self,
        *,
        method: str,
        condition_dim: int,
        output_dim: int,
        hidden_dim: int,
        depth: int,
        latent_dim: int,
        mode_count: int,
        torch: Any,
    ) -> None:
        if method not in FULL_CELL_STAGE_A_METHODS:
            raise ValueError(f"Unknown full-cell Stage-A method: {method}")
        self.method = method
        self.condition_dim = int(condition_dim)
        self.output_dim = int(output_dim)
        self.hidden_dim = int(hidden_dim)
        self.depth = int(depth)
        self.latent_dim = 0 if method == "direct_inverse_mlp" else int(latent_dim)
        self.mode_count = 1 if method != "mixture_conditional_generator" else int(mode_count)
        nn = torch.nn
        if method == "direct_inverse_mlp":
            layers: list[Any] = []
            for layer_index in range(max(1, self.depth)):
                layers.append(
                    nn.Linear(
                        self.condition_dim if layer_index == 0 else self.hidden_dim,
                        self.hidden_dim,
                    )
                )
                layers.append(nn.GELU())
            layers.append(nn.Linear(self.hidden_dim, self.output_dim))
            self.direct = nn.Sequential(*layers)
            self.condition_encoder = None
            self.mode_embedding = None
            self.decoder = None
        else:
            self.direct = None
            self.condition_encoder = nn.Sequential(
                nn.Linear(self.condition_dim, self.hidden_dim),
                nn.GELU(),
                nn.Linear(self.hidden_dim, self.hidden_dim),
                nn.GELU(),
            )
            self.mode_embedding = nn.Embedding(self.mode_count, self.hidden_dim)
            decoder_layers: list[Any] = []
            decoder_input = self.hidden_dim * 2 + self.latent_dim
            for layer_index in range(max(1, self.depth)):
                decoder_layers.append(
                    nn.Linear(
                        decoder_input if layer_index == 0 else self.hidden_dim,
                        self.hidden_dim,
                    )
                )
                decoder_layers.append(nn.GELU())
            decoder_layers.append(nn.Linear(self.hidden_dim, self.output_dim))
            self.decoder = nn.Sequential(*decoder_layers)

    def to(self, device: Any) -> "AnalyticStageAModel":
        for module in self._modules():
            module.to(device)
        return self

    def train(self) -> None:
        for module in self._modules():
            module.train()

    def eval(self) -> None:
        for module in self._modules():
            module.eval()

    def _modules(self) -> list[Any]:
        return [
            module
            for module in (self.direct, self.condition_encoder, self.mode_embedding, self.decoder)
            if module is not None
        ]

    def parameters(self) -> list[Any]:
        return [parameter for module in self._modules() for parameter in module.parameters()]

    def reconstruct(self, condition: Any, *, torch: Any) -> Any:
        if self.direct is not None:
            return self.direct(condition)
        encoded = self.condition_encoder(condition)
        batch = int(condition.shape[0])
        mode_ids = torch.arange(batch, device=condition.device, dtype=torch.long) % self.mode_count
        mode = self.mode_embedding(mode_ids)
        noise = torch.zeros((batch, self.latent_dim), device=condition.device, dtype=condition.dtype)
        return self.decoder(torch.cat([encoded, mode, noise], dim=1))

    def state_dict(self) -> dict[str, Any]:
        return {name: module.state_dict() for name, module in self._named_modules().items()}

    def load_state_dict(self, state: Mapping[str, Any]) -> None:
        for name, module in self._named_modules().items():
            module.load_state_dict(dict(state[name]))

    def _named_modules(self) -> dict[str, Any]:
        return {
            name: module
            for name, module in (
                ("direct", self.direct),
                ("condition_encoder", self.condition_encoder),
                ("mode_embedding", self.mode_embedding),
                ("decoder", self.decoder),
            )
            if module is not None
        }


def model_parameters(*, method: str, condition_dim: int, output_dim: int,
                     overrides: Mapping[str, Any]) -> dict[str, Any]:
    """Resolve dimensions identically in preflight, training and saved model arguments."""
    direct = method == "direct_inverse_mlp"
    return {
        "method": method,
        "condition_dim": condition_dim,
        "output_dim": output_dim,
        "hidden_dim": int(overrides.get("hidden_dim", 512)),
        "depth": int(overrides.get("depth", 2 if direct else 4)),
        "latent_dim": int(overrides.get("latent_dim", 0 if direct else 32)),
        "mode_count": int(overrides.get("mode_count", 4 if method == "mixture_conditional_generator" else 1)),
    }

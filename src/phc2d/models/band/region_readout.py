"""Wavevector-conditioned readout from a periodic operator's spatial features."""

from __future__ import annotations

from typing import Any


def make_region_readout(
    *, torch: Any, nn: Any, functional: Any, latent_dim: int,
    output_shape: tuple[int, int], k_points: Any, grid: Any, mode: str,
    hidden_dim: int, band_embedding_dim: int, frequencies: Any, heads: int,
) -> Any:
    """Build a mean-token MLP or query-to-token attention readout.

    Spatial pooling uses a fixed partition. Spectral pooling instead uses the
    magnitude of the spatial Fourier transform, which is invariant to integer
    periodic shifts when its input features are translation equivariant.
    """
    n_points, n_bands = output_shape
    region_grid = tuple(int(x) for x in grid)
    freqs = tuple(float(x) for x in frequencies)
    if (mode not in {"mean", "attention", "spectral_attention"} or len(region_grid) != 2
            or min(region_grid) <= 0 or hidden_dim <= 0 or band_embedding_dim <= 0
            or heads <= 0 or hidden_dim % heads or not freqs or min(freqs) <= 0):
        raise ValueError("invalid region-query configuration")

    class RegionReadout(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            default = (torch.empty((0, 2), dtype=torch.float32) if k_points is None
                       else torch.as_tensor(k_points, dtype=torch.float32))
            if default.ndim != 2 or default.shape[-1] != 2:
                raise ValueError("k_points must have shape (n_k_points, 2)")
            if default.numel() and default.shape[0] != n_points:
                raise ValueError("default k_points count differs from output_shape")
            self.register_buffer("default_k_points", default.contiguous(), persistent=True)
            self.band_embedding = nn.Embedding(n_bands, band_embedding_dim)
            self.query_encoder = nn.Sequential(
                nn.Linear(2 + 4 * len(freqs) + band_embedding_dim, hidden_dim),
                nn.GELU(), nn.Linear(hidden_dim, hidden_dim),
            )
            self.token_encoder = nn.Sequential(
                nn.Linear(latent_dim, hidden_dim), nn.GELU(), nn.Linear(hidden_dim, hidden_dim),
            )
            self.attention = (nn.MultiheadAttention(hidden_dim, heads, batch_first=True)
                              if mode in {"attention", "spectral_attention"} else None)
            # Four dense layers match multi-head attention's Q/K/V/output parameter count.
            self.mean_mlp = (nn.Sequential(
                nn.Linear(hidden_dim, hidden_dim), nn.GELU(),
                nn.Linear(hidden_dim, hidden_dim), nn.GELU(),
                nn.Linear(hidden_dim, hidden_dim), nn.GELU(),
                nn.Linear(hidden_dim, hidden_dim),
            ) if mode == "mean" else None)
            self.norm = nn.LayerNorm(hidden_dim)
            self.predictor = nn.Sequential(
                nn.Linear(hidden_dim, hidden_dim), nn.GELU(), nn.Linear(hidden_dim, 1),
            )

        def forward(self, features: Any, points: Any | None = None) -> Any:
            resolved = self.default_k_points if points is None else points
            resolved = torch.as_tensor(resolved, dtype=features.dtype, device=features.device)
            if resolved.ndim != 2 or resolved.shape[-1] != 2 or not resolved.numel():
                raise ValueError("region-query head requires nonempty k_points with shape (n,2)")
            encoded = [resolved]
            for freq in freqs:
                angles = 2 * torch.pi * freq * resolved
                encoded.extend((torch.sin(angles), torch.cos(angles)))
            k_features = torch.cat(encoded, dim=-1)
            bands = self.band_embedding(torch.arange(n_bands, device=features.device))
            point_grid = k_features[:, None, :].expand(-1, n_bands, -1)
            band_grid = bands[None, :, :].expand(resolved.shape[0], -1, -1)
            query = self.query_encoder(torch.cat((point_grid, band_grid), dim=-1))
            query = query.reshape(1, -1, query.shape[-1]).expand(features.shape[0], -1, -1)
            source = (torch.fft.fft2(features, dim=(-2, -1), norm="ortho").abs()
                      if mode == "spectral_attention" else features)
            tokens = functional.adaptive_avg_pool2d(source, region_grid).flatten(2).transpose(1, 2)
            tokens = self.token_encoder(tokens)
            if self.attention is None:
                context = self.mean_mlp(tokens.mean(dim=1, keepdim=True))
            else:
                context, _ = self.attention(query, tokens, tokens, need_weights=False)
            prediction = self.predictor(self.norm(query + context)).squeeze(-1)
            return prediction.reshape(features.shape[0], resolved.shape[0], n_bands)

    return RegionReadout()

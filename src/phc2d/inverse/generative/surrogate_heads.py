"""Unified surrogate guidance heads and zero-leakage OOD splits for PhysLaw-Diff benchmarks.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np

from phc2d.data.periodic_geometry import periodic_winding_rank


def classify_winding_family(mask: np.ndarray) -> tuple[int, int]:
    """Return torus winding-rank pair ``(r_material, r_air)`` for a binary cell."""
    binary = np.asarray(mask) > 0.5
    if binary.ndim != 2:
        raise ValueError(f"Expected 2D binary mask, got shape {binary.shape}")
    return (int(periodic_winding_rank(binary)), int(periodic_winding_rank(~binary)))


def _deterministic_split(
    indices: np.ndarray,
    *,
    val_fraction: float,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    if not 0.0 < val_fraction < 1.0:
        raise ValueError(f"val_fraction must be in (0, 1), got {val_fraction}")
    arr = np.asarray(indices, dtype=np.int64)
    if len(arr) < 2:
        raise ValueError("Need at least 2 samples to split train/val")
    rng = np.random.default_rng(seed)
    perm = rng.permutation(arr)
    n_val = max(1, int(round(val_fraction * len(arr))))
    if n_val >= len(arr):
        n_val = len(arr) - 1
    return np.sort(perm[n_val:]), np.sort(perm[:n_val])


def build_unseen_geometry_split(
    masks: np.ndarray,
    *,
    train_families: Sequence[tuple[int, int]] = ((2, 0),),
    val_fraction: float = 0.15,
    seed: int = 20261228,
) -> dict[str, Any]:
    """Split binary cells strictly by periodic winding-rank family ``(r_mat, r_air)``.

    Guarantees zero non-``train_families`` samples enter ``train_idx`` or ``val_idx``.
    """
    arr = np.asarray(masks)
    if arr.ndim != 3:
        raise ValueError(f"Expected masks with shape (N, H, W), got {arr.shape}")
    allowed = {tuple(int(v) for v in fam) for fam in train_families}
    if not allowed:
        raise ValueError("train_families must be nonempty")

    families = [classify_winding_family(arr[i]) for i in range(len(arr))]
    in_domain = np.asarray([i for i, fam in enumerate(families) if fam in allowed], dtype=np.int64)
    heldout = np.asarray([i for i, fam in enumerate(families) if fam not in allowed], dtype=np.int64)
    if len(in_domain) < 2:
        raise ValueError(f"Too few in-domain samples ({len(in_domain)}) for train_families={sorted(allowed)}")

    train_idx, val_idx = _deterministic_split(in_domain, val_fraction=val_fraction, seed=seed)
    assert all(families[i] in allowed for i in train_idx)
    assert all(families[i] in allowed for i in val_idx)
    assert all(families[i] not in allowed for i in heldout)
    return {
        "train_idx": train_idx,
        "val_idx": val_idx,
        "ood_idx": heldout,
        "families": families,
        "train_families": sorted(allowed),
        "heldout_families": sorted({families[i] for i in heldout}),
    }


def build_unseen_task_split(
    band_ids: Sequence[int] | np.ndarray,
    *,
    heldout_bands: Sequence[int],
    val_fraction: float = 0.15,
    seed: int = 20261228,
) -> dict[str, Any]:
    """Split samples strictly by band-pair index for cross-band zero-shot generalization.

    Guarantees zero ``heldout_bands`` labels enter ``train_idx`` or ``val_idx``.
    """
    bands = np.asarray(band_ids, dtype=np.int64)
    if bands.ndim != 1 or len(bands) == 0:
        raise ValueError(f"Expected nonempty 1D band_ids, got shape {bands.shape}")
    excluded = {int(b) for b in heldout_bands}
    if not excluded:
        raise ValueError("heldout_bands must be nonempty")

    in_domain = np.flatnonzero(~np.isin(bands, list(excluded)))
    heldout = np.flatnonzero(np.isin(bands, list(excluded)))
    if len(in_domain) < 2:
        raise ValueError(f"Too few in-domain samples ({len(in_domain)}) after excluding {sorted(excluded)}")

    train_idx, val_idx = _deterministic_split(in_domain, val_fraction=val_fraction, seed=seed)
    assert not np.isin(bands[train_idx], list(excluded)).any()
    assert not np.isin(bands[val_idx], list(excluded)).any()
    assert np.isin(bands[heldout], list(excluded)).all()
    return {
        "train_idx": train_idx,
        "val_idx": val_idx,
        "ood_idx": heldout,
        "train_bands": sorted({int(b) for b in bands[in_domain]}),
        "heldout_bands": sorted(excluded),
    }


def build_periodic_gap_resnet(base_channels: int = 48, *, in_channels: int = 1) -> Any:
    """Build ``PeriodicGapResNet`` compatible with EXP-INV-897 ``cnn{1..4}.pt`` checkpoints."""
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    class CircularResBlock(nn.Module):
        def __init__(self, channels: int) -> None:
            super().__init__()
            self.norm1 = nn.GroupNorm(8, channels)
            self.conv1 = nn.Conv2d(channels, channels, kernel_size=3, padding=1, padding_mode="circular")
            self.norm2 = nn.GroupNorm(8, channels)
            self.conv2 = nn.Conv2d(channels, channels, kernel_size=3, padding=1, padding_mode="circular")

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            h = self.conv1(F.silu(self.norm1(x)))
            h = self.conv2(F.silu(self.norm2(h)))
            return x + h

    class PeriodicGapResNet(nn.Module):
        def __init__(self, width: int = 48) -> None:
            super().__init__()
            c1, c2, c3 = width, width * 2, width * 4
            self.stem = nn.Conv2d(int(in_channels), c1, kernel_size=3, padding=1, padding_mode="circular")
            self.block1 = CircularResBlock(c1)
            self.down1 = nn.Conv2d(c1, c2, kernel_size=3, stride=2, padding=1, padding_mode="circular")
            self.block2 = CircularResBlock(c2)
            self.down2 = nn.Conv2d(c2, c3, kernel_size=3, stride=2, padding=1, padding_mode="circular")
            self.block3 = CircularResBlock(c3)
            self.down3 = nn.Conv2d(c3, c3, kernel_size=3, stride=2, padding=1, padding_mode="circular")
            self.block4 = CircularResBlock(c3)
            self.norm_out = nn.GroupNorm(8, c3)
            self.head = nn.Sequential(
                nn.Linear(c3 * 2 + 2, 128),
                nn.SiLU(),
                nn.Linear(128, 2),
            )

        def forward(self, u: torch.Tensor) -> torch.Tensor:
            if u.ndim == 3:
                u = u.unsqueeze(1)
            fill = u[:, 0:1].mean(dim=(-2, -1))
            air = 1.0 - fill
            fill_feats = torch.cat([air, air * air], dim=1)
            h = self.block1(self.stem(u))
            h = self.block2(self.down1(h))
            h = self.block3(self.down2(h))
            h = F.silu(self.norm_out(self.block4(self.down3(h))))
            avg_p = h.mean(dim=(-2, -1))
            max_p = h.amax(dim=(-2, -1))
            return self.head(torch.cat([avg_p, max_p, fill_feats], dim=1))

    return PeriodicGapResNet(width=int(base_channels))


def _wrap_center_width_output(backbone: Any) -> Any:
    """Flatten repository ``(B, 1, 2)`` Full-Wh heads to ``(B, 2)`` ``(center, width)``."""
    import torch.nn as nn

    class CenterWidthAdapter(nn.Module):
        def __init__(self, inner: Any) -> None:
            super().__init__()
            self.inner = inner

        def forward(self, u: Any) -> Any:
            if u.ndim == 3:
                u = u.unsqueeze(1)
            return self.inner(u).reshape(u.shape[0], 2)

    return CenterWidthAdapter(backbone)


def build_periodic_convnext_head(
    *,
    grid_shape: tuple[int, int],
    stage_dims: tuple[int, int, int] = (48, 96, 192),
    stage_depths: tuple[int, int, int] = (2, 2, 3),
    stem_stride: int = 4,
    kernel_size: int = 7,
    drop_path: float = 0.05,
    in_channels: int = 1,
) -> Any:
    """Wrap repository ``convnext_band_v1`` with circular padding for ``(center, width)`` prediction."""
    from phc2d.models.band.convnext import build_convnext_band_v1

    h, w = (int(v) for v in grid_shape)
    backbone = build_convnext_band_v1(
        input_shape=(int(in_channels), h, w),
        output_shape=(1, 2),
        stage_dims=stage_dims,
        stage_depths=stage_depths,
        stem_stride=stem_stride,
        kernel_size=kernel_size,
        drop_path=drop_path,
        padding_mode="circular",
    )
    return _wrap_center_width_output(backbone)


def build_periodic_fno_torch_head(
    *,
    grid_shape: tuple[int, int],
    width: int = 48,
    depth: int = 4,
    modes: tuple[int, int] = (12, 12),
    in_channels: int = 1,
) -> Any:
    """Build a pure-PyTorch periodic 2D Fourier Neural Operator for ``(center, width)`` prediction.

    Implements the standard Li et al. (2021) spectral convolution layers using ``torch.fft.rfft2``
    on periodic unit cells with ``1x1`` pointwise bypasses and full autograd support.
    """
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    _ = grid_shape  # FNO layers are resolution-independent on periodic grids
    m1, m2 = (int(v) for v in modes)
    w = int(width)

    class SpectralConv2d(nn.Module):
        def __init__(self, channels: int, modes1: int, modes2: int) -> None:
            super().__init__()
            self.channels = channels
            self.modes1 = modes1
            self.modes2 = modes2
            scale = 1.0 / (channels * channels)
            self.w_pos = nn.Parameter(scale * torch.randn(channels, channels, modes1, modes2, dtype=torch.cfloat))
            self.w_neg = nn.Parameter(scale * torch.randn(channels, channels, modes1, modes2, dtype=torch.cfloat))

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            b, c, h, ww = x.shape
            x_ft = torch.fft.rfft2(x.float())
            m1_eff = min(self.modes1, h // 2)
            m2_eff = min(self.modes2, ww // 2 + 1)
            out_ft = torch.zeros_like(x_ft)
            out_ft[:, :, :m1_eff, :m2_eff] = torch.einsum(
                "bixy,ioxy->boxy", x_ft[:, :, :m1_eff, :m2_eff], self.w_pos[:, :, :m1_eff, :m2_eff]
            )
            out_ft[:, :, -m1_eff:, :m2_eff] = torch.einsum(
                "bixy,ioxy->boxy", x_ft[:, :, -m1_eff:, :m2_eff], self.w_neg[:, :, :m1_eff, :m2_eff]
            )
            return torch.fft.irfft2(out_ft, s=(h, ww)).to(dtype=x.dtype)

    class PeriodicFNO2dGapHead(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.lift = nn.Conv2d(int(in_channels), w, kernel_size=1)
            self.spectral = nn.ModuleList([SpectralConv2d(w, m1, m2) for _ in range(int(depth))])
            self.bypass = nn.ModuleList([nn.Conv2d(w, w, kernel_size=1) for _ in range(int(depth))])
            self.norms = nn.ModuleList([nn.GroupNorm(8, w) for _ in range(int(depth))])
            self.head = nn.Sequential(
                nn.Linear(w * 2 + 2, 128),
                nn.SiLU(),
                nn.Linear(128, 2),
            )

        def forward(self, u: Any) -> Any:
            if u.ndim == 3:
                u = u.unsqueeze(1)
            fill = u[:, 0:1].mean(dim=(-2, -1))
            air = 1.0 - fill
            fill_feats = torch.cat([air, air * air], dim=1)
            h = self.lift(u)
            for sc, bp, nm in zip(self.spectral, self.bypass, self.norms, strict=True):
                h = F.gelu(nm(sc(h) + bp(h)))
            avg_p = h.mean(dim=(-2, -1))
            max_p = h.amax(dim=(-2, -1))
            return self.head(torch.cat([avg_p, max_p, fill_feats], dim=1))

    return PeriodicFNO2dGapHead()


def build_periodic_fno_head(
    *,
    grid_shape: tuple[int, int],
    width: int = 48,
    depth: int = 4,
    modes: tuple[int, int] = (12, 12),
    in_channels: int = 1,
) -> Any:
    """Wrap repository ``official_fno_band_v1`` for ``(center, width)`` prediction.

    Requires optional dependency ``neuraloperator==2.0.0`` (``phc2d[official]``).
    """
    from phc2d.models.band.neuraloperator import build_official_fno_band_v1

    h, w = (int(v) for v in grid_shape)
    backbone = build_official_fno_band_v1(
        input_shape=(int(in_channels), h, w),
        output_shape=(1, 2),
        width=int(width),
        depth=int(depth),
        modes=modes,
    )
    return _wrap_center_width_output(backbone)


def build_periodic_vit_head(
    *,
    grid_shape: tuple[int, int],
    patch_size: int = 8,
    embed_dim: int = 192,
    depth: int = 4,
    num_heads: int = 6,
    mlp_ratio: float = 3.0,
    dropout: float = 0.05,
    in_channels: int = 1,
) -> Any:
    """Build a compact periodic Vision Transformer for ``(center, width)`` prediction.

    Uses periodic ``cos/sin`` 2D positional encodings on the torus so shifting a cell
    by a patch multiple preserves the spatial frequency geometry without hard boundaries.
    """
    import math
    import torch
    import torch.nn as nn

    h, w = (int(v) for v in grid_shape)
    p = int(patch_size)
    if h % p or w % p:
        raise ValueError(f"grid_shape {(h, w)} must be divisible by patch_size {p}")
    gh, gw = h // p, w // p
    n_tokens = gh * gw

    class PeriodicViTGapHead(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.patch_embed = nn.Conv2d(int(in_channels), int(embed_dim), kernel_size=p, stride=p)
            # Periodic 2D Fourier positional encoding (fixed torus basis, 4 dims -> embed_dim)
            yy, xx = torch.meshgrid(
                torch.arange(gh, dtype=torch.float32) / gh,
                torch.arange(gw, dtype=torch.float32) / gw,
                indexing="ij",
            )
            ang_y = 2.0 * math.pi * yy
            ang_x = 2.0 * math.pi * xx
            fourier = torch.stack([ang_y.sin(), ang_y.cos(), ang_x.sin(), ang_x.cos()], dim=-1)
            self.register_buffer("pos_fourier", fourier.reshape(1, n_tokens, 4))
            self.pos_proj = nn.Linear(4, int(embed_dim))
            layer = nn.TransformerEncoderLayer(
                d_model=int(embed_dim),
                nhead=int(num_heads),
                dim_feedforward=int(embed_dim * mlp_ratio),
                dropout=float(dropout),
                activation="gelu",
                batch_first=True,
                norm_first=True,
            )
            self.encoder = nn.TransformerEncoder(layer, num_layers=int(depth))
            self.norm = nn.LayerNorm(int(embed_dim))
            self.head = nn.Sequential(
                nn.Linear(int(embed_dim) * 2 + 2, 128),
                nn.SiLU(),
                nn.Linear(128, 2),
            )

        def forward(self, u: Any) -> Any:
            if u.ndim == 3:
                u = u.unsqueeze(1)
            fill = u[:, 0:1].mean(dim=(-2, -1))
            air = 1.0 - fill
            fill_feats = torch.cat([air, air * air], dim=1)
            tokens = self.patch_embed(u).flatten(2).transpose(1, 2)
            tokens = tokens + self.pos_proj(self.pos_fourier.to(dtype=tokens.dtype))
            tokens = self.norm(self.encoder(tokens))
            avg_p = tokens.mean(dim=1)
            max_p = tokens.amax(dim=1)
            return self.head(torch.cat([avg_p, max_p, fill_feats], dim=1))

    return PeriodicViTGapHead()


def build_band_conditioned_input(u: Any, band_id: int, *, num_bands: int) -> Any:
    """Append constant spatial channels encoding normalized band index and fill fraction.

    Allows any spatial backbone (ResNet / ConvNeXt / FNO) to condition on band pair ``b``
    and extrapolate to unseen band pairs without per-band lookup tables.
    """
    import torch

    if num_bands < 1 or not 1 <= band_id <= num_bands:
        raise ValueError(f"band_id must be in [1, {num_bands}], got {band_id}")
    if u.ndim == 3:
        u = u.unsqueeze(1)
    if u.ndim != 4 or u.shape[1] != 1:
        raise ValueError(f"Expected (B, H, W) or (B, 1, H, W), got {tuple(u.shape)}")
    b_norm = float(band_id - 1) / max(1, num_bands - 1)
    b_chan = torch.full_like(u, b_norm)
    air_chan = 1.0 - u.mean(dim=(-2, -1), keepdim=True).expand_as(u)
    return torch.cat([u, b_chan, air_chan], dim=1)


def predict_edges_from_center_width(model: Any, u: Any, y_mean: Any, y_std: Any) -> tuple[Any, Any]:
    """Convert normalized ``(center, width)`` surrogate output to ``(lower, upper)`` edges."""
    mean = y_mean.to(device=u.device, dtype=u.dtype)
    std = y_std.to(device=u.device, dtype=u.dtype)
    center, width = (model(u) * std + mean).unbind(1)
    return center - 0.5 * width, center + 0.5 * width


def build_surrogate_head(
    arch: str,
    *,
    grid_shape: tuple[int, int],
    in_channels: int = 1,
    base_channels: int = 48,
) -> Any:
    """Factory for unified ``(center, width)`` guidance heads."""
    key = arch.strip().lower()
    if key in {"resnet", "cnn", "periodic_gap_resnet"}:
        return build_periodic_gap_resnet(base_channels=base_channels, in_channels=in_channels)
    if key in {"convnext", "periodic_convnext"}:
        return build_periodic_convnext_head(grid_shape=grid_shape, in_channels=in_channels)
    if key in {"fno", "periodic_fno"}:
        return build_periodic_fno_head(grid_shape=grid_shape, in_channels=in_channels)
    if key in {"fno_torch", "periodic_fno_torch"}:
        return build_periodic_fno_torch_head(grid_shape=grid_shape, in_channels=in_channels)
    if key in {"vit", "periodic_vit"}:
        return build_periodic_vit_head(grid_shape=grid_shape, in_channels=in_channels)
    raise ValueError(f"Unknown surrogate head arch: {arch!r}")

"""Patch diffusion transformers for conditional inverse design on a unit cell."""

import math

import torch
from torch import nn
from torch.nn import functional as F


def timestep_features(t, width):
    frequencies = torch.exp(-math.log(10000) * torch.arange(width // 2, device=t.device) / (width // 2))
    phases = t[:, None] * frequencies
    return torch.cat((phases.cos(), phases.sin()), dim=-1)


class DiffusionAttentionBlock(nn.Module):
    __phc2d_architecture_module__ = "phc2d.models.diffusion_transformer"

    def __init__(self, width, heads, modes):
        super().__init__()
        self.heads = heads
        self.qkv = nn.Linear(width, 3 * width)
        self.proj = nn.Linear(width, width)
        self.norm = nn.LayerNorm(width, elementwise_affine=False)
        self.mlp = nn.Sequential(nn.Linear(width, 4 * width), nn.GELU(), nn.Linear(4 * width, width))
        self.mod = nn.Sequential(nn.SiLU(), nn.Linear(width, 6 * width))
        nn.init.zeros_(self.mod[-1].weight)
        nn.init.zeros_(self.mod[-1].bias)
        self.mode_weights = nn.Parameter(torch.zeros(heads, modes)) if modes else None

    def forward(self, tokens, condition, basis):
        bias, scale, gate, bias2, scale2, gate2 = self.mod(condition)[:, None].chunk(6, dim=-1)
        x = self.norm(tokens) * (1 + scale) + bias
        batch, length, width = x.shape
        q, k, v = self.qkv(x).reshape(batch, length, 3, self.heads, width // self.heads).permute(2, 0, 3, 1, 4)
        attention_bias = None
        if self.mode_weights is not None:
            attention_bias = torch.einsum("hm,mij->hij", self.mode_weights, basis).to(q.dtype)
        y = F.scaled_dot_product_attention(q, k, v, attn_mask=attention_bias)
        tokens = tokens + gate * self.proj(y.transpose(1, 2).reshape(batch, length, width))
        return tokens + gate2 * self.mlp(self.norm(tokens) * (1 + scale2) + bias2)


class ConditionalPatchDiT(nn.Module):
    """Predict pixel noise using absolute positions or reciprocal-lattice relative attention."""
    __phc2d_architecture_module__ = "phc2d.models.diffusion_transformer"


    def __init__(self, input_shape, condition_dim, patch_size=8, width=96, depth=4, heads=4, lattice=False):
        super().__init__()
        self.input_shape = tuple(input_shape)
        c, h, w = self.input_shape
        if min(c, h, w, patch_size, width, depth, heads, condition_dim) < 1:
            raise ValueError("dimensions must be positive")
        if h % patch_size or w % patch_size or width % heads or width % 4:
            raise ValueError("patch size must divide both axes and width must be divisible by heads and four")
        self.patch_size = patch_size
        self.width = width
        self.embed = nn.Conv2d(c, width, patch_size, stride=patch_size)
        self.time = nn.Sequential(nn.Linear(width, width), nn.SiLU(), nn.Linear(width, width))
        self.condition = nn.Sequential(nn.Linear(condition_dim, width), nn.SiLU(), nn.Linear(width, width))
        rows, cols = h // patch_size, w // patch_size
        xy = torch.stack(torch.meshgrid(torch.arange(rows), torch.arange(cols), indexing="ij"), -1).reshape(-1, 2)
        pos = None
        basis = None
        if lattice:
            offsets = (xy[:, None] - xy[None, :]) / torch.tensor([rows, cols])
            harmonics = torch.tensor([[1., 0.], [0., 1.], [1., 1.], [1., -1.], [2., 0.], [0., 2.]])
            basis = torch.cos(2 * math.pi * (offsets @ harmonics.T)).permute(2, 0, 1).contiguous()
        else:
            pos = torch.cat([timestep_features(axis, width // 2) for axis in xy.T], dim=-1)
        self.register_buffer("positions", pos, persistent=False)
        self.register_buffer("relative_basis", basis, persistent=False)
        self.blocks = nn.ModuleList(DiffusionAttentionBlock(width, heads, len(basis) if lattice else 0)
                                    for _ in range(depth))
        self.norm = nn.LayerNorm(width, elementwise_affine=False)
        self.final_mod = nn.Sequential(nn.SiLU(), nn.Linear(width, 2 * width))
        self.readout = nn.Linear(width, c * patch_size ** 2)
        nn.init.zeros_(self.readout.weight)
        nn.init.zeros_(self.readout.bias)

    def forward(self, x, timestep, condition):
        if tuple(x.shape[1:]) != self.input_shape:
            raise ValueError("input grid does not match model metadata")
        patches = self.embed(x)
        b, _, rows, cols = patches.shape
        tokens = patches.flatten(2).transpose(1, 2)
        if self.positions is not None:
            tokens = tokens + self.positions.to(tokens.dtype)
        embedding = self.time(timestep_features(timestep, self.width)) + self.condition(condition)
        for block in self.blocks:
            tokens = block(tokens, embedding, self.relative_basis)
        bias, scale = self.final_mod(embedding)[:, None].chunk(2, dim=-1)
        pixels = self.readout(self.norm(tokens) * (1 + scale) + bias)
        p = self.patch_size
        return pixels.reshape(b, rows, cols, -1, p, p).permute(0, 3, 1, 4, 2, 5).reshape_as(x)


class PeriodicSeamDiT(ConditionalPatchDiT):
    """Patch DiT with a residual toroidal convolution across patch boundaries."""

    def __init__(self, input_shape, condition_dim, patch_size=8, width=96, depth=4, heads=4):
        super().__init__(input_shape, condition_dim, patch_size, width, depth, heads, lattice=False)
        channels = self.input_shape[0]
        self.seam_readout = nn.Conv2d(channels, channels, kernel_size=3, bias=False)
        nn.init.zeros_(self.seam_readout.weight)

    def forward(self, x, timestep, condition):
        pixels = super().forward(x, timestep, condition)
        return pixels + self.seam_readout(F.pad(pixels, (1, 1, 1, 1), mode="circular"))


class ParametricDiffusionDiT(nn.Module):
    """Token mixer for fixed-width parametric hole-slot diffusion states."""
    __phc2d_architecture_module__ = "phc2d.models.diffusion_transformer"


    def __init__(self, parameter_dim, condition_dim, width=96, depth=4, heads=4):
        super().__init__()
        if min(int(parameter_dim), int(condition_dim), int(width), int(depth), int(heads)) < 1:
            raise ValueError("parametric DiT dimensions must be positive")
        if int(width) % int(heads) or int(width) % 4:
            raise ValueError("width must be divisible by heads and four")
        self.input_shape = (int(parameter_dim),)
        self.parameter_dim = int(parameter_dim)
        self.width = int(width)
        self.embed = nn.Linear(1, self.width)
        self.positions = nn.Parameter(torch.zeros(1, self.parameter_dim, self.width))
        nn.init.normal_(self.positions, std=0.02)
        self.time = nn.Sequential(nn.Linear(self.width, self.width), nn.SiLU(), nn.Linear(self.width, self.width))
        self.condition = nn.Sequential(nn.Linear(int(condition_dim), self.width), nn.SiLU(), nn.Linear(self.width, self.width))
        self.blocks = nn.ModuleList(
            DiffusionAttentionBlock(self.width, int(heads), 0) for _ in range(int(depth))
        )
        self.norm = nn.LayerNorm(self.width, elementwise_affine=False)
        self.final_mod = nn.Sequential(nn.SiLU(), nn.Linear(self.width, 2 * self.width))
        self.readout = nn.Linear(self.width, 1)
        nn.init.zeros_(self.readout.weight)
        nn.init.zeros_(self.readout.bias)

    def forward(self, x, timestep, condition):
        if x.ndim != 2 or tuple(x.shape[1:]) != self.input_shape:
            raise ValueError("parametric diffusion input must have shape (batch, parameter_dim)")
        if condition.ndim != 2 or condition.shape[0] != x.shape[0]:
            raise ValueError("condition batch must match the parametric diffusion input")
        tokens = self.embed(x[..., None]) + self.positions.to(dtype=x.dtype)
        embedding = self.time(timestep_features(timestep, self.width)) + self.condition(condition)
        for block in self.blocks:
            tokens = block(tokens, embedding, None)
        bias, scale = self.final_mod(embedding)[:, None].chunk(2, dim=-1)
        return self.readout(self.norm(tokens) * (1 + scale) + bias).squeeze(-1)


__all__ = ["ConditionalPatchDiT", "PeriodicSeamDiT", "ParametricDiffusionDiT", "timestep_features"]

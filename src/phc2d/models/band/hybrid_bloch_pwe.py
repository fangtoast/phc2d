"""Periodic, D4-covariant learned corrections to the TE inverse dielectric."""

from __future__ import annotations

import math

from phc2d.physics.anisotropic_bloch_pwe import AnisotropicBlochOperator
from .factorized_operator import build_global_local_band_operator_v1


def enforce_spd_inverse_permittivity_2x2(theta, raw, scale=0.45):
    """Bound eigenvalues of a symmetric congruence factor away from zero."""
    import torch

    xx, yy, xy = theta.unbind(1)
    a, b, c = (scale * torch.tanh(raw)).unbind(1)
    a, b = 1 + a, 1 + b
    return torch.stack(
        (
            a * a * xx + 2 * a * c * xy + c * c * yy,
            b * b * yy + 2 * b * c * xy + c * c * xx,
            a * c * xx + b * c * yy + (a * b + c * c) * xy,
        ),
        dim=1,
    )


def build_hybrid_bloch_pwe_gl_v1(
    *, input_shape, output_shape, max_g2, k_points=None, backend="chunked",
    kinetic_window=None, kinetic_scales=1, tanh_scale=0.45, **kwargs
):
    import torch
    from torch import nn
    from phc2d.data.full_cell_grid import build_full_bz_grid

    if kinetic_scales not in (1, 2) or (kinetic_scales == 2 and kinetic_window is None):
        raise ValueError("Two kinetic scales require a kinetic window")
    if not 0 < tanh_scale < 1:
        raise ValueError("Tensor scale must be between zero and one")
    if kinetic_scales == 1 and tanh_scale >= 0.5:
        raise ValueError("Single-scale congruence requires tanh_scale < 0.5")

    shape = tuple(input_shape[-2:])
    n_k, n_bands = output_shape
    side = math.isqrt(n_k)
    if side * side != n_k:
        raise ValueError("Expected a square reference grid")
    op = AnisotropicBlochOperator(shape, k_grid_side=side, max_g2=max_g2, num_bands=n_bands)
    grid = torch.as_tensor(
        build_full_bz_grid(side)[0] if k_points is None else k_points, dtype=torch.double
    )
    folded = torch.as_tensor(op.k_tr_np)
    distances = torch.minimum(
        (grid[:, None] - folded).abs().amax(-1), (grid[:, None] + folded).abs().amax(-1)
    )
    if grid.shape != (n_k, 2) or distances.min(1).values.max() > 1e-7:
        raise ValueError("Training grid must match the prescribed full BZ")

    class Hybrid(nn.Module):
        def __init__(self):
            super().__init__()
            core = build_global_local_band_operator_v1(
                input_shape=(5, *shape),
                output_shape=output_shape,
                drop_path=0.0,
                dropout=0.0,
                **kwargs,
            )
            self.lift, self.blocks, self.norm = core.lift, core.blocks, core.norm
            self.head = nn.Conv2d(self.lift.out_channels, 3 * kinetic_scales, 1)
            nn.init.zeros_(self.head.weight)
            nn.init.zeros_(self.head.bias)
            self.register_buffer("grid", grid)
            self.register_buffer("unfold", distances.argmin(1))
            self.register_buffer("mean", torch.zeros(output_shape))
            self.register_buffer("std", torch.ones(output_shape))

        def set_normalization(self, mean, std):
            if not torch.isfinite(mean).all() or not torch.isfinite(std).all() or (std <= 0).any():
                raise ValueError("Invalid target statistics")
            self.mean.copy_(mean.expand_as(self.mean))
            self.std.copy_(std.expand_as(self.std))

        def corrected_tensor(self, x):
            u = x[:, 0] if x.ndim == 4 else x
            if u.ndim != 3 or tuple(u.shape[-2:]) != shape:
                raise ValueError("Expected batch of fixed-size material grids")
            theta, grad = op.interface_tensor(u)
            xx, yy, xy = theta.unbind(1)
            # Reynolds projection over the eight lattice symmetries.
            views = []
            for i in range(8):
                odd = i % 2
                sign = (-1) ** (odd + i // 4)
                channels = torch.stack(
                    (u, yy if odd else xx, xx if odd else yy, sign * xy, grad), 1
                )
                if i >= 4:
                    channels = channels.flip(-1)
                views.append(channels.rot90(i % 4, (-2, -1)))
            h = self.lift(torch.cat(views))
            for block in self.blocks:
                h = block(h, None)
            output = self.head(torch.nn.functional.gelu(self.norm(h)))
            terms = []
            for i, part in enumerate(output.chunk(8)):
                part = part.rot90(-(i % 4), (-2, -1))
                if i >= 4:
                    part = part.flip(-1)
                transformed = []
                for scale_part in part.split(3, dim=1):
                    a, b, c = scale_part.unbind(1)
                    transformed.append(torch.stack(
                        (b if i % 2 else a, a if i % 2 else b, (-1) ** (i % 2 + i // 4) * c), 1
                    ))
                terms.append(torch.cat(transformed, dim=1))
            raw = torch.stack(terms).mean(0)
            def corrected(part):
                if kinetic_scales == 1:
                    return enforce_spd_inverse_permittivity_2x2(theta, part, tanh_scale)
                # A symmetric matrix exponential is SPD for every finite activation.
                a, b, c = (tanh_scale * torch.tanh(part)).unbind(1)
                matrix = torch.stack((a, c, c, b), dim=-1).reshape(*a.shape, 2, 2)
                factor = torch.matrix_exp(matrix)
                xx, yy, xy = theta.unbind(1)
                base = torch.stack((xx, xy, xy, yy), dim=-1).reshape(*xx.shape, 2, 2)
                value = factor @ base @ factor.transpose(-1, -2)
                return torch.stack((value[..., 0, 0], value[..., 1, 1], value[..., 0, 1]), 1)
            tensors = tuple(corrected(x) for x in raw.split(3, dim=1))
            return tensors[0] if kinetic_scales == 1 else tensors

        def dispersion_from_tensor(self, theta, *, k_points=None, fields=False):
            """Solve at new wavevectors using a previously corrected tensor."""
            low, high = theta if kinetic_scales == 2 else (theta, None)
            if not self.training:
                low = low.double()
                high = high.double() if high is not None else None
            return op.tensor_dispersion(low, theta_high=high, kinetic_window=kinetic_window,
                                        k_points=k_points, backend=self.backend, fields=fields)

        def dispersion(self, x, *, k_points=None, fields=False):
            return self.dispersion_from_tensor(self.corrected_tensor(x), k_points=k_points, fields=fields)

        def forward(self, x, *, k_points=None):
            if k_points is not None:
                k_points = torch.as_tensor(k_points, device=x.device)
            if k_points is not None and (
                k_points.requires_grad or not torch.equal(k_points, self.grid.to(k_points))
            ):
                return self.dispersion(x, k_points=k_points)
            freq = self.dispersion(x)[:, self.unfold]
            return ((freq - self.mean) / self.std).to(x.dtype)

        def forward_with_physics(self, x, k_points=None):
            theta = self.corrected_tensor(x)
            freq, v, coeffs = self.dispersion_from_tensor(
                theta, k_points=self.grid if k_points is None else k_points, fields=True)
            return freq, theta, v, coeffs

    model = Hybrid()
    model.backend = backend
    return model

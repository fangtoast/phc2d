"""Tucker-factorized spectral convolutions for native band operators."""

from __future__ import annotations

from typing import Any


def make_tucker_spectral_conv2d(torch: Any, nn: Any, *, model_width: int, modes_y: int,
                               modes_x: int, rank_fraction: float) -> type:
    """Construct the layer type with the model's fixed Fourier and rank dimensions."""
    rank_channel = max(1, round(model_width * rank_fraction))
    rank_y = max(1, round(modes_y * rank_fraction))
    rank_x = max(1, round(modes_x * rank_fraction))

    class TuckerFactors(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            scale = 1.0 / max(float(model_width), 1.0)
            self.input_factor = nn.Parameter(scale * torch.randn(model_width, rank_channel))
            self.output_factor = nn.Parameter(scale * torch.randn(model_width, rank_channel))
            self.y_factor = nn.Parameter(scale * torch.randn(modes_y, rank_y))
            self.x_factor = nn.Parameter(scale * torch.randn(modes_x, rank_x))
            self.core = nn.Parameter(
                scale
                * torch.randn(
                    rank_channel,
                    rank_channel,
                    rank_y,
                    rank_x,
                    dtype=torch.cfloat,
                )
            )

        def weight(self, keep_y: int, keep_x: int) -> Any:
            dtype = self.core.dtype
            # Reconstruct one Tucker mode at a time.  A single five-operand
            # einsum can choose a catastrophically large contraction path on
            # the CUDA/PyTorch version used by N40 (hundreds of GiB for the
            # default width), even though the final tensor is only a few MiB.
            weight = torch.einsum(
                "ia,abcd->ibcd",
                self.input_factor.to(dtype=dtype),
                self.core,
            )
            weight = torch.einsum(
                "ob,ibcd->iocd",
                self.output_factor.to(dtype=dtype),
                weight,
            )
            weight = torch.einsum(
                "yc,iocd->ioyd",
                self.y_factor[:keep_y].to(dtype=dtype),
                weight,
            )
            return torch.einsum(
                "xd,ioyd->ioyx",
                self.x_factor[:keep_x].to(dtype=dtype),
                weight,
            )

    class TuckerSpectralConv2d(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.positive = TuckerFactors()
            self.negative = TuckerFactors()
            self.last_effective_modes = (0, 0)

        def forward(self, x: Any) -> Any:
            batch, _, height, width_in = x.shape
            x_ft = torch.fft.rfft2(x)
            keep_y = min(modes_y, max(height // 2, 1))
            keep_x = min(modes_x, width_in // 2 + 1)
            self.last_effective_modes = (int(keep_y), int(keep_x))
            out_ft = torch.zeros(
                batch,
                model_width,
                height,
                width_in // 2 + 1,
                dtype=x_ft.dtype,
                device=x.device,
            )
            positive_weight = self.positive.weight(keep_y, keep_x).to(device=x.device)
            negative_weight = self.negative.weight(keep_y, keep_x).to(device=x.device)
            out_ft[:, :, :keep_y, :keep_x] = torch.einsum(
                "biyx,ioyx->boyx",
                x_ft[:, :, :keep_y, :keep_x],
                positive_weight,
            )
            out_ft[:, :, -keep_y:, :keep_x] = torch.einsum(
                "biyx,ioyx->boyx",
                x_ft[:, :, -keep_y:, :keep_x],
                negative_weight,
            )
            return torch.fft.irfft2(out_ft, s=(height, width_in))

    return TuckerSpectralConv2d

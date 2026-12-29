"""A coefficient readout with an explicitly installed spectral basis."""

from __future__ import annotations

from typing import Any


def make_spectral_basis_head(
    *, torch: Any, nn: Any, latent_dim: int, output_shape: tuple[int, int], rank: int,
    mode: str,
) -> Any:
    """Build a head whose basis and center are included in its state dictionary."""
    n_k, n_bands = output_shape
    n_output = n_k * n_bands
    if type(rank) is not int or not 0 < rank <= n_output or latent_dim <= 0:
        raise ValueError("invalid basis head dimensions")
    if mode not in {"fixed", "residual", "trainable"}:
        raise ValueError("invalid spectral basis head mode")

    class SpectralBasisHead(nn.Module):
        def __init__(self):
            super().__init__()
            self.norm = nn.LayerNorm(latent_dim)
            self.coefficients = nn.Linear(latent_dim, rank)
            self.register_buffer("center", torch.zeros(n_output))
            self.register_buffer("basis_installed", torch.tensor(False))
            if mode == "trainable":
                self.basis = nn.Parameter(torch.zeros(n_output, rank))
            else:
                self.register_buffer("basis", torch.zeros(n_output, rank))
            self.residual = nn.Linear(latent_dim, n_output) if mode == "residual" else None
            if self.residual is not None:
                nn.init.zeros_(self.residual.weight)
                nn.init.zeros_(self.residual.bias)

        def install_basis(self, center, basis):
            center = torch.as_tensor(center, dtype=self.center.dtype, device=self.center.device)
            basis = torch.as_tensor(basis, dtype=self.basis.dtype, device=self.basis.device)
            if center.shape != self.center.shape or basis.shape != self.basis.shape:
                raise ValueError("basis shape differs from head")
            if not torch.isfinite(center).all() or not torch.isfinite(basis).all():
                raise ValueError("basis must be finite")
            with torch.no_grad():
                self.center.copy_(center)
                self.basis.copy_(basis)
                self.basis_installed.fill_(True)

        def forward(self, latent, _k_points=None):
            if not self.basis_installed:
                raise RuntimeError("spectral basis has not been installed")
            features = self.norm(latent)
            result = self.coefficients(features) @ self.basis.T + self.center
            if self.residual is not None:
                result = result + self.residual(features)
            return result.reshape(latent.shape[0], n_k, n_bands)

    return SpectralBasisHead()

"""Periodic interpolation of a pair of bands from measured wave vectors."""
from phc2d.models.torch_support import require_torch


def build_sparse_spectrum(support, queries, *, neighbors, width, scale):
    """Use relative local spectra and wrapped offsets, preserving measured values."""
    torch, nn = require_torch("sparse_spectrum")
    support, queries = (torch.as_tensor(x, dtype=torch.float32) for x in (support, queries))
    if (any(x.ndim != 2 or x.shape[1] != 2 or not torch.isfinite(x).all()
            for x in (support, queries)) or not 0 < neighbors <= len(support) or scale <= 0):
        raise ValueError("invalid support, queries, neighbor count or scale")
    offsets = support[None] - queries[:, None]
    offsets -= offsets.round()
    distances = offsets.square().sum(-1)
    index = distances.argsort(dim=1, stable=True)[:, :neighbors]
    rows = torch.arange(len(queries))[:, None]
    dist = distances[rows, index]
    exact = dist[:, 0] < 1e-12
    weights = dist.clamp_min(1e-12).reciprocal()
    weights /= weights.sum(1, keepdim=True)
    weights[exact] = 0
    weights[exact, 0] = 1
    phase = 2 * torch.pi * queries
    features = torch.cat((offsets[rows, index].flatten(1) * len(support)**.5,
                          phase.sin(), phase.cos()), dim=1)

    class SparseSpectrum(nn.Module):
        def __init__(self):
            super().__init__()
            self.register_buffer("index", index)
            self.register_buffer("weights", weights)
            self.register_buffer("exact", exact)
            self.register_buffer("features", features)
            inputs = features.size(1) + 2 * neighbors + 1
            self.residual = nn.Sequential(nn.Linear(inputs, width), nn.SiLU(),
                                          nn.Linear(width, width), nn.SiLU(),
                                          nn.Linear(width, 2))

        def forward(self, sampled, *, interpolate_only=False):
            if sampled.ndim != 3 or sampled.shape[1:] != (len(support), 2):
                raise ValueError("expected [batch, support, band pair]")
            values = sampled[:, self.index]
            base = (values * self.weights[None, :, :, None]).sum(2)
            if interpolate_only:
                return base
            local = (values - base.unsqueeze(2)).flatten(2) / scale
            gap = (base[..., 1:] - base[..., :1]) / scale
            x = torch.cat((local, gap, self.features.expand(len(sampled), -1, -1)), -1)
            estimate = base + self.residual(x) * scale
            return torch.where(self.exact[None, :, None], base, estimate.sort(-1).values)

    return SparseSpectrum()

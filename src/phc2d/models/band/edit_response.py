"""Periodic pair encoder with a wave-vector conditioned response head."""
from phc2d.models.torch_support import require_torch


def build_band_edit(*, bands: int, width: int = 32, antisymmetric: bool = True,
                    local: bool = True):
    """Inputs are B1HW masks, zero-based lower band indices and shared Kx2 queries."""
    torch, nn = require_torch("band_edit")

    def encoder(channels):
        layers = []
        for output in (width // 2, width, width):
            layers.extend([nn.Conv2d(channels, output, 3, stride=2, padding=1,
                                     padding_mode="circular"), nn.SiLU()])
            channels = output
        return nn.Sequential(*layers)

    class BandEditNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.geometry = encoder(1)
            self.edit = encoder(1) if local else None
            self.mix = nn.Sequential(nn.Conv2d(width * (3 if local else 2), width, 1),
                                     nn.SiLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten())
            self.index = nn.Embedding(bands - 1, width)
            self.head = nn.Sequential(nn.Linear(width * 2, width * 2), nn.SiLU(),
                                      nn.Linear(width * 2, width * 2))
            self.query = nn.Sequential(nn.Linear(4, width), nn.SiLU(), nn.Linear(width, width))

        def forward(self, parent, child, lower, k):
            x, y = self.geometry(torch.cat([parent, child])).chunk(2)
            parts = [torch.cat([x, y]), torch.cat([y, x])]
            if self.edit is not None:
                difference = child - parent
                parts.append(self.edit(torch.cat([difference, -difference])))
            context = self.mix(torch.cat(parts, dim=1))
            band = self.index(lower).repeat(2, 1)
            a, b = self.head(torch.cat([context, band], dim=1)).chunk(2)
            weights = (a - b) / 2 if antisymmetric else a
            phase = 2 * torch.pi * k
            basis = self.query(torch.cat([phase.cos(), phase.sin()], dim=1))
            return torch.einsum("bnd,kd->bkn", weights.reshape(len(x), 2, width), basis)

    return BandEditNet()


def response_edges(parent, delta):
    """Recompute both competing extrema over the same query grid."""
    spectrum = parent + delta
    return spectrum[..., 0].amax(-1), spectrum[..., 1].amin(-1)

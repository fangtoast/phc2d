"""Compatibility imports for phc2d.models.band.neuraloperator."""

from phc2d.models.band.neuraloperator import (
    build_official_band_operator,
    build_official_fno_band_v1,
    build_official_tucker_tfno_band_v1,
    OFFICIAL_VERSION,
    OFFICIAL_COMMIT,
)

__all__ = [
    "build_official_band_operator",
    "build_official_fno_band_v1",
    "build_official_tucker_tfno_band_v1",
    "OFFICIAL_VERSION",
    "OFFICIAL_COMMIT",
]

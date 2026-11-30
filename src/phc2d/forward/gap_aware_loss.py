"""Compatibility exports for :mod:`phc2d.forward.losses.gap_aware`."""

from phc2d.forward.losses.gap_aware import (
    BASE_LOSS_NAME as BASE_LOSS_NAME,
    GAP_AWARE_LOSS_NAME as GAP_AWARE_LOSS_NAME,
    GapAwareLossConfig as GapAwareLossConfig,
    GapAwareLossTerms as GapAwareLossTerms,
    RANKED_GAP_LOSS_NAME as RANKED_GAP_LOSS_NAME,
    gap_aware_spectrum_loss as gap_aware_spectrum_loss,
    resolve_gap_aware_loss_config as resolve_gap_aware_loss_config,
)

__all__ = [
    "BASE_LOSS_NAME",
    "GAP_AWARE_LOSS_NAME",
    "RANKED_GAP_LOSS_NAME",
    "GapAwareLossConfig",
    "GapAwareLossTerms",
    "gap_aware_spectrum_loss",
    "resolve_gap_aware_loss_config",
]

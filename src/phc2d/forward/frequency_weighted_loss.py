"""Compatibility exports for :mod:`phc2d.forward.losses.frequency_weighted`."""

from phc2d.forward.losses.frequency_weighted import (
    FREQUENCY_WEIGHTED_LOSS_NAME as FREQUENCY_WEIGHTED_LOSS_NAME,
    FrequencyWeightedLossConfig as FrequencyWeightedLossConfig,
    FrequencyWeightedLossTerms as FrequencyWeightedLossTerms,
    bounded_inverse_frequency_loss as bounded_inverse_frequency_loss,
    frequency_center_from_material_weight as frequency_center_from_material_weight,
    precompute_frequency_centers as precompute_frequency_centers,
    resolve_frequency_weighted_loss_config as resolve_frequency_weighted_loss_config,
)

__all__ = [
    "FREQUENCY_WEIGHTED_LOSS_NAME",
    "FrequencyWeightedLossConfig",
    "FrequencyWeightedLossTerms",
    "bounded_inverse_frequency_loss",
    "frequency_center_from_material_weight",
    "precompute_frequency_centers",
    "resolve_frequency_weighted_loss_config",
]

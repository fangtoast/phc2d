"""Compatibility exports for :mod:`phc2d.forward.evaluation.work_frequency`."""

from phc2d.forward.evaluation.work_frequency import (
    BraggDirection as BraggDirection,
    WeightKind as WeightKind,
    bragg_frequency as bragg_frequency,
    mean_refractive_index as mean_refractive_index,
    nearest_frequency_distance as nearest_frequency_distance,
    normalized_frequency_weights as normalized_frequency_weights,
    positive_adjacent_band_spacings as positive_adjacent_band_spacings,
)

__all__ = [
    "BraggDirection",
    "WeightKind",
    "bragg_frequency",
    "mean_refractive_index",
    "nearest_frequency_distance",
    "normalized_frequency_weights",
    "positive_adjacent_band_spacings",
]

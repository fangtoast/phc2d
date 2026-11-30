"""Compatibility exports for :mod:`phc2d.forward.evaluation.full_cell`."""

from phc2d.forward.evaluation.full_cell import (
    evaluate_frozen_full_cell_lane as evaluate_frozen_full_cell_lane,
    evaluate_full_cell as evaluate_full_cell,
)

__all__ = [
    "evaluate_frozen_full_cell_lane",
    "evaluate_full_cell",
]

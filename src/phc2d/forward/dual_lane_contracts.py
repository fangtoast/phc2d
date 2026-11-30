"""Compatibility exports for :mod:`phc2d.forward.training.dual_lane_contracts`."""

from phc2d.forward.training.dual_lane_contracts import (
    LANES as LANES,
    dual_lane_convergence_record as dual_lane_convergence_record,
    make_dual_lane_dataset as make_dual_lane_dataset,
    read_dual_lane_contracts as read_dual_lane_contracts,
    validate_and_resolve_dual_lane as validate_and_resolve_dual_lane,
)

__all__ = [
    "LANES",
    "dual_lane_convergence_record",
    "make_dual_lane_dataset",
    "read_dual_lane_contracts",
    "validate_and_resolve_dual_lane",
]

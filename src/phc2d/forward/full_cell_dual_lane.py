"""Compatibility exports for :mod:`phc2d.forward.training.dual_lane`."""

from phc2d.forward.training.dual_lane import (
    _dual_lane_convergence_record as _dual_lane_convergence_record,
    _lane_contracts as _lane_contracts,
    _validate_and_resolve as _validate_and_resolve,
    main as main,
    recover_fixed_200_finalizer as recover_fixed_200_finalizer,
    run_full_cell_dual_lane as run_full_cell_dual_lane,
)

__all__ = [
    "recover_fixed_200_finalizer",
    "run_full_cell_dual_lane",
]


if __name__ == "__main__":
    main()

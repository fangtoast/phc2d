"""Compatibility exports for :mod:`phc2d.workflows.forward.full_cell_study.aggregate_wave`."""

from phc2d.workflows.forward.full_cell_study.aggregate_wave import (
    MODELS as MODELS,
    REQUIRED_RUN_FILES as REQUIRED_RUN_FILES,
    SEEDS as SEEDS,
    aggregate_full_cell_forward_wave as aggregate_full_cell_forward_wave,
    main as main,
)

__all__ = [
    "aggregate_full_cell_forward_wave",
]


if __name__ == "__main__":
    main()

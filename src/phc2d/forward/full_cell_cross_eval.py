"""Compatibility exports for :mod:`phc2d.workflows.forward.full_cell_study.cross_evaluation`."""

from phc2d.workflows.forward.full_cell_study.cross_evaluation import (
    MODELS as MODELS,
    REPRESENTATIONS as REPRESENTATIONS,
    SEEDS as SEEDS,
    THRESHOLDS as THRESHOLDS,
    WAVE_LABELS as WAVE_LABELS,
    main as main,
    planned_cross_evaluation_cells as planned_cross_evaluation_cells,
    run_full_cell_cross_evaluation as run_full_cell_cross_evaluation,
)

__all__ = [
    "planned_cross_evaluation_cells",
    "run_full_cell_cross_evaluation",
]


if __name__ == "__main__":
    main()

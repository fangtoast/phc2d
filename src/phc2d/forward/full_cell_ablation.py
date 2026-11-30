"""Compatibility exports for :mod:`phc2d.workflows.forward.full_cell_study.resolution_ablation`."""

from phc2d.workflows.forward.full_cell_study.resolution_ablation import (
    aggregate_full_cell_resolution_ablation as aggregate_full_cell_resolution_ablation,
    main as main,
)

__all__ = [
    "aggregate_full_cell_resolution_ablation",
]


if __name__ == "__main__":
    main()

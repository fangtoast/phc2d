"""Compatibility exports for :mod:`phc2d.workflows.forward.full_cell_study.select_winners`."""

from phc2d.workflows.forward.full_cell_study.select_winners import (
    freeze_full_cell_main_winners as freeze_full_cell_main_winners,
    main as main,
)

__all__ = [
    "freeze_full_cell_main_winners",
]


if __name__ == "__main__":
    main()

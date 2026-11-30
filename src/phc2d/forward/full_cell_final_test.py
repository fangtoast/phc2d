"""Compatibility exports for :mod:`phc2d.workflows.forward.full_cell_study.final_evaluation`."""

from phc2d.workflows.forward.full_cell_study.final_evaluation import (
    _bootstrap_mean_ci as _bootstrap_mean_ci,
    main as main,
    resolve_final_run_dirs as resolve_final_run_dirs,
    run_full_cell_final_test as run_full_cell_final_test,
)

__all__ = [
    "_bootstrap_mean_ci",
    "resolve_final_run_dirs",
    "run_full_cell_final_test",
]


if __name__ == "__main__":
    main()

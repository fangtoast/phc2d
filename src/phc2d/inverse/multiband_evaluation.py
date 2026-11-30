"""Compatibility imports for :mod:`phc2d.workflows.inverse.conditional_generation.evaluation`."""

from phc2d.workflows.inverse.conditional_generation.evaluation import (
    _bounded_solver as _bounded_solver,
    evaluation_status as evaluation_status,
    freeze_protocol as freeze_protocol,
    main as main,
    reconcile_solver_budget as reconcile_solver_budget,
    run_evaluation as run_evaluation,
)


if __name__ == "__main__":
    main()

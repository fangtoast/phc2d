"""Compatibility exports for :mod:`phc2d.workflows.forward.multidomain.joint_evaluation`."""

from phc2d.workflows.forward.multidomain.joint_evaluation import (
    finalize_evaluation as finalize_evaluation,
    freeze_evaluation as freeze_evaluation,
    main as main,
    run_evaluation as run_evaluation,
)

__all__ = [
    "finalize_evaluation",
    "freeze_evaluation",
    "run_evaluation",
]


if __name__ == "__main__":
    main()

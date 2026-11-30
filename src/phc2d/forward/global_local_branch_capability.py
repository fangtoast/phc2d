"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.branch_capability`."""

from phc2d.workflows.forward.training_studies.branch_capability import (
    MODEL as MODEL,
    VARIANTS as VARIANTS,
    audit_training_task as audit_training_task,
    finalize as finalize,
    freeze as freeze,
    main as main,
    parameter_controls as parameter_controls,
    preflight as preflight,
    run as run,
    submit as submit,
    task as task,
)


if __name__ == "__main__":
    main()

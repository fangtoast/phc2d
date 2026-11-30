"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.convergence`."""

from phc2d.workflows.forward.training_studies.convergence import (
    adaptive_config as adaptive_config,
    audit_admission as audit_admission,
    freeze as freeze,
    main as main,
    suite_tasks as suite_tasks,
    worker as worker,
)


if __name__ == "__main__":
    main()

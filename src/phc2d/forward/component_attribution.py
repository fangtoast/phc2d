"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.component_attribution`."""

from phc2d.workflows.forward.training_studies.component_attribution import (
    main as main,
    run_component_diagnostic as run_component_diagnostic,
)

__all__ = [
    "run_component_diagnostic",
]


if __name__ == "__main__":
    main()

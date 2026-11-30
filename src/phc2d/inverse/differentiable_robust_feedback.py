"""Compatibility imports for :mod:`phc2d.inverse.feedback.scenario_feedback`."""

from phc2d.inverse.feedback.scenario_feedback import (
    bind_scenario_feedback as bind_scenario_feedback,
    fit_scenario_corrections as fit_scenario_corrections,
)
from phc2d.workflows.inverse.robust_design.stencil_observations import bind_robust_stencil_batch as bind_robust_stencil_batch, main as main


if __name__ == "__main__":
    main()

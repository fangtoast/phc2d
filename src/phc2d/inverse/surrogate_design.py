"""Compatibility exports for phc2d.workflows.inverse.surrogate_design.nominal_trials."""

from phc2d.workflows.inverse.surrogate_design.nominal_trials import (
    audit_surrogate_design as audit_surrogate_design,
    run_surrogate_design as run_surrogate_design,
    run_budgeted_nominal_static_design as run_budgeted_nominal_static_design,
    audit_nominal_prediction_archive as audit_nominal_prediction_archive,
    build_surrogate_replay_request as build_surrogate_replay_request,
    main as main,
)

if __name__ == "__main__":
    main()

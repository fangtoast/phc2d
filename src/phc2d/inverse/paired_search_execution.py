"""Compatibility imports for :mod:`phc2d.workflows.inverse.paired_search.execution`."""

from phc2d.workflows.inverse.paired_search.execution import (
    audit_nominal_static_request as audit_nominal_static_request,
    execute_budgeted_nominal_static_request as execute_budgeted_nominal_static_request,
    execute_paired_search_request as execute_paired_search_request,
    inspect_nominal_static_request as inspect_nominal_static_request,
    lock_budgeted_nominal_static_candidates as lock_budgeted_nominal_static_candidates,
    lock_nominal_static_campaign as lock_nominal_static_campaign,
    main as main,
)


if __name__ == "__main__":
    main()

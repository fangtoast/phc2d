"""Compatibility imports for :mod:`phc2d.workflows.inverse.candidate_audit.refined_case`."""

from phc2d.artifacts.verified_json import read_checked_json as read_checked_json
from phc2d.workflows.inverse.candidate_audit.refined_case import (
    run_case as run_case,
    main as main,
)


if __name__ == "__main__":
    main()

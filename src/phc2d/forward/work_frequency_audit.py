"""Compatibility exports for :mod:`phc2d.workflows.forward.band_diagnostics.work_frequency`."""

from phc2d.workflows.forward.band_diagnostics.work_frequency import (
    main as main,
    run_work_frequency_audit as run_work_frequency_audit,
)

__all__ = [
    "run_work_frequency_audit",
]


if __name__ == "__main__":
    main()

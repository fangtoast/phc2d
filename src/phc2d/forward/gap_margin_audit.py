"""Compatibility exports for :mod:`phc2d.workflows.forward.band_diagnostics.gap_margin`."""

from phc2d.workflows.forward.band_diagnostics.gap_margin import (
    main as main,
    run_gap_margin_audit as run_gap_margin_audit,
)

__all__ = [
    "run_gap_margin_audit",
]


if __name__ == "__main__":
    main()

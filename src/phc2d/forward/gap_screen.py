"""Compatibility exports for :mod:`phc2d.workflows.forward.band_diagnostics.gap_screen`."""

from phc2d.workflows.forward.band_diagnostics.gap_screen import (
    LANES as LANES,
    LOWER_IS_BETTER as LOWER_IS_BETTER,
    main as main,
    summarize_gap_screen as summarize_gap_screen,
)

__all__ = [
    "summarize_gap_screen",
]


if __name__ == "__main__":
    main()

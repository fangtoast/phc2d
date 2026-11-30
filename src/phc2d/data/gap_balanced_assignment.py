"""Compatibility exports for gap balanced assignment."""

from phc2d.data.gap_frequency_assignment import (
    assign,
)
from phc2d.workflows.data.gap_dataset.allocation import (
    balanced_assignment_main as main,
)

__all__ = ['assign', 'main']


if __name__ == "__main__":
    main()

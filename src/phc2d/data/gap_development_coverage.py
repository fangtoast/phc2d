"""Compatibility exports for development coverage.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_dataset.coverage import (
    coverage,
    coverage_main as main,
)

__all__ = ["coverage", "main"]


if __name__ == "__main__":
    main()

"""Compatibility exports for verified overlay.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_dataset.materialization import (
    overlay,
    overlay_main as main,
)

__all__ = ["overlay", "main"]


if __name__ == "__main__":
    main()

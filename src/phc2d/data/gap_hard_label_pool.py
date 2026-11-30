"""Compatibility exports for hard label pool.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_acquisition.pools import (
    build_hard_label_pool as build,
    hard_label_pool_main as main,
)

__all__ = ["build", "main"]


if __name__ == "__main__":
    main()

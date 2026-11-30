"""Compatibility exports for active pool.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_acquisition.pools import (
    prepare_active_pool as prepare,
    active_pool_main as main,
)

__all__ = ["prepare", "main"]


if __name__ == "__main__":
    main()

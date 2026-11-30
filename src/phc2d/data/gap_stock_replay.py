"""Compatibility exports for stock replay.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_replay.selection import (
    prepare_stock_replay as prepare,
    stock_main as main,
)

__all__ = ["prepare", "main"]


if __name__ == "__main__":
    main()

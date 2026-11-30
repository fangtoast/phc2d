"""Compatibility exports for the online active-search MPB workflow.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_acquisition.online_batch import collect, main, prepare

__all__ = ["collect", "main", "prepare"]


if __name__ == "__main__":
    main()

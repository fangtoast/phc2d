"""Compatibility exports for the gap replay batch workflow.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_replay.batch import collect, main, prepare

__all__ = ["collect", "main", "prepare"]


if __name__ == "__main__":
    main()

"""Compatibility exports for dataset materialize.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_dataset.materialization import (
    materialize,
    materialize_main as main,
)

__all__ = ["materialize", "main"]


if __name__ == "__main__":
    main()

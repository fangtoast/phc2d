"""Compatibility exports for the verified gap batch workflow.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_dataset.verified_batches import extract, main

__all__ = ["extract", "main"]


if __name__ == "__main__":
    main()

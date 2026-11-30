"""Compatibility exports for active enriched pool.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.data.gap_acquisition.pools import (
    enrich_active_pool as enrich,
    enriched_pool_main as main,
)

__all__ = ["enrich", "main"]


if __name__ == "__main__":
    main()

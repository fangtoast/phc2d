"""Compatibility entry for phc2d.workflows.inverse.campaign_source.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.inverse.campaign_source import (
    main,
    source_id_for_shard,
)

__all__ = ['source_id_for_shard', 'main']

if __name__ == "__main__":
    main()

"""Compatibility exports for gap search pool."""

from phc2d.data.periodic_geometry import independent_periodic_field
from phc2d.workflows.data.gap_acquisition.pools import (
    build_search_pool as build,
    search_pool_main as main,
)

__all__ = ["build", "independent_periodic_field", "main"]


if __name__ == "__main__":
    main()

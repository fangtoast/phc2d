"""Compatibility exports for periodic near-duplicate screening."""

from phc2d.data.periodic_geometry import (
    periodic_d4_matches as match_mask,
    periodic_d4_reference_index as reference_index,
)
from phc2d.workflows.data.gap_dataset.split_audit import audit, split_audit_main as main

__all__ = ["audit", "main", "match_mask", "reference_index"]


if __name__ == "__main__":
    main()

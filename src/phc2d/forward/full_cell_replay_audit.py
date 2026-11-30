"""Compatibility exports for :mod:`phc2d.workflows.forward.checkpoint_comparison.replay_audit`."""

from phc2d.workflows.forward.checkpoint_comparison.replay_audit import (
    audit_full_cell_replay as audit_full_cell_replay,
    main as main,
)

__all__ = [
    "audit_full_cell_replay",
]


if __name__ == "__main__":
    main()

"""Compatibility imports for :mod:`phc2d.workflows.inverse.active_learning.edge_comparison`."""

from phc2d.workflows.inverse.active_learning.edge_comparison import (
    main as main,
    run as run,
    select_candidates as select_candidates,
    weighted_edge_loss as weighted_edge_loss,
)


if __name__ == "__main__":
    main()

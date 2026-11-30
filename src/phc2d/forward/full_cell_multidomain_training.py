"""Compatibility exports for :mod:`phc2d.workflows.forward.multidomain.training`."""

from phc2d.workflows.forward.multidomain.training import (
    MultiDomainH5Dataset as MultiDomainH5Dataset,
    forward_full_wh as forward_full_wh,
    run_training_task as run_training_task,
)

__all__ = [
    "MultiDomainH5Dataset",
    "forward_full_wh",
    "run_training_task",
]

"""Compatibility exports for :mod:`phc2d.workflows.forward.multidomain.six_domains`."""

from phc2d.workflows.forward.multidomain.six_domains import (
    EXPECTED_CELLS as EXPECTED_CELLS,
    EXPECTED_CHECKPOINTS as EXPECTED_CHECKPOINTS,
    EXPECTED_PREFLIGHTS as EXPECTED_PREFLIGHTS,
    EXPECTED_SHARDS as EXPECTED_SHARDS,
    DOMAINS as DOMAINS,
    JOINT_MODEL as JOINT_MODEL,
    MODELS as MODELS,
    build_evaluation_cells as build_evaluation_cells,
    finalize_campaign as finalize_campaign,
    freeze_campaign as freeze_campaign,
    main as main,
    run_preflight as run_preflight,
    run_shard as run_shard,
    status_campaign as status_campaign,
)

__all__ = [
    "DOMAINS",
    "EXPECTED_CELLS",
    "EXPECTED_CHECKPOINTS",
    "EXPECTED_PREFLIGHTS",
    "EXPECTED_SHARDS",
    "build_evaluation_cells",
    "finalize_campaign",
    "freeze_campaign",
    "run_preflight",
    "run_shard",
    "status_campaign",
]


if __name__ == "__main__":
    main()

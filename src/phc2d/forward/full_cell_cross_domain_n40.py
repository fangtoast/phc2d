"""Compatibility exports for :mod:`phc2d.workflows.forward.multidomain.cross_domain`."""

from phc2d.workflows.forward.multidomain.cross_domain import (
    ALL_MODELS as ALL_MODELS,
    BOOTSTRAP_REPLICATES as BOOTSTRAP_REPLICATES,
    DOMAINS as DOMAINS,
    DOMAIN_FAMILY as DOMAIN_FAMILY,
    DOMAIN_LANE as DOMAIN_LANE,
    EXPECTED_CELLS as EXPECTED_CELLS,
    EXPECTED_CHECKPOINTS as EXPECTED_CHECKPOINTS,
    FIXED_BATCHES as FIXED_BATCHES,
    JOINT_MODEL as JOINT_MODEL,
    MODELS as MODELS,
    SHARDS as SHARDS,
    SHARD_OFFSETS as SHARD_OFFSETS,
    _metric_rows as _metric_rows,
    _normalizer as _normalizer,
    _predict as _predict,
    build_evaluation_cells as build_evaluation_cells,
    finalize_campaign as finalize_campaign,
    freeze_campaign as freeze_campaign,
    main as main,
    run_preflight as run_preflight,
    run_shard as run_shard,
    sha256_array as sha256_array,
    sha256_file as sha256_file,
    status_campaign as status_campaign,
)

__all__ = [
    "DOMAINS",
    "MODELS",
    "SHARDS",
    "build_evaluation_cells",
    "freeze_campaign",
    "run_preflight",
    "run_shard",
    "finalize_campaign",
    "status_campaign",
]


if __name__ == "__main__":
    main()

"""Compatibility exports for :mod:`phc2d.workflows.forward.model_upgrades.held_out`."""

from phc2d.workflows.forward.model_upgrades.held_out import (
    DIRECT_BASELINES as DIRECT_BASELINES,
    SHORT_NAMES as SHORT_NAMES,
    _write_csv as _write_csv,
    build_test_manifest as build_test_manifest,
    finalize_test_campaign as finalize_test_campaign,
    main as main,
    run_test_task as run_test_task,
)

__all__ = [
    "build_test_manifest",
    "finalize_test_campaign",
    "run_test_task",
]


if __name__ == "__main__":
    main()

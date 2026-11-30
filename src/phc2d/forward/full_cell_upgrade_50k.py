"""Compatibility exports for :mod:`phc2d.workflows.forward.model_upgrades.confirmation`."""

from phc2d.workflows.forward.model_upgrades.confirmation import (
    CONFIGS as CONFIGS,
    MODEL_NAMES as MODEL_NAMES,
    WAVES as WAVES,
    build_50k_manifest as build_50k_manifest,
    main as main,
)

__all__ = [
    "WAVES",
    "build_50k_manifest",
]


if __name__ == "__main__":
    main()

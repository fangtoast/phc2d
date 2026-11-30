"""Compatibility exports for gap multiseed comparison."""

from phc2d.workflows.data.gap_acquisition.analysis import (
    compare_multiseed as compare,
    prepare_multiseed as prepare,
    multiseed_main as main,
)

__all__ = ['compare', 'prepare', 'main']


if __name__ == "__main__":
    main()

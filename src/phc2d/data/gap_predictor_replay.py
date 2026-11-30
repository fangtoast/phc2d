"""Compatibility exports for gap predictor replay."""

from phc2d.workflows.data.gap_acquisition.analysis import (
    compare_predictor_replay as compare,
    predictor_replay_main as main,
)

__all__ = ['compare', 'main']


if __name__ == "__main__":
    main()

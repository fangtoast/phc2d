"""Compatibility imports for :mod:`phc2d.inverse.generative.band_training`."""

from phc2d.inverse.generative.band_training import (
    benchmark_gpu as benchmark_gpu,
    finetune as finetune,
    geometry_metrics as geometry_metrics,
    main as main,
    pretrain as pretrain,
)


if __name__ == "__main__":
    main()

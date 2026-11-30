"""Configuration and entry points for forward training and evaluation.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path

from phc2d.forward.config import ForwardRunConfig, load_forward_run_config


def run_forward_train(config_path: str | Path) -> Path:
    """Train the forward model specified by a configuration and return its run directory."""
    from phc2d.forward.training.native import run_forward_train as train

    return train(config_path)


def run_forward_eval(config_path: str | Path) -> Path:
    """Evaluate the configured forward model and return its run directory."""
    from phc2d.forward.evaluation.native import run_forward_eval as evaluate

    return evaluate(config_path)


def run_forward_benchmark(config_path: str | Path) -> Path:
    """Run the forward benchmark specified by a configuration."""
    from phc2d.workflows.forward.benchmark.run import run_forward_benchmark as benchmark

    return benchmark(config_path)


__all__ = [
    "ForwardRunConfig",
    "load_forward_run_config",
    "run_forward_benchmark",
    "run_forward_eval",
    "run_forward_train",
]

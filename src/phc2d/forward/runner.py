"""Compatibility exports for runner.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.forward.evaluation.native import run_forward_eval
from phc2d.forward.training.native import (
    fit_forward_config as _run_forward_train,
    run_forward_train,
)
from phc2d.workflows.forward.benchmark.evidence import write_benchmark_report as _write_benchmark_report
from phc2d.workflows.forward.benchmark.run import run_forward_benchmark

__all__ = [
    "run_forward_train",
    "run_forward_eval",
    "run_forward_benchmark",
]

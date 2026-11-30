"""Render the metric summary of a forward prediction run.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

from phc2d.plot import plot_metric_report


def save_metric_figure(run_dir: Path, metrics: Mapping[str, Any]) -> None:
    try:
        plot_metric_report(metrics, run_dir / "figures" / "metrics.png", title="Forward smoke metrics")
    except Exception as exc:  # pragma: no cover - figure is auxiliary, artifacts still valid
        logging.getLogger(__name__).warning("Could not write metric figure: %s", exc)

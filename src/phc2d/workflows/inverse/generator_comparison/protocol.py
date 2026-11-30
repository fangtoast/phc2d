"""Generator comparison method roster and replay evidence contract."""

from __future__ import annotations

from typing import Any, Callable

import numpy as np

from phc2d.workflows.inverse.generator_comparison.inputs import METHODS

SolverFn = Callable[..., tuple[np.ndarray, dict[str, Any]]]
TRAINABLE_METHODS = METHODS[1:]
POSTREPAIR_EVIDENCE_STATUS = "single_seed_20_target_pilot"

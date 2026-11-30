"""Protocol for frozen forward surrogates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any, Protocol

import numpy as np


class SurrogatePredictor(Protocol):
    """Array prediction capability used for candidate ranking."""

    def predict(self, candidates: Any, /) -> np.ndarray:
        """Return predictions in the training target's physical units."""


class ForwardSurrogateAdapter(SurrogatePredictor, Protocol):
    """Array and tensor predictions from a frozen forward or query surrogate."""

    def predict_torch(
        self, rho: Any, *, standardized: bool = False, no_grad: bool = False
    ) -> Any:
        """Predict on the model device, optionally in checkpoint-normalized units.

        Band predictions have shape (batch, k, band). The default preserves the
        caller's gradient context. Standardized output requires an explicit
        training normalizer and is unavailable for physical-output checkpoints.
        """


def predict_bands_torch(
    predictor: Any, inputs: Any, *, standardized: bool = False, no_grad: bool = False
) -> Any:
    """Call the tensor contract, including older injected prediction objects."""
    predict = getattr(predictor, "predict_torch", None)
    if callable(predict):
        return predict(inputs, standardized=standardized, no_grad=no_grad)
    method = "predict_normalized_tensor" if standardized else "predict_tensor"
    legacy = getattr(predictor, method, None)
    if not callable(legacy):
        if standardized:
            raise ValueError("standardized output requires a checkpoint target normalizer")
        raise TypeError(f"predictor must implement predict_torch or {method}")
    if no_grad:
        import torch

        with torch.no_grad():
            result = legacy(inputs)
            if not torch.is_tensor(result):
                raise ValueError("predictor must return a tensor")
            return result.detach()
    return legacy(inputs)

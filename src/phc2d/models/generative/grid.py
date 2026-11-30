"""Grid model construction."""

from __future__ import annotations

from typing import Any



def _validate_image_shape(input_shape: Any) -> tuple[int, int, int]:
    shape = tuple(int(value) for value in input_shape)
    if len(shape) == 2:
        channels, height, width = 1, shape[0], shape[1]
    elif len(shape) == 3:
        channels, height, width = shape
    else:
        raise ValueError("input_shape must be (H, W) or (C, H, W)")
    if min(channels, height, width) <= 0:
        raise ValueError("input_shape dimensions must be positive")
    return channels, height, width

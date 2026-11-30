"""Forward-surrogate protocols shared by training and inverse design.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.surrogates.base import ForwardSurrogateAdapter, SurrogatePredictor, predict_bands_torch
from phc2d.surrogates.full_cell import FrozenBandAdapter

__all__ = ["ForwardSurrogateAdapter", "FrozenBandAdapter", "SurrogatePredictor", "predict_bands_torch"]

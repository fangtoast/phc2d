"""Compatibility exports for full cell training.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.inverse.generative.full_cell.config import (
    load_full_cell_stage_a_preflight_config,
    load_full_cell_stage_a_train_config,
)
from phc2d.inverse.generative.full_cell.datasets import (
    FullCellInverseVariantDataset,
    load_full_cell_inverse_variant_datasets,
)
from phc2d.inverse.generative.full_cell.preflight import run_full_cell_stage_a_preflight
from phc2d.inverse.generative.full_cell.training import run_full_cell_stage_a_train
from phc2d.models.generative.analytic_stage_a import (
    AnalyticStageAModel as _AnalyticStageAModel,
    FULL_CELL_STAGE_A_METHODS,
)

__all__ = [
    "FULL_CELL_STAGE_A_METHODS",
    "FullCellInverseVariantDataset",
    "load_full_cell_stage_a_preflight_config",
    "load_full_cell_stage_a_train_config",
    "load_full_cell_inverse_variant_datasets",
    "run_full_cell_stage_a_preflight",
    "run_full_cell_stage_a_train",
]

"""Compatibility exports for the full-cell analytic inverse codec.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.inverse.generative.full_cell.codec import (
    FULL_CELL_ANALYTIC_CODEC_VERSION,
    FULL_CELL_ANALYTIC_OUTPUT_REPR,
    FULL_CELL_VARIANTS,
    FullCellAnalyticCodec,
    PRODUCTION_PHYSICAL_WIDTHS,
    fit_full_cell_analytic_codecs,
    fit_full_cell_analytic_codecs_from_hdf5,
    full_cell_variant_id,
    load_full_cell_analytic_codecs,
    save_full_cell_analytic_codecs,
)

__all__ = [
    "FULL_CELL_ANALYTIC_CODEC_VERSION",
    "FULL_CELL_ANALYTIC_OUTPUT_REPR",
    "FULL_CELL_VARIANTS",
    "PRODUCTION_PHYSICAL_WIDTHS",
    "FullCellAnalyticCodec",
    "fit_full_cell_analytic_codecs",
    "fit_full_cell_analytic_codecs_from_hdf5",
    "full_cell_variant_id",
    "load_full_cell_analytic_codecs",
    "save_full_cell_analytic_codecs",
]

"""Public gallery API. Solver-backed execution lives in phc2d.workflows.physics."""

from phc2d.plot.eigenfield_plates import normalized_electric_energy_density, sampled_gxm_path
from phc2d.workflows.physics.eigenfield_gallery import (
    GalleryDataset,
    GapEdgeSelection,
    build_full_cell_sample_gallery,
    infer_full_cell_stratum,
    select_largest_gap_edge,
    select_stratified_test_indices,
)

__all__ = ['GalleryDataset', 'GapEdgeSelection', 'build_full_cell_sample_gallery', 'infer_full_cell_stratum', 'normalized_electric_energy_density', 'sampled_gxm_path', 'select_largest_gap_edge', 'select_stratified_test_indices']

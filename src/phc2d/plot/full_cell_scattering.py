"""Public gallery API. Solver-backed execution lives in phc2d.workflows.physics."""

from phc2d.plot.scattering_plates import (
    normalize_response_for_display,
    poynting_quiver_samples,
)
from phc2d.workflows.physics.scattering_gallery import (
    build_full_cell_scattering_gallery,
)

__all__ = ['build_full_cell_scattering_gallery', 'normalize_response_for_display', 'poynting_quiver_samples']

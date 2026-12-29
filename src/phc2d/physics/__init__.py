"""Physics operators for sampled bands, effective media and fields.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.physics.anisotropic_bloch_pwe import (
    AnisotropicBlochOperator,
    fold_time_reversal_kpoints,
    make_circular_g_basis,
    resolve_multivalley_feature_names,
)
from phc2d.physics.bandgaps import AdjacentBandGap, enumerate_adjacent_gaps
from phc2d.physics.eigen_residual import (
    canonicalize_complex_efield,
    derive_epsilon_on_field_grid,
    evaluate_te_bloch_eigen_residual,
    make_deterministic_random_efield,
)
from phc2d.physics.effective_medium import (
    FoldedSquareLatticeFrequencies,
    effective_refractive_index,
    folded_square_lattice_frequencies,
)
from phc2d.physics.torch_eigen_residual import (
    derive_epsilon_on_field_grid_torch,
    evaluate_te_bloch_eigen_residual_torch,
    pino_te_physics_loss,
)
from phc2d.physics.guided_objective import (
    apply_pwe_guidance,
    make_x0_pwe_guidance,
    target_band_objective,
)

__all__ = [
    "AnisotropicBlochOperator",
    "fold_time_reversal_kpoints",
    "make_circular_g_basis",
    "resolve_multivalley_feature_names",
    "AdjacentBandGap",
    "enumerate_adjacent_gaps",
    "FoldedSquareLatticeFrequencies",
    "canonicalize_complex_efield",
    "derive_epsilon_on_field_grid",
    "evaluate_te_bloch_eigen_residual",
    "make_deterministic_random_efield",
    "effective_refractive_index",
    "folded_square_lattice_frequencies",
    "derive_epsilon_on_field_grid_torch",
    "evaluate_te_bloch_eigen_residual_torch",
    "pino_te_physics_loss",
    "apply_pwe_guidance",
    "make_x0_pwe_guidance",
    "target_band_objective",
]

"""K5 two-track validation contracts."""

import numpy as np
import pytest

from phc2d.workflows.physics.narrow_audit import canonical, classify
from phc2d.workflows.physics.pwe_calibration import score
from phc2d.physics.anisotropic_bloch_pwe import AnisotropicBlochOperator


def test_narrow_gate_and_torus():
    assert len(canonical([[0.5, 0], [-0.5, 0], [0.25, 0.125], [-0.25, -0.125]])) == 2
    for gap, label in [(0, "B"), (-0.001, "B"), (0.00009, "C"), (0.00011, "A")]:
        assert classify([[[0, gap]] * 2] * 3, 0.00005)["category"] == label
    assert classify([[[0, 0.01]] * 2, [[0, 0.003]] * 2], 0.00005)["category"] == "C"


def test_hard_edges():
    truth = np.array([[[1.0, 3.0, 5.0], [2.0, 4.0, 6.0]]])
    pred = truth.copy()
    pred[0, 1, 0] = 3.0
    assert score(pred, truth)["fn"] == [1, 0]
    assert score(truth, pred)["fp"] == [1, 0]


def test_eigensolver_equivalence():
    torch = pytest.importorskip("torch")
    op = AnisotropicBlochOperator((16, 16), k_grid_side=5, max_g2=4, num_bands=4)
    x = torch.rand((1, 16, 16), dtype=torch.double, requires_grad=True)
    ref = op.dispersion_torch(x)
    grad = torch.autograd.grad(ref[:, :, 1:].sum(), x)[0]
    for backend in ["native", "cpu", "chunked"]:
        w = op.dispersion_torch(x, backend=backend)
        torch.testing.assert_close(ref, w)
        torch.testing.assert_close(grad, torch.autograd.grad(w[:, :, 1:].sum(), x)[0])
    with pytest.raises(ValueError):
        op.dispersion_torch(x, backend="none")


@pytest.mark.parametrize("hole", [False, True])
def test_mpb_refinement_monotonic(hole):
    mp = pytest.importorskip("meep")
    mp.verbosity(0)
    from phc2d.solvers.full_cell import (
        FullCellMpbBandSolverConfig,
        solve_uniform_medium_mpb,
        solve_circular_air_hole_mpb,
    )
    from phc2d.physics.bz_gap_refinement import propose_gap_extrema_refinement_points
    from phc2d.workflows.physics.k5_validation import gaps

    cfg = FullCellMpbBandSolverConfig(4, 16, "TE", 1, 8.9, eigensolver_tolerance=1e-9)

    def solve(k):
        if hole:
            return solve_circular_air_hole_mpb(center=(0, 0), radius=0.25, k_points=k, config=cfg)[
                0
            ]
        return solve_uniform_medium_mpb(1.0, k_points=k, config=cfg)[0]

    k = np.array([[0.0, 0.0], [0.3, 0.3], [0.3, 0.0]])
    w = solve(k)
    extra = propose_gap_extrema_refinement_points(k, w, step=0.1)
    assert (gaps(np.vstack([w, solve(extra)])) <= gaps(w)).all()


def test_packed_callback_agrees_with_binary_structure():
    from phc2d.solvers.full_cell import binary_material_selector, FullCellStructureSpec

    params = dict(
        modes=[dict(mx=1, my=2, cos=0.5, sin=0.04), dict(mx=-1, my=1, cos=-0.5, sin=0.23)],
        threshold=0.0,
        normalization_mean=0.0,
        normalization_std=1.0,
    )
    structure = FullCellStructureSpec(
        sample_id="packed",
        generator_family="unified_fourier_binary",
        material_kind="binary",
        parameters=params,
        parameter_names=("threshold",),
        parameter_vector=(0.0,),
        parameter_mask=(True,),
        metadata={},
    )
    selector = binary_material_selector(structure)
    coords = np.vstack(([0.0, 0.0], np.random.default_rng(11).random((120, 2)) - 0.5))
    np.testing.assert_array_equal(
        [selector(x, y) for x, y in coords], structure.evaluate_material_weight(*coords.T)
    )

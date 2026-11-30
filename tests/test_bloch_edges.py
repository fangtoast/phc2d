import numpy as np
import pytest

from phc2d.inverse.search.binary_interfaces import refine_binary_interfaces
from phc2d.physics.bloch_edges import BlochEdgeOperator

torch = pytest.importorskip("torch")


def test_homogeneous_cell_matches_plane_wave_dispersion():
    points = np.array([[0.12, 0.27], [0.36, 0.07]])
    op = BlochEdgeOperator((15, 17), points, cutoff=2)
    grid = np.array([(x, y) for x in range(-2, 3) for y in range(-2, 3)])
    bands = np.sort(np.linalg.norm(points[:, None] + grid, axis=-1) / np.sqrt(8.9), axis=1)
    edges, active, separation = op.evaluate(torch.ones((1, 15, 17), dtype=torch.uint8))
    np.testing.assert_allclose(edges[0], [bands[:, 3].max(), bands[:, 4].min()], atol=1e-12)
    assert active[0].tolist() == [bands[:, 3].argmax(), bands[:, 4].argmin()]
    for j, band in enumerate((3, 4)):
        at = bands[active[0, j]]
        expected = min(at[band] - at[band-1], at[band+1] - at[band], np.ptp(bands[:, band]))
        np.testing.assert_allclose(separation[0, j], expected, atol=1e-12)


def test_isolated_edge_derivative_and_periodic_translation():
    rng = torch.Generator().manual_seed(8)
    logits = torch.randn((1, 15, 17), dtype=torch.float64, generator=rng, requires_grad=True)
    direction = torch.randn(logits.shape, dtype=logits.dtype, generator=rng)
    op = BlochEdgeOperator((15, 17), [[0.17, 0.22], [0.41, -0.07]], cutoff=2)
    edges, active, separation = op.evaluate(logits.sigmoid())
    assert (separation > 1e-6).all()
    translated, indices, _ = op.evaluate(logits.sigmoid().roll((2, -5), dims=(1, 2)))
    torch.testing.assert_close(edges, translated)
    torch.testing.assert_close(active, indices)
    h = 1e-5
    finite = (op.evaluate((logits + h * direction).sigmoid())[0]
              - op.evaluate((logits - h * direction).sigmoid())[0]) / (2 * h)
    for band in (0, 1):
        gradient = torch.autograd.grad(edges[0, band], logits, retain_graph=(band == 0))[0]
        torch.testing.assert_close((gradient * direction).sum(), finite[0, band], atol=1e-8, rtol=1e-5)


def test_rejects_aliasing_and_tracks_tied_extrema():
    with pytest.raises(ValueError, match="resolve"):
        BlochEdgeOperator((8, 16), [[0, 0]], cutoff=2)
    op = BlochEdgeOperator((15, 17), [[0.13, 0.24], [0.13, 0.24]], cutoff=2)
    mask = torch.zeros((1, 15, 17), dtype=torch.float64)
    assert (op.evaluate(mask)[2] == 0).all()
    with pytest.raises(ValueError, match="configured grid"):
        op.evaluate(mask.transpose(1, 2))


def test_projected_edits_preserve_binary_cells_and_satisfied_requests():
    op = BlochEdgeOperator((15, 17), [[0.17, 0.22], [0.41, -0.07]], cutoff=2)
    mask = (torch.rand((15, 17), generator=torch.Generator().manual_seed(14)) > 0.6).byte()
    common = dict(margin=0.001, flip_counts=(1, 4), rounds=2)
    unchanged, _ = refine_binary_interfaces(op, mask, [0.55, 0.568], [0.56, 0.564], 0.57, **common)
    torch.testing.assert_close(unchanged, mask)
    edited, trace = refine_binary_interfaces(op, mask, [0.55, 0.58], [0.56, 0.564], 0.57, **common)
    assert edited.dtype == torch.uint8 and torch.all((edited == 0) | (edited == 1))
    assert trace[-1]["candidate_losses"][trace[-1]["chosen"]] < trace[0]["candidate_losses"][0]

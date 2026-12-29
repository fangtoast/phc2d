import numpy as np
import pytest

from phc2d.inverse.local_edits import matched_boundaries
from phc2d.models.band.edit_response import build_band_edit, response_edges


@pytest.mark.parametrize("add", [True, False])
def test_matched_edits(add):
    mask = np.zeros((64, 64), dtype=np.uint8)
    mask[:, :3] = 1
    mask[:, 23:42] = 1
    thin, thick = matched_boundaries(mask, 8, add=add)
    assert thin[2] < thick[2]
    for child, _, _ in (thin, thick):
        assert (mask != child).sum() == 8
        assert int(child.sum()) - int(mask.sum()) == (8 if add else -8)
    assert matched_boundaries(mask * 0, 8, add=add) is None


def test_response_identity_and_extrema_switch():
    torch = pytest.importorskip("torch")
    model = build_band_edit(bands=4, width=8)
    a, b = torch.randn(2, 2, 1, 16, 16)
    k, n = torch.rand(5, 2), torch.tensor([0, 2])
    d = model(a, b, n, k)
    assert d.shape == (2, 5, 2)
    torch.testing.assert_close(d, -model(b, a, n, k))
    torch.testing.assert_close(model(a, a, n, k), torch.zeros_like(d))
    parent = torch.tensor([[[2., 4.], [1., 5.]]])
    delta = torch.tensor([[[0., 0.], [2., -2.]]])
    assert tuple(map(float, response_edges(parent, delta))) == (3., 3.)


def test_common_grid_excludes_adaptive_queries_but_keeps_dense_edges():
    import io
    from phc2d.workflows.inverse.design_diagnostics.edit_pairs import aligned_pair, action_summary

    data = io.BytesIO()
    np.savez(data, k_points=[[0, 1], [1, 1], [0, 0]], bands=[[1, 8], [4, 6], [2, 7]])
    aligned, edges = aligned_pair(data.getvalue(), [[0, 0], [0, 1]], 1)
    np.testing.assert_array_equal(aligned, [[2, 7], [1, 8]])
    assert edges == (4, 6)
    bands = np.array([[[1, 2], [1, 5], [1, 3]]] * 2)
    stats = action_summary(bands, np.zeros((2, 3)), [[1, 1, 1], [1, 1, 0]], 4, [1, 0])
    assert stats['repaired'] == stats['complete'] == 1
    assert stats['regret'] == 0 and stats['total'] == 2


def test_periodic_neck_has_wider_material_on_both_sides():
    from phc2d.inverse.local_edits import neck_sites

    a = np.zeros((64, 64), dtype=np.uint8)
    a[:, 10:24] = 1
    a[[63, 0, 1], 14:24] = 0
    widths = neck_sites(a)
    assert widths[0, 10] == 4
    assert not np.isfinite(widths[30, 10])
    for add in (True, False):
        thin, thick = matched_boundaries(a, 8, add=add, require_neck=True)
        assert thin[2] < thick[2]
        assert (thin[0] != a).sum() == (thick[0] != a).sum() == 8


def test_choice_scores_and_paired_regret():
    from phc2d.workflows.inverse.design_diagnostics.edit_pairs import edit_scores, paired_regret

    torch = pytest.importorskip("torch")
    model = build_band_edit(bands=4, width=8)
    masks = torch.zeros(2, 3, 1, 16, 16)
    parent = torch.tensor([[[1., 5.], [2., 4.]]] * 2)
    for method in ('forward', 'siamese', 'response'):
        s = edit_scores(model, method, masks, torch.tensor([0, 1]), torch.rand(2, 2),
                        parent, torch.tensor([3., 5.]), .01, .1)
        torch.testing.assert_close(s, torch.tensor([1., -1.]).expand(2, 3, 2))
    margins = np.array([[[0, 0], [1, 3]], [[0, 0], [9, 9]]])
    stats = paired_regret(margins, [[1, 1]] * 2, [[0, 0]] * 2, [True, False], seed=1)
    assert stats == {'families': 1, 'difference': -2., 'interval': [-2., -2.]}

import numpy as np
import pytest

from phc2d.models.band.sparse_spectrum import build_sparse_spectrum
from phc2d.workflows.inverse.design_diagnostics.spectral_replay import support_index, training_rows


def test_periodic_neighbor_and_anchors():
    torch = pytest.importorskip("torch")
    k = [[-.49, 0], [0., .25], [.49, 0]]
    model = build_sparse_spectrum(k[:2], k, neighbors=1, width=8, scale=.01)
    x = torch.tensor([[[.75, .76], [.71, .73]]])
    result = model(x)
    torch.testing.assert_close(result[:, :2], x, rtol=0, atol=0)
    torch.testing.assert_close(model(x, interpolate_only=True)[:, 2], x[:, 0])
    torch.testing.assert_close(model(x + .2), result + .2)
    assert (result[..., 1] >= result[..., 0]).all()
    result.sum().backward()
    assert any(p.grad.abs().sum() > 0 for p in model.parameters())
    with pytest.raises(ValueError):
        model(x[:, :1])


def test_disjoint_training_and_unique_mask_band():
    x = np.array([[1, 2], [1, 3], [1, 4], [5, 6]])
    assert list(training_rows(x, [0, 0, 1, 0], 3)) == [0, 2]
    x[3, 1] = 1
    with pytest.raises(ValueError, match="validation"):
        training_rows(x, [0, 0, 1, 0], 3)


def test_index_alignment():
    k = np.array([[0., 0.], [0., .125]])
    assert list(support_index(k, k[::-1])) == [1, 0]
    with pytest.raises(ValueError):
        support_index(k, k + .1)
    with pytest.raises(ValueError):
        support_index(k.repeat(2, axis=0), k)


def test_choice_recovery_and_incomplete_denominator():
    from phc2d.workflows.inverse.design_diagnostics.spectral_decisions import decision_report

    edges = np.array([[[0., 1.], [.2, .9]], [[.2, .8], [0., 1.]], [[0., 1.], [.4, .6]]])
    ok = np.ones((3, 2), dtype=bool)
    ok[-1, 1] = False
    scores = {"fit/model/" + name: np.eye(2)[[0, 0, 0] if name == "known" else [1, 1, 1]][None, ..., None]
              for name in ("known", "proxy", "center84", "idw", "learned")}
    result, _ = decision_report(scores, (edges, np.zeros_like(ok, dtype=float), ok), [.5], dict(seed=8, draws=30))
    row = result["fit/model/learned"]
    assert (row["wrong"], row["corrected_by_known"], row["newly_wrong"]) == (1, 1, 1)
    assert row["regret"] == pytest.approx(.1)
    assert row["vs_known"]["families"] == 2


def test_bootstrap_preserves_shared_noise():
    from phc2d.workflows.inverse.design_diagnostics.generated_spectra import noise_contrast

    noise = np.array([0, 0, 1, 1])
    delta = np.array([.2, -.2, .3, 999.])
    out = noise_contrast(delta, noise, np.array([True, True, True, False]), seed=1, draws=500)
    assert out["delta"] == pytest.approx(.1)
    assert out["interval"] == pytest.approx([0., .3])


def test_order_audit_distinguishes_real_reversal_from_grid_error(tmp_path):
    import json

    from phc2d.workflows.inverse.design_diagnostics.spectral_decisions import audit_order

    edges = np.array([[[.4, .6], [.3, .7], [.2, .8]]]*3)
    grid = edges.copy()
    grid[0, 1] = [.1, .9]
    valid = np.ones((3, 3), bool)
    valid[2, 2] = False
    np.savez(tmp_path / "aligned.npz", edges=edges, omega=grid[:, :, None],
             error=np.full_like(valid, .01, dtype=float), converged=valid)
    actions = {"p": {"fit/model/learned": [[2], [0], [1]], "fit/model/known": [[1], [1], [1]]}}
    config = dict(replay=tmp_path, primary="B1/fit/model/learned_minus_center84", targets={1: [.5]})
    audit_order(tmp_path, config, "p", actions)
    report = json.loads((tmp_path / "residual.json").read_text())
    assert report["grid_disagreements"] == 1
    assert report["residual"] == report["edit_reversals"] == report["resolved"] == 1
    assert report["cases"][0]["family"] == 1

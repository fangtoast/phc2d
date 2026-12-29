"""Regression tests for paired material replays and signed frequency widths."""
import json
import numpy as np
import pytest

from phc2d.replay import generated_masks as gm
from phc2d.inverse.generative.surrogate_guidance import band_width_score


def test_material_identity_and_extension(tmp_path, monkeypatch):
    seen = []
    def solve(mask, points, path, *, epsilon_material, **kwargs):
        seen.append(epsilon_material)
        return np.tile(np.arange(1, 11, dtype=float), (len(points), 1)), {}
    monkeypatch.setattr(gm, "solve_mask_stage", solve)
    mask = np.eye(8)
    out = tmp_path / "ref"
    gm.refine_mask(mask, out, lower_band=2, epsilon_material=11.4)
    gm.extend_refinement(mask, out, tmp_path / "high")
    assert set(seen) == {11.4}
    assert json.loads((out / "identity.json").read_text())["epsilon_material"] == 11.4
    with pytest.raises((ValueError, RuntimeError)):
        gm.refine_mask(mask, out, lower_band=2)
    assert gm.solver_config(64).epsilon_material == 8.9
    for value in (1, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            gm.solver_config(64, epsilon_material=value)


def test_relative_width_derivative():
    torch = pytest.importorskip("torch")
    x = torch.tensor([[.4, .5], [.5, .4]], dtype=torch.float64, requires_grad=True)
    fn = lambda a: band_width_score(a, relative=True)
    assert torch.autograd.gradcheck(fn, (x,))
    np.testing.assert_allclose(fn(x).detach().numpy(), [2/9, -2/9])
    np.testing.assert_allclose(band_width_score(x, relative=False).detach().numpy(), [.1, -.1])

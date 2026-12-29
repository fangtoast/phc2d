"""Unit tests for EXP-PHY-010 / EXP-INV-896 anisotropic multi-valley Bloch-PWE laws and guidance."""
from __future__ import annotations

import numpy as np
import pytest

from phc2d.inverse.generative.law_guidance import make_physlaw_guidance
from phc2d.inverse.generative.multivalley_laws import MultiValleyPWELawSpec, load_any_physlaw_spec
from phc2d.physics.anisotropic_bloch_pwe import (
    AnisotropicBlochOperator,
    fold_time_reversal_kpoints,
    make_circular_g_basis,
)
from phc2d.workflows.inverse.multivalley_pwe_discovery import (
    fit_multivalley_pwe_law_spec,
    propose_binary_boundary_flip_edit,
)
from phc2d.workflows.inverse.physlaw_campaign import rank_analytic_best_of_n
from phc2d.workflows.inverse.physlaw_extended_discovery import extract_extended_differentiable_features

torch = pytest.importorskip("torch")


def test_homogeneous_cell_matches_exact_folded_plane_wave_dispersion():
    op = AnisotropicBlochOperator((16, 16), k_grid_side=5, max_g2=9, num_bands=8, anisotropic=True)
    g_grid = make_circular_g_basis(9)
    expected = np.sort(
        np.linalg.norm(op.k_tr_np[:, None, :] + g_grid[None, :, :], axis=-1) / np.sqrt(8.9),
        axis=1,
    )[:, :8]
    freqs = op.dispersion_torch(torch.ones((1, 16, 16), dtype=torch.float64))[0].numpy()
    np.testing.assert_allclose(freqs, expected, atol=1e-10)


def test_exact_periodic_translation_and_d4_symmetry_invariance_plus_degeneracy_free_gradients():
    rng = torch.Generator().manual_seed(42)
    u = torch.rand((1, 16, 16), dtype=torch.float64, generator=rng)
    op = AnisotropicBlochOperator((16, 16), k_grid_side=5, max_g2=5, num_bands=10, anisotropic=True)

    base = op.extract_features_torch(u, lower_band=8)
    base_vec = torch.stack([base[k] for k in op.feature_names], dim=1)

    # Periodic torus shift invariance
    shifted = op.extract_features_torch(u.roll(shifts=(3, -5), dims=(1, 2)), lower_band=8)
    shifted_vec = torch.stack([shifted[k] for k in op.feature_names], dim=1)
    torch.testing.assert_close(base_vec, shifted_vec, atol=1e-10, rtol=1e-10)

    # Full 8-element D4 group invariance (4 rotations x mirror reflection)
    for flip in (False, True):
        cand = u.flip(-1) if flip else u
        for rot in range(4):
            rot_cand = torch.rot90(cand, k=rot, dims=(1, 2))
            d4_feats = op.extract_features_torch(rot_cand, lower_band=8)
            d4_vec = torch.stack([d4_feats[k] for k in op.feature_names], dim=1)
            torch.testing.assert_close(base_vec, d4_vec, atol=1e-10, rtol=1e-10)

    # Finite-difference gradient check on asymmetric cell
    logits = torch.randn((1, 16, 16), dtype=torch.float64, generator=rng, requires_grad=True)
    direction = torch.randn_like(logits)
    f_out = op.extract_features_torch(logits.sigmoid(), lower_band=4)
    scalar = f_out["mv_w_t0"].sum() + 0.3 * f_out["mv_vgap_min"].sum()
    grad = torch.autograd.grad(scalar, logits)[0]
    assert torch.isfinite(grad).all()
    eps = 1e-5
    fp = op.extract_features_torch((logits + eps * direction).sigmoid(), lower_band=4)
    fm = op.extract_features_torch((logits - eps * direction).sigmoid(), lower_band=4)
    fd = ((fp["mv_w_t0"] + 0.3 * fp["mv_vgap_min"]) - (fm["mv_w_t0"] + 0.3 * fm["mv_vgap_min"])) / (2.0 * eps)
    torch.testing.assert_close((grad * direction).sum(), fd.sum(), atol=1e-6, rtol=1e-4)

    # Degeneracy safety: strictly uniform C4-symmetric grid has exact Gamma/M degeneracies -> must not NaN!
    sym_u = torch.full((1, 16, 16), 0.5, dtype=torch.float64, requires_grad=True)
    sym_loss = op.extract_features_torch(sym_u, lower_band=4)["mv_w_t0"].sum()
    sym_grad = torch.autograd.grad(sym_loss, sym_u)[0]
    assert torch.isfinite(sym_grad).all()


def test_multivalley_law_spec_roundtrip_guidance_reranking_and_boundary_edit(tmp_path):
    rng = np.random.default_rng(123)
    masks = (rng.random((12, 16, 16)) > 0.45).astype(np.uint8)
    op = AnisotropicBlochOperator((16, 16), k_grid_side=5, max_g2=5, num_bands=10, anisotropic=True)
    mv_feats = op.extract_features_numpy(masks, lower_band=4)
    ext_feats = extract_extended_differentiable_features(masks, include_soft_topology=False)
    merged = {**mv_feats, **ext_feats}
    yw = mv_feats["mv_w_t0"] + 0.01 * rng.normal(size=12)
    yc = 0.5 * (mv_feats["mv_lo_t0"] + mv_feats["mv_hi_t0"])

    spec = fit_multivalley_pwe_law_spec(
        4, merged, yw, yc, grid_shape=(16, 16), k_grid_side=5, max_g2=5, include_spectral_residual=True
    )
    assert isinstance(spec, MultiValleyPWELawSpec)
    json_path = tmp_path / "band_04_mv.json"
    spec.save_json(json_path)
    loaded = load_any_physlaw_spec(json_path)
    assert isinstance(loaded, MultiValleyPWELawSpec)

    # NumPy vs PyTorch parity
    wn, cn, dn = loaded.predict_numpy(masks[:3])
    wt, ct, dt = loaded.predict_torch(torch.tensor(masks[:3], dtype=torch.float64))
    np.testing.assert_allclose(wn, wt.detach().numpy(), atol=1e-7)
    np.testing.assert_allclose(cn, ct.detach().numpy(), atol=1e-7)
    np.testing.assert_allclose(dn, dt.detach().numpy(), atol=1e-6)

    # Plug-and-play compatibility with make_physlaw_guidance (G6 + Periodic TV)
    cb = make_physlaw_guidance(
        loaded, mode="G6", target_center=0.56, target_width=0.06,
        step_size=0.5, first_timestep=42, last_timestep=4, lambda_tv=0.05, binarization_mode="soft",
    )
    x0 = torch.randn((2, 1, 16, 16), dtype=torch.float32)
    guided = cb(x0, torch.tensor([20, 20]))
    assert guided.shape == x0.shape and torch.isfinite(guided).all()
    assert not torch.allclose(guided, x0)

    # Plug-and-play compatibility with rank_analytic_best_of_n & binary boundary flip
    ranked = rank_analytic_best_of_n(masks[:6], loaded, target_freq=0.56, top_k=2)
    assert len(ranked["selected_indices"]) == 2
    edited, edit_info = propose_binary_boundary_flip_edit(masks[0], loaded, target_freq=0.56, flip_budget=6)
    assert edited.shape == (16, 16) and edited.dtype == np.uint8
    assert 0 <= edit_info["flipped_pixels"] <= 6

    # Verify propose_binary_boundary_flip_edit also works with AnalyticLawSpec (regression test)
    from phc2d.workflows.inverse.physlaw_extended_discovery import fit_extended_analytic_law_spec
    lin_spec = fit_extended_analytic_law_spec(4, ext_feats, yw, yc, variant="M2_HO_TRI")
    edited_lin, info_lin = propose_binary_boundary_flip_edit(
        masks[0], lin_spec, target_freq=0.56, flip_budget=6, device="cpu"
    )
    assert edited_lin.shape == (16, 16) and 0 <= info_lin["flipped_pixels"] <= 6


def test_fold_time_reversal_kpoints_weights_sum_to_one():
    pts = np.array([[-0.25, 0.25], [0.25, -0.25], [0.0, 0.0], [0.25, 0.25], [-0.25, -0.25]])
    uniq, weights, stars, _ = fold_time_reversal_kpoints(pts)
    assert len(uniq) == 3
    np.testing.assert_allclose(weights.sum(), 1.0)
    assert len(set(stars)) == 2

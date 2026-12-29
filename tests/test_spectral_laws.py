"""Unit tests for differentiable spectral and damped bispectrum law descriptors."""
from __future__ import annotations

import numpy as np
import pytest

from phc2d.inverse.generative.geometry_diagnostics import extract_full_physlaw_features
from phc2d.inverse.generative.spectral_laws import (
    AnalyticLawSpec,
    DEFAULT_TRIAD_GROUPS,
    compute_spectral_features_numpy,
    compute_spectral_features_torch,
    soft_binarize_torch,
)


def _random_periodic_mask(side: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return (rng.random((side, side)) > 0.45).astype(np.uint8)


def test_numpy_torch_spectral_parity_multiple_resolutions():
    torch = pytest.importorskip("torch")
    for side in (32, 64):
        masks = np.stack([_random_periodic_mask(side, seed=10 + i) for i in range(4)])
        np_feats = compute_spectral_features_numpy(masks, damping=1e-5)
        t_feats = compute_spectral_features_torch(
            torch.tensor(masks, dtype=torch.float64), damping=1e-5
        )
        assert set(np_feats.keys()) == set(t_feats.keys())
        for key in np_feats:
            np.testing.assert_allclose(
                t_feats[key].detach().numpy(),
                np_feats[key],
                rtol=1e-10,
                atol=1e-10,
                err_msg=f"mismatch for {key} at side={side}",
            )


def test_periodic_translation_and_d4_invariance():
    mask = _random_periodic_mask(32, seed=7)
    base = compute_spectral_features_numpy(mask)
    variants = [
        np.roll(mask, (5, 11), axis=(0, 1)),
        np.rot90(mask, 1),
        np.rot90(mask, 2),
        np.rot90(mask, 3),
        np.fliplr(mask),
        np.flipud(mask),
        np.roll(np.rot90(np.fliplr(mask), 1), (3, -7), axis=(0, 1)),
    ]
    for var in variants:
        got = compute_spectral_features_numpy(var)
        for key in base:
            assert got[key] == pytest.approx(base[key], abs=1e-12, rel=1e-12), key


def test_exp_inv_160_triad_reproduction():
    mask = _random_periodic_mask(64, seed=160)
    feats = compute_spectral_features_numpy(mask, damping=1e-5)
    f = np.fft.fft2(mask) / mask.size
    m = np.array([f[1, 0], f[0, 1], f[1, 1], f[1, -1], f[2, 0], f[0, 2]])
    a, b, c, d, e, g = m
    z1 = np.array([a * b * np.conj(c), a * np.conj(b) * np.conj(d)])
    z2 = np.array([c * d * np.conj(e), c * np.conj(d) * np.conj(g)])
    assert feats["bamp_t1"] == pytest.approx(np.abs(z1).mean(), abs=1e-13)
    assert feats["breal_t1"] == pytest.approx(z1.real.mean(), abs=1e-13)
    assert feats["bamp_t2"] == pytest.approx(np.abs(z2).mean(), abs=1e-13)
    assert feats["breal_t2"] == pytest.approx(z2.real.mean(), abs=1e-13)
    assert set(DEFAULT_TRIAD_GROUPS.keys()) >= {"t1", "t2"}


def test_zero_amplitude_damped_bispectrum_gradients_are_finite():
    torch = pytest.importorskip("torch")
    checker = np.indices((16, 16)).sum(axis=0) % 2
    zeros = np.zeros((16, 16), dtype=np.float32)
    ones = np.ones((16, 16), dtype=np.float32)
    batch = torch.tensor(np.stack([zeros, ones, checker]), requires_grad=True)
    feats = compute_spectral_features_torch(batch, damping=1e-5)
    loss = sum(v.sum() for v in feats.values())
    assert torch.isfinite(loss)
    loss.backward()
    assert torch.isfinite(batch.grad).all()


def test_ste_and_soft_binarization_gradients():
    torch = pytest.importorskip("torch")
    x = torch.linspace(-1.0, 1.0, 64, requires_grad=True).reshape(1, 1, 8, 8)
    m_soft = soft_binarize_torch(x, temperature=4.0, mode="soft")
    m_ste = soft_binarize_torch(x, temperature=4.0, mode="ste")
    assert torch.equal(m_ste, (x > 0).to(dtype=x.dtype))
    g_soft = torch.autograd.grad(m_soft.sum(), x, retain_graph=True)[0]
    g_ste = torch.autograd.grad(m_ste.sum(), x)[0]
    assert torch.allclose(g_ste, g_soft)
    assert torch.isfinite(g_ste).all()


def test_analytic_law_spec_roundtrip_and_full_features():
    torch = pytest.importorskip("torch")
    masks = np.stack([_random_periodic_mask(32, seed=i) for i in range(3)])
    sample = extract_full_physlaw_features(masks[0])
    assert {"winding_rank_mat", "winding_rank_air", "winding_rank_diff", "perimeter", "mat_radius_max"} <= set(sample)

    names = ("air", "air_sq", "s11", "breal_t1", "bphase_t1")
    spec = AnalyticLawSpec(
        lower_band=3,
        feature_names=names,
        width_intercept=0.01,
        width_coef=(0.02, -0.01, 0.3, 1.5, 0.005),
        center_intercept=0.25,
        center_coef=(0.45, 0.05, 0.0, 0.0, 0.0),
        feature_mean=(0.5, 0.25, 0.05, 0.0, 0.0),
        feature_std=(0.1, 0.1, 0.02, 0.001, 0.3),
        trust_radius=3.5,
    )
    rebuilt = AnalyticLawSpec.from_dict(spec.to_dict())
    wn, cn, dn = rebuilt.predict_numpy(masks)
    wt, ct, dt = rebuilt.predict_torch(torch.tensor(masks, dtype=torch.float64))
    np.testing.assert_allclose(wt.detach().numpy(), wn, atol=1e-10)
    np.testing.assert_allclose(ct.detach().numpy(), cn, atol=1e-10)
    np.testing.assert_allclose(dt.detach().numpy(), dn, atol=1e-6)


def test_trispectrum_invariance_and_high_order_shells():
    from phc2d.inverse.generative.spectral_laws import (
        HIGH_ORDER_SHELLS,
        HIGH_ORDER_TRIAD_GROUPS,
        compute_trispectrum_features_numpy,
    )

    m = _random_periodic_mask(32, seed=21)
    q0 = compute_trispectrum_features_numpy(m)
    q_rot = compute_trispectrum_features_numpy(np.roll(np.rot90(m, 1), (3, -5), axis=(0, 1)))
    for k in q0:
        assert q0[k] == pytest.approx(q_rot[k], abs=1e-12)
    ho = compute_spectral_features_numpy(m, shells=HIGH_ORDER_SHELLS, triad_groups=HIGH_ORDER_TRIAD_GROUPS)
    assert "s31" in ho and "bphase_h1" in ho


def test_trispectrum_and_soft_minkowski_torch_parity_and_d4_invariance():
    torch = pytest.importorskip("torch")
    from phc2d.inverse.generative.spectral_laws import (
        SOFT_TOPOLOGY_FEATURES,
        compute_soft_minkowski_features_numpy,
        compute_soft_minkowski_features_torch,
        compute_trispectrum_features_numpy,
        compute_trispectrum_features_torch,
    )

    masks = np.stack([_random_periodic_mask(32, seed=30 + i) for i in range(3)])
    t_in = torch.tensor(masks, dtype=torch.float64, requires_grad=True)
    qn = compute_trispectrum_features_numpy(masks, damping=1e-6)
    qt = compute_trispectrum_features_torch(t_in, damping=1e-6)
    assert set(qn.keys()) == set(qt.keys())
    for key in qn:
        np.testing.assert_allclose(qt[key].detach().numpy(), qn[key], atol=1e-11, rtol=1e-11)

    mn = compute_soft_minkowski_features_numpy(masks, sharpness=12.0)
    mt = compute_soft_minkowski_features_torch(t_in, sharpness=12.0)
    assert set(mn.keys()) == set(SOFT_TOPOLOGY_FEATURES) == set(mt.keys())
    for key in mn:
        np.testing.assert_allclose(mt[key].detach().numpy(), mn[key], atol=1e-11, rtol=1e-11)

    total_loss = sum(v.sum() for v in qt.values()) + sum(v.sum() for v in mt.values())
    total_loss.backward()
    assert torch.isfinite(t_in.grad).all()

    # Check exact D4 + periodic translation invariance on soft Minkowski descriptors
    m0 = masks[0]
    base_m = compute_soft_minkowski_features_numpy(m0)
    m_var = np.roll(np.rot90(np.fliplr(m0), 3), (5, -9), axis=(0, 1))
    got_m = compute_soft_minkowski_features_numpy(m_var)
    for key in base_m:
        assert got_m[key] == pytest.approx(base_m[key], abs=1e-12), key

    # Check AnalyticLawSpec extended serialization & backward compatibility
    spec = AnalyticLawSpec(
        lower_band=3,
        feature_names=("air", "qphase_q1", "soft_euler"),
        width_intercept=0.01,
        width_coef=(0.02, 0.01, -0.05),
        center_intercept=0.40,
        center_coef=(0.30, 0.0, 0.0),
        feature_mean=(0.5, 0.0, 0.0),
        feature_std=(0.1, 0.2, 0.05),
        trust_radius=3.0,
        include_trispectrum=True,
        include_soft_topology=True,
    )
    rebuilt = AnalyticLawSpec.from_dict(spec.to_dict())
    assert rebuilt.include_trispectrum and rebuilt.include_soft_topology
    wn, cn, dn = rebuilt.predict_numpy(masks)
    wt, ct, dt = rebuilt.predict_torch(torch.tensor(masks, dtype=torch.float64))
    np.testing.assert_allclose(wt.detach().numpy(), wn, atol=1e-10)
    np.testing.assert_allclose(ct.detach().numpy(), cn, atol=1e-10)
    np.testing.assert_allclose(dt.detach().numpy(), dn, atol=1e-6)

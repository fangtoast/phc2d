"""Tensor correction, covariance, normalization and group velocity."""

import pytest

from phc2d.models.registry import build_model
from phc2d.physics.anisotropic_bloch_pwe import AnisotropicBlochOperator
from phc2d.models.band.hybrid_bloch_pwe import enforce_spd_inverse_permittivity_2x2

torch = pytest.importorskip("torch")


def test_batched_requires_complex_cuda():
    from phc2d.physics.batched_hermitian import batched_eigh

    with pytest.raises(ValueError, match="complex CUDA"):
        batched_eigh(torch.eye(3), "unused")


def test_optional_batched_cuda():
    import os
    from phc2d.physics.batched_hermitian import batched_eigh

    path = os.environ.get("PHC2D_BATCHED_CUSOLVER")
    if not path or not torch.cuda.is_available():
        pytest.skip("Requires opt-in cuSOLVER runtime")
    for dtype in (torch.complex64, torch.complex128):
        x = torch.randn(2, 3, 61, 61, dtype=dtype, device="cuda")
        h = (x + x.mH) / 16
        before = h.clone()
        w, v = batched_eigh(h, path)
        torch.testing.assert_close(h, before)
        torch.testing.assert_close(w, torch.linalg.eigvalsh(h), atol=3e-6, rtol=1e-5)
        assert (h @ v - v * w.unsqueeze(-2)).norm() / h.norm() < 3e-6
    op = AnisotropicBlochOperator((64, 64), max_g2=18, num_bands=10)
    x = torch.rand(2, 64, 64, dtype=torch.float64, device="cuda")
    theta, _ = op.interface_tensor(x)
    theta.requires_grad_()
    k = [[0.17, 0.29], [0.24, 0.14]]
    native, batch = [
        op.tensor_dispersion(theta, k_points=k, backend=b) for b in ("native", "chunked")
    ]
    torch.testing.assert_close(native, batch)
    torch.testing.assert_close(
        torch.autograd.grad(native.sum(), theta)[0], torch.autograd.grad(batch.sum(), theta)[0]
    )


def model_and_cell():
    torch.manual_seed(101)
    m = build_model(
        "hybrid_bloch_pwe_gl_v1",
        input_shape=(64, 64),
        output_shape=(81, 10),
        max_g2=9,
        width=8,
        depth=1,
        modes=(4, 4),
    ).eval()
    x = torch.rand((2, 64, 64))
    x[0] = (x[0] > 0.5).float()
    return m, x


def test_zero_head_and_normalizer():
    m, x = model_and_cell()
    with torch.no_grad():
        actual = m(x)
        op = AnisotropicBlochOperator((64, 64), max_g2=9, num_bands=10)
        theta, _ = op.interface_tensor(x)
        ref = op.tensor_dispersion(theta.double(), backend="chunked")[:, m.unfold]
        assert (actual[:, 40, 0] == 0).all()
        assert (ref - actual).abs().max() < 1e-7
        m.set_normalization(torch.tensor(0.2), torch.tensor(0.5))
        torch.testing.assert_close(m(x) * 0.5 + 0.2, actual)


def test_cached_tensor_gives_identical_chunked_dispersion():
    m, x = model_and_cell()
    points = torch.tensor([[0.1, 0.2], [-0.3, 0.15]], dtype=torch.double)
    with torch.no_grad():
        direct = m.dispersion(x[:1], k_points=points)
        theta = m.corrected_tensor(x[:1])
        cached = m.dispersion_from_tensor(theta, k_points=points)
        chunks = torch.cat([m.dispersion_from_tensor(theta, k_points=p[None]) for p in points], dim=1)
    torch.testing.assert_close(direct, cached, atol=1e-8, rtol=0)
    torch.testing.assert_close(direct, chunks, atol=1e-8, rtol=0)


def test_spd_and_periodic_covariance():
    m, x = model_and_cell()
    with torch.no_grad():
        m.head.weight.normal_(0, 0.04)
        theta = m.corrected_tensor(x)
        a, b, c = enforce_spd_inverse_permittivity_2x2(theta, torch.randn_like(theta) * 1e5).unbind(
            1
        )
        assert (a > 0).all() and (a * b > c * c).all()
        m.backend = "cpu"
        m.double()
        for module in m.modules():
            if hasattr(module, "core"):
                module.core.data = module.core.data.to(torch.cdouble)
        x = x.double()
        pred = m(x)
        moved = m(x.roll((11, -3), (-2, -1)))

        def gap(w):
            return w[:, :, 1:].amin(1) - w[:, :, :-1].amax(1)

        assert (pred - moved).abs().max() < 1e-6
        assert (gap(pred) - gap(moved)).abs().max() < 1e-6
        assert torch.equal(gap(pred) > 0, gap(moved) > 0)
        rot = m(x.rot90(1, (-2, -1)))
        torch.testing.assert_close(
            rot.reshape(2, 9, 9, 10), pred.reshape(2, 9, 9, 10).rot90(1, (1, 2))
        )


def test_velocity():
    m, x = model_and_cell()
    op = AnisotropicBlochOperator((64, 64), max_g2=9, num_bands=10)
    theta = m.corrected_tensor(x[:1]).detach().double()
    k = torch.tensor([[0.128, 0.217]], dtype=torch.double, requires_grad=True)

    def freq(q):
        return op.tensor_dispersion(theta, k_points=q)

    assert torch.autograd.gradcheck(freq, (k,))
    w, v, _ = op.tensor_dispersion(theta, k_points=k, fields=True)
    torch.testing.assert_close(w, freq(k))
    torch.testing.assert_close(v[0, 0], torch.autograd.functional.jacobian(freq, k)[0, 0, :, 0])
    high = torch.tensor([[0.0, 0.0], [0.5, 0.5]], dtype=torch.double)
    uniform = torch.zeros_like(theta)
    uniform[:, :2] = 1.0
    w, v, _ = op.tensor_dispersion(uniform, k_points=high, fields=True)
    assert w.isfinite().all() and torch.isnan(v[0, 1, 0]).all()


def test_parameter_gradient():
    op = AnisotropicBlochOperator((16, 16), max_g2=4, num_bands=4)
    theta, _ = op.interface_tensor(torch.rand((1, 16, 16), dtype=torch.double))
    q = torch.tensor([[0.078, 0.219]], dtype=torch.double)
    raw = torch.randn_like(theta)

    def predict(scale):
        corrected = enforce_spd_inverse_permittivity_2x2(theta, raw * scale)
        return op.tensor_dispersion(corrected, k_points=q)

    assert torch.autograd.gradcheck(
        predict, (torch.tensor(0.2, dtype=torch.double, requires_grad=True),)
    )


def test_absolute_recovery_gate():
    from phc2d.workflows.forward.training_studies.hybrid_bloch import physical_gate, fixed_gate

    rows = [dict(cell=i, label="miss", category="A" if i < 4 else "B") for i in range(33)]
    w = {i: (0.01 if i < 2 else -0.01) for i in range(33)}
    assert physical_gate(rows, w)["passed"]
    w[4] = 0.01
    assert not physical_gate(rows, w)["passed"]
    for row in rows:
        row["category"] = "C"
    assert physical_gate(rows, w)["recall"] is None
    ref = dict(mre_pct=0.5, fn=[5] * 9, fp=[3] * 9)
    result = dict(mre_pct=0.51, fn=[4] * 9, fp=[2] * 9)
    assert fixed_gate(result, ref)
    result["fn"][-1] = 9
    assert not fixed_gate(result, ref)

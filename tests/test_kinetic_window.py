import pytest

from phc2d.models.registry import build_model
from phc2d.physics.anisotropic_bloch_pwe import AnisotropicBlochOperator, make_circular_g_basis
from phc2d.physics.kinetic_window import kinetic_weights, validate_enclosure

torch = pytest.importorskip("torch")


def test_window_boundary_and_partition():
    g = torch.as_tensor(make_circular_g_basis(36), dtype=torch.float64)
    validate_enclosure(g, 28.0)
    k = torch.tensor([[0.5, 0.25], [-0.5, 0.25]], dtype=torch.float64)
    q, w, a, b = kinetic_weights(k, g, 22.0, 28.0)
    torch.testing.assert_close(a.square() + b.square(), w.square())
    active = [sorted(map(tuple, q[i][w[i] > 0].tolist())) for i in range(2)]
    assert active[0] == active[1]


def test_invalid_window_and_enclosure():
    g = torch.as_tensor(make_circular_g_basis(18), dtype=torch.float64)
    with pytest.raises(ValueError, match="enclosed"):
        validate_enclosure(g, 28.0)
    with pytest.raises(ValueError, match="r0_sq"):
        kinetic_weights(torch.zeros((1, 2)), g, 28.0, 22.0)
    with pytest.raises(ValueError, match="Single-scale"):
        build_model("hybrid_bloch_pwe_gl_v1", input_shape=(32, 32), output_shape=(81, 4),
                    max_g2=32, tanh_scale=0.55)


def test_windowed_spectrum_periodicity_and_gamma():
    op = AnisotropicBlochOperator((32, 32), max_g2=36, num_bands=4)
    torch.manual_seed(9)
    theta, _ = op.interface_tensor(torch.rand((2, 32, 32), dtype=torch.float64))
    k = torch.tensor([[0.5, 0.25], [-0.5, 0.25], [0., 0.],
                      [0.5, 0.], [-0.5, 0.],
                      [0.5, 0.5], [-0.5, 0.5]], dtype=torch.float64)
    freq = op.tensor_dispersion(theta, k_points=k, kinetic_window=(22., 28., 16.))
    torch.testing.assert_close(freq[:, 0], freq[:, 1], rtol=0, atol=1e-12)
    assert (freq[:, 2, 0] == 0).all()
    torch.testing.assert_close(freq[:, 3], freq[:, 4], rtol=0, atol=1e-12)
    torch.testing.assert_close(freq[:, 5], freq[:, 6], rtol=0, atol=1e-12)
    f32 = op.tensor_dispersion(theta.float(), k_points=k.float(),
                               kinetic_window=(22., 28., 16.))
    assert (f32[:, 2, 0] == 0).all()


def test_two_scale_model_spd_and_periodicity():
    torch.manual_seed(7)
    model = build_model(
        "hybrid_bloch_pwe_gl_v1", input_shape=(32, 32), output_shape=(81, 4),
        max_g2=36, width=8, depth=1, modes=(3, 3),
        kinetic_window=(22., 28., 16.), kinetic_scales=2, tanh_scale=0.55,
    ).eval()
    with torch.no_grad():
        model.head.weight.normal_(0, 0.02)
        u = torch.rand((1, 32, 32))
        for theta in model.corrected_tensor(u):
            xx, yy, xy = theta.unbind(1)
            assert ((xx > 0) & (xx * yy > xy.square())).all()
        k = torch.tensor([[0.5, 0.25], [-0.5, 0.25], [0., 0.]])
        w = model(u, k_points=k)
        shifted = model(u.roll((3, 2), (-2, -1)), k_points=k)
        rotated_k = torch.stack((-k[:, 1], k[:, 0]), dim=-1)
        rotated = model(u.rot90(1, (-2, -1)), k_points=rotated_k)
        torch.testing.assert_close(w[:, 0], w[:, 1], rtol=0, atol=1e-12)
        assert w[0, 2, 0] == 0
        torch.testing.assert_close(w, shifted, rtol=0, atol=1e-6)
        torch.testing.assert_close(w, rotated, rtol=0, atol=1e-6)
        model.head.weight.normal_(0, 20.)
        for theta in model.corrected_tensor(u):
            xx, yy, xy = theta.unbind(1)
            assert ((xx > 0) & (xx * yy > xy.square())).all()
    model = model.double()
    for module in model.modules():
        for name, value in module._parameters.items():
            if value is not None and value.dtype == torch.complex64:
                module._parameters[name] = torch.nn.Parameter(value.to(torch.complex128))
    with torch.no_grad():
        u = u.double()
        w = model(u, k_points=k.double())
        assert w[0, 2, 0] == 0
        shifted = model(u.roll((3, 2), (-2, -1)), k_points=k.double())
        rotated = model(u.rot90(1, (-2, -1)), k_points=rotated_k.double())
        torch.testing.assert_close(w, shifted, rtol=0, atol=1e-12)
        torch.testing.assert_close(w, rotated, rtol=0, atol=1e-12)


def test_windowed_field_velocity_matches_finite_difference():
    op = AnisotropicBlochOperator((32, 32), max_g2=36, num_bands=4)
    torch.manual_seed(2)
    theta, _ = op.interface_tensor(torch.rand((2, 32, 32), dtype=torch.float64))
    k = torch.tensor([[0.17, 0.28]], dtype=torch.float64)
    window = (22., 28., 16.)
    with torch.no_grad():
        freq, velocity, _ = op.tensor_dispersion(theta, k_points=k, kinetic_window=window, fields=True)
        step = torch.tensor([[1e-5, 0.]], dtype=torch.float64)
        plus = op.tensor_dispersion(theta, k_points=k + step, kinetic_window=window)
        minus = op.tensor_dispersion(theta, k_points=k - step, kinetic_window=window)
    assert torch.isfinite(freq).all()
    torch.testing.assert_close(velocity[..., 0], (plus - minus) / 2e-5, rtol=1e-4, atol=1e-5)


def test_two_scale_gradients_are_finite():
    op = AnisotropicBlochOperator((32, 32), max_g2=32, num_bands=4)
    u = torch.rand((1, 32, 32), dtype=torch.float64)
    low, _ = op.interface_tensor(u)
    high = low.clone().detach().requires_grad_()
    low = low.detach().requires_grad_()
    w = op.tensor_dispersion(low, theta_high=high,
                             kinetic_window=(19., 25., 16.),
                             k_points=[[0.17, 0.28]])
    grad = torch.autograd.grad(w.sum(), (low, high))
    assert all(torch.isfinite(item).all() and item.norm() > 0 for item in grad)


def test_two_scale_non_degenerate_gradcheck():
    op = AnisotropicBlochOperator((32, 32), max_g2=32, num_bands=4)
    torch.manual_seed(11)
    theta, _ = op.interface_tensor(torch.rand((1, 32, 32), dtype=torch.float64))
    low_direction = torch.randn_like(theta) * 0.01
    high_direction = torch.randn_like(theta) * 0.01

    def evaluate(low, high):
        return op.tensor_dispersion(theta + low * low_direction, theta_high=theta + high * high_direction,
                                    kinetic_window=(19., 25., 16.),
                                    k_points=[[0.17, 0.28]], backend="auto")

    params = (torch.tensor(0., dtype=torch.float64, requires_grad=True),
              torch.tensor(0., dtype=torch.float64, requires_grad=True))
    assert torch.autograd.gradcheck(evaluate, params, eps=1e-6, atol=1e-5, rtol=1e-4)


def test_windowed_cusolver_gradcheck():
    import os
    if not torch.cuda.is_available() or not os.environ.get("PHC2D_BATCHED_CUSOLVER"):
        pytest.skip("Requires an explicitly selected cuSOLVER GPU")
    op = AnisotropicBlochOperator((32, 32), max_g2=32, num_bands=4)
    torch.manual_seed(12)
    theta, _ = op.interface_tensor(torch.rand((1, 32, 32), device="cuda", dtype=torch.float64))
    direction = torch.randn_like(theta) * 0.01
    def evaluate(a):
        return op.tensor_dispersion(theta + a * direction, theta_high=theta,
                                    kinetic_window=(19., 25., 16.),
                                    k_points=[[0.17, 0.28]], backend="chunked")
    a = torch.tensor(0., device="cuda", dtype=torch.float64, requires_grad=True)
    assert torch.autograd.gradcheck(evaluate, (a,), eps=1e-6, atol=1e-5, rtol=1e-4)


@pytest.mark.parametrize(("k", "bands"), [([[0., 0.]], slice(1, 3)), ([[-0.5, -0.5]], slice(0, 4))])
def test_degenerate_cluster_gradient(k, bands):
    op = AnisotropicBlochOperator((32, 32), max_g2=32, num_bands=4)
    u = torch.zeros((1, 32, 32), dtype=torch.float64)
    theta, _ = op.interface_tensor(u)
    theta = theta.detach().requires_grad_()
    direction = torch.randn_like(theta)
    window = (19., 25., 16.)

    def spectral_sum(value):
        freq = op.tensor_dispersion(value, theta_high=value, k_points=k,
                                    kinetic_window=window, backend="auto")
        return freq[..., bands].square().sum()

    value = spectral_sum(theta)
    analytic = (torch.autograd.grad(value, theta)[0] * direction).sum()
    step = 1e-5
    difference = (spectral_sum(theta + step * direction) -
                  spectral_sum(theta - step * direction)) / (2 * step)
    torch.testing.assert_close(analytic, difference, rtol=1e-4, atol=1e-6)

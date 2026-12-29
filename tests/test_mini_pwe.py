import numpy as np
import pytest

from phc2d.inverse.generative.mini_pwe import (
    AnisotropicBlochOperator, edge_loss, isolated_fraction, phase_tangent_gradient,
    edit_binary_margin, reduced_spectrum, score_binary_margins, smooth_edges,
)

torch = pytest.importorskip("torch")


def test_binary_margin_ranking_matches_unsplit_extrema():
    masks = torch.randint(2, (5, 16, 16), generator=torch.Generator().manual_seed(41)).double()
    op = AnisotropicBlochOperator(masks.shape[1:], max_g2=4, num_bands=4)
    freq = op.inverse_rule_dispersion(masks, direct_weight=.25)
    for band in (1, 3):
        expected = torch.minimum(.4 - freq[:, :, band-1].max(1).values,
                                 freq[:, :, band].min(1).values - .4)
        options = dict(band=band, target=.4, direct_weight=.25, batch_size=2)
        scores = score_binary_margins(op, masks.requires_grad_(), **options)
        assert not scores.requires_grad
        torch.testing.assert_close(scores, expected)
        assert scores.argsort().tolist() == expected.argsort().tolist()
    for invalid in (masks[:0], masks[:, 1:], masks * .5):
        with pytest.raises(ValueError):
            score_binary_margins(op, invalid, **options)
    for invalid in (dict(band=4), dict(band=0), dict(batch_size=0), dict(target=np.nan)):
        with pytest.raises(ValueError):
            score_binary_margins(op, masks, **(options | invalid))


def test_binary_edit_replay_and_periodic_geometry():
    from phc2d.data.periodic_geometry import periodic_component_sizes, periodic_winding_rank

    x = np.zeros((20, 20), dtype=np.uint8)
    x[4:15, 5:16] = 1
    x = np.roll(x, (8, 9), (0, 1))
    op = AnisotropicBlochOperator(x.shape, max_g2=4, num_bands=4)
    options = dict(band=2, target=.4, tau=.002, direct_weight=.25, swaps=2,
                   proposals=512, steps=3, seed=7, max_checks=40)
    unchanged, no_moves = edit_binary_margin(op, x, **options)
    assert no_moves == []  # straight faces lack matched neighbor counts
    np.testing.assert_array_equal(unchanged, x)
    i, j = np.indices(x.shape)
    x = np.roll((abs(i - 10) + abs(j - 10) <= 6).astype(np.uint8), (8, 9), (0, 1))
    y, history = edit_binary_margin(op, x.T, **options)
    assert len(history) == 3 and len(set(np.ravel(history))) == 12
    assert edit_binary_margin(op, x.T.copy(), **options)[1] == history
    replay = x.T.copy()
    def boundary(a):
        return sum(np.count_nonzero(a != np.roll(a, 1, axis)) for axis in (0, 1))

    for indices in history:
        replay.ravel()[indices] ^= 1
        assert replay.sum() == x.sum()
        for bit in (0, 1):
            sizes = periodic_component_sizes(replay == bit)
            assert len(sizes) == 1 and min(sizes) > 1
            assert periodic_winding_rank(replay == bit) == periodic_winding_rank(x == bit)
        assert boundary(replay) == boundary(x)
    np.testing.assert_array_equal(replay, y)
    with pytest.raises(ValueError):
        edit_binary_margin(op, np.zeros_like(x), **options)


def test_phase_gradient_has_zero_first_order_power_change_and_is_equivariant():
    torch.manual_seed(206)
    x = torch.randn(3, 9, 12, dtype=torch.double)
    x[0] = 1
    g = torch.randn_like(x)
    y = phase_tangent_gradient(x, g, floor=0)
    assert y[0].abs().max() < 1e-12 and y[1:].norm() > 0
    assert (torch.fft.fft2(x).conj() * torch.fft.fft2(y)).real.abs().max() < 1e-10
    torch.testing.assert_close(phase_tangent_gradient(x, y), y)
    assert abs(((g - y) * y).sum()) < 1e-10
    shift = lambda a: torch.roll(a, (2, 3), (-2, -1))
    torch.testing.assert_close(phase_tangent_gradient(shift(x), shift(g)), shift(y))
    with pytest.raises(ValueError):
        phase_tangent_gradient(x, g, floor=-1)


def test_binary_extension_preserves_spectrum_and_has_material_swap_derivative():
    torch.manual_seed(205)
    x = torch.randint(2, (2, 16, 16), dtype=torch.double, requires_grad=True)
    op = AnisotropicBlochOperator(x.shape[-2:], max_g2=4, num_bands=4)

    def freq(u):
        return op.inverse_rule_dispersion(u, direct_weight=.25, binary_extension=True)

    torch.testing.assert_close(freq(x), op.inverse_rule_dispersion(x, direct_weight=.25))
    direction = torch.randn_like(x)
    grad = torch.autograd.grad(freq(x).sum(), x)[0]
    fd = (freq(x + 1e-6 * direction) - freq(x - 1e-6 * direction)).sum() / 2e-6
    torch.testing.assert_close(fd, (grad * direction).sum(), rtol=1e-5, atol=1e-7)
    gray = x.detach() * .6 + .2
    assert not torch.allclose(freq(gray), op.inverse_rule_dispersion(gray, direct_weight=.25))


@pytest.mark.parametrize("tensor", [True, False])
def test_reduced_points_and_direction(tensor):
    op = AnisotropicBlochOperator((16, 16), max_g2=4, num_bands=5, anisotropic=tensor)
    torch.manual_seed(72)
    u = torch.rand(2, 16, 16, dtype=torch.double, requires_grad=True)
    f = reduced_spectrum(op, u, 7)
    torch.testing.assert_close(f[:, :6], reduced_spectrum(op, u, 6))
    assert (f[:, -1, 0] == 0).all()
    full = reduced_spectrum(op, u, 41)
    assert (f.amax(1) <= full.amax(1) + 1e-9).all()
    assert (f.amin(1) >= full.amin(1) - 1e-9).all()

    def objective(x):
        return edge_loss(*smooth_edges(reduced_spectrum(op, x, 7), 3, .002), .3).sum()

    d = torch.randn_like(u)
    grad = torch.autograd.grad(objective(u), u)[0]
    fd = (objective(u + 1e-6*d) - objective(u - 1e-6*d)) / 2e-6
    torch.testing.assert_close(fd, (grad*d).sum(), rtol=1e-4, atol=1e-8)


def test_periodic_isolation_and_margin():
    u = torch.zeros(2, 8, 8)
    u[:, 0, 0] = 1
    u[1, -1, 0] = 1
    for v in (u, 1-u):
        assert isolated_fraction(v).tolist() == [1/64, 0]
    loss = edge_loss(torch.tensor([.4, .6]), torch.tensor([.6, .4]), .5)
    torch.testing.assert_close(loss, torch.tensor([0., .02]))


def test_matched_controls_share_geometry_and_skip_satisfied_targets():
    from phc2d.inverse.generative.mini_pwe import paired_guidance_update

    x = torch.linspace(-1, 1, 128).reshape(2, 8, 8)
    def predict(u):
        return u.mean((1, 2)), u.mean((1, 2)) + 1

    def run(mode, predictor=predict):
        return paired_guidance_update(x, predictor, target=.5, beta=4, delta=0,
                                      physics_l2=3, tv_l2=.6, isolation_l2=0,
                                      control=mode, seed=32)[0]

    base = run("forward", None)
    pos = run("forward") - base
    neg = run("reverse") - base
    other = run("orthogonal") - base
    torch.testing.assert_close(pos, -neg)
    assert (pos * other).sum().abs() < 1e-5
    for v in (pos, neg, other):
        torch.testing.assert_close(v.flatten(1).norm(dim=1), torch.tensor([0., 3.]))


@pytest.mark.parametrize("weight", [0., .25, .5, 1.])
def test_inverse_convolution_rule(weight):
    op = AnisotropicBlochOperator((16, 16), max_g2=9, num_bands=5, anisotropic=False)
    torch.manual_seed(138)
    x = torch.rand(2, 16, 16, dtype=torch.double, requires_grad=True)

    def spectrum(v):
        return op.inverse_rule_dispersion(v, direct_weight=weight)

    uniform = torch.full_like(x, .4)
    torch.testing.assert_close(spectrum(uniform), op.dispersion_torch(uniform))
    if weight == 1:
        torch.testing.assert_close(spectrum(x), op.dispersion_torch(x))
    roll = lambda v: torch.roll(v, (3, -2), (-1, -2))
    y = roll(x).detach().requires_grad_()
    torch.testing.assert_close(spectrum(y), spectrum(x))
    grad = torch.autograd.grad(spectrum(x).sum(), x)[0]
    torch.testing.assert_close(torch.autograd.grad(spectrum(y).sum(), y)[0], roll(grad))
    d = torch.randn_like(x)
    fd = (spectrum(x + 1e-5*d).sum() - spectrum(x - 1e-5*d).sum()) / 2e-5
    torch.testing.assert_close(fd, (grad*d).sum(), rtol=1e-4, atol=1e-7)


def test_binary_prediction_uses_straight_through_derivative_and_soft_geometry():
    from phc2d.inverse.generative.mini_pwe import paired_guidance_update

    x = torch.arange(-12, 13, dtype=torch.double).reshape(1, 5, 5) / 12
    options = dict(target=0., beta=3., delta=0., physics_l2=.55, tv_l2=.6, isolation_l2=1.)
    geometry, _ = paired_guidance_update(x, None, **options)

    def edges(u):
        torch.testing.assert_close(u, (x > 0).double())
        lo = u.square().mean((1, 2))
        return lo, lo + 1

    guided, stats = paired_guidance_update(x, edges, binary_forward=True, **options)
    soft = (3 * x).sigmoid()
    grad = (x > 0) * soft * (1 - soft)
    torch.testing.assert_close(guided - geometry, -.55 * grad / grad.norm())
    assert stats[0, 0] > 0


def test_physics_lowpass_keeps_geometry_separate():
    from phc2d.inverse.generative.mini_pwe import lowpass_gradient, paired_guidance_update

    t = torch.arange(16, dtype=torch.double)
    slow = torch.cos(2 * torch.pi * t / 16)
    fast = torch.cos(2 * torch.pi * t * 5 / 16)
    x = (slow + fast).expand(2, 16, 16).clone()
    torch.testing.assert_close(lowpass_gradient(x, 2), slow.expand_as(x))
    results = []
    def observe(raw, update):
        results.append((raw, update))

    def run(predict):
        return paired_guidance_update(
            x, predict, target=.05, beta=1., delta=0., physics_l2=3.,
            tv_l2=.6, isolation_l2=1., cutoff=2, observe_physics=observe
        )[0]
    base = run(None)
    guided = run(lambda u: (u.mean((1, 2)), u.mean((1, 2)) + 1))
    raw, update = results[-1]
    torch.testing.assert_close(guided - base, update)
    torch.testing.assert_close(update.flatten(1).norm(dim=1), x.new_full((2,), 3.))
    torch.testing.assert_close(lowpass_gradient(update, 2), update)
    assert (raw - lowpass_gradient(raw, 2)).norm() > 0

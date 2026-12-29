"""Reduced TE scattering guidance on the centered nine-point-per-axis grid."""
import numpy as np

from phc2d.physics.anisotropic_bloch_pwe import AnisotropicBlochOperator


def reduced_spectrum(op: AnisotropicBlochOperator, u, count: int):
    """Use explicit points for dispersion only, keeping star descriptors unchanged."""
    import torch

    if op.k_grid_side != 9 or count not in (6, 7, 41):
        raise ValueError("Expected 6, 7 or 41 points from the centered 9x9 grid")
    if count == 41:
        return op.dispersion_torch(u)
    points = np.array([(4, 0), (0, 4), (4, 4), (4, -4), (2, 0), (0, 2), (0, 0)])[:count] / 9
    if op.anisotropic:
        theta, _ = op.interface_tensor(u)
    else:
        air, material = op.epsilon
        eta = (air + (material - air) * u).reciprocal()
        theta = torch.stack((eta, eta, torch.zeros_like(eta)), dim=1)
    return op.tensor_dispersion(theta, k_points=points)


def score_binary_margins(op: AnisotropicBlochOperator, masks, *, band: int,
                         target: float, direct_weight: float, batch_size: int):
    """Rank-ready signed TE margins on the operator grid, in input order.

    Evaluate binary candidates without gradients in bounded chunks. A positive
    score is a predicted gap, still subject to physical solver verification.
    """
    import torch

    if not 1 <= band < op.num_bands or not np.isfinite(target) or batch_size < 1:
        raise ValueError("Expected an available band pair, finite target and positive batch size")
    if masks.ndim != 3 or tuple(masks.shape[1:]) != op.shape or not len(masks):
        raise ValueError("Expected a nonempty batch on the operator grid")
    if not torch.all((masks == 0) | (masks == 1)):
        raise ValueError("Expected binary candidates")
    with torch.no_grad():
        scores = []
        for chunk in masks.split(batch_size):
            freq = op.inverse_rule_dispersion(chunk, direct_weight=direct_weight)
            lower = freq[..., band - 1].amax(dim=1)
            upper = freq[..., band].amin(dim=1)
            scores.append(torch.minimum(target - lower, upper - target))
        return torch.cat(scores)


def smooth_edges(freq, band, tau):
    """Boltzmann averages approach max(lower) and min(upper) as tau decreases."""
    import torch

    if tau <= 0 or not 1 <= band < freq.shape[-1]:
        raise ValueError("Invalid edge temperature or band pair")
    lo, hi = freq[..., band - 1], freq[..., band]
    return ((torch.softmax(lo / tau, 1) * lo).sum(1),
            (torch.softmax(-hi / tau, 1) * hi).sum(1))


def edge_loss(lo, hi, target, delta=0.0):
    return (lo - target + delta).relu().square() + (target + delta - hi).relu().square()


def isolated_fraction(u):
    """Soft four-neighbour isolation in both phases on a torus."""
    import torch

    solid, air = u, 1 - u
    for axis in (-1, -2):
        for shift in (-1, 1):
            v = torch.roll(u, shift, axis)
            solid = solid * (1 - v)
            air = air * v
    return (solid + air).mean((-1, -2))


def lowpass_gradient(gradient, radius):
    """Project a real periodic update onto a disk in reciprocal lattice units."""
    import torch

    if not np.isfinite(radius) or radius < 0:
        raise ValueError("Expected a nonnegative finite reciprocal radius")
    h, w = gradient.shape[-2:]
    fy = torch.fft.fftfreq(h, d=1 / h, device=gradient.device, dtype=gradient.dtype)
    fx = torch.fft.fftfreq(w, d=1 / w, device=gradient.device, dtype=gradient.dtype)
    disk = fy[:, None].square() + fx.square() <= radius ** 2
    return torch.fft.ifft2(torch.fft.fft2(gradient) * disk).real


def phase_tangent_gradient(field, gradient, *, floor=1e-12):
    """Project a real gradient onto constant Fourier-amplitude tangents.

    Modes without a resolvable phase have zero tangent. The discarded
    component includes all such modes and the spatial mean.
    """
    import torch

    if field.shape != gradient.shape or field.ndim < 2 or not np.isfinite(floor) or floor < 0:
        raise ValueError("Expected matching spatial fields and a finite nonnegative floor")
    coeff = torch.fft.fft2(field, norm="forward")
    grad = torch.fft.fft2(gradient, norm="forward")
    magnitude = coeff.abs()
    valid = magnitude > floor
    unit = coeff / torch.where(valid, magnitude, 1)
    tangent = 1j * unit * (unit.conj() * grad).imag
    return torch.fft.ifft2(torch.where(valid, tangent, 0), norm="forward").real


def _topology(mask):
    from phc2d.data.periodic_geometry import periodic_component_sizes, periodic_winding_rank

    key = []
    for bit in (1, 0):
        sizes = periodic_component_sizes(mask == bit)
        if not sizes or min(sizes) < 2:
            return None
        key.extend((periodic_winding_rank(mask == bit), len(sizes)))
    return tuple(key)


def _swap_proposals(mask, fresh, swaps, proposals, rng):
    """Pair sites with equal material-neighbor counts, excluding touching edits."""
    neighbors = sum(np.roll(mask, shift, axis) for shift in (-1, 1) for axis in (0, 1))
    bins = [[np.flatnonzero((mask == bit) & fresh & (neighbors == k))
             for bit in (0, 1)] for k in (1, 2, 3)]
    weights = np.array([min(len(a), len(b)) for a, b in bins])
    if not weights.sum():
        return np.empty((0, 2 * swaps), dtype=int)
    pick = rng.choice(len(bins), (proposals, swaps), p=weights / weights.sum())
    sites = np.empty((proposals, 2, swaps), dtype=int)
    for k, pair in enumerate(bins):
        chosen = pick == k
        for side, options in enumerate(pair):
            if len(options):
                sites[:, side][chosen] = rng.choice(options, chosen.sum())
    sites = sites.reshape(proposals, 2 * swaps)
    y, x = np.unravel_index(sites, mask.shape)
    keep = np.ones(proposals, dtype=bool)
    for k in range(1, swaps + 1):
        dy, dx = abs(y - np.roll(y, k, 1)), abs(x - np.roll(x, k, 1))
        distance = np.minimum(dy, mask.shape[0] - dy) + np.minimum(dx, mask.shape[1] - dx)
        keep &= (distance > 1).all(1)
    return sites[keep]


def edit_binary_margin(op, mask, *, band, target, tau, direct_weight, swaps, proposals,
                       steps, seed, max_checks):
    """Apply full-gradient boundary swaps, returning the final mask and flat edit indices.

    Each step preserves area, periodic perimeter and both phases' winding ranks
    and component counts. Sites cannot be reused. Stop when no checked move
    is legal. As in EXP-INV-922, predicted gains do not ensure a physical hit.
    """
    import torch

    start = np.asarray(mask)
    if start.shape != op.shape or not np.isin(start, (0, 1)).all():
        raise ValueError("Expected a binary mask on the operator grid")
    key = _topology(start)
    if key is None or min(swaps, proposals, max_checks) < 1 or steps < 0:
        raise ValueError("Expected two non-isolated phases and valid edit budgets")
    current = start.astype(np.int8, order="C", copy=True)
    history = []
    for step in range(steps):
        rng = np.random.default_rng([seed, step])
        sites = _swap_proposals(current, current == start, swaps, proposals, rng)
        if not len(sites):
            break
        with torch.enable_grad():
            field = torch.tensor(current[None], dtype=torch.double, requires_grad=True)
            freq = op.inverse_rule_dispersion(field, direct_weight=direct_weight,
                                              binary_extension=True)
            lo, hi = smooth_edges(freq, band, tau)
            slack = torch.stack([target - lo, hi - target])
            margin = -tau * torch.logsumexp(-slack / tau, 0)
            gradient = torch.autograd.grad(margin.sum(), field)[0].detach().numpy()
        changes = gradient.ravel()[sites]
        gain = changes[:, :swaps].sum(1) - changes[:, swaps:].sum(1)
        for index in np.argsort(-gain)[:max_checks]:
            candidate = current.copy()
            candidate.ravel()[sites[index]] ^= 1
            if _topology(candidate) == key:
                current = candidate
                history.append(sites[index].tolist())
                break
        else:
            break
    return current.astype(start.dtype), history


def paired_guidance_update(clean, predict_edges, *, target, beta, delta, physics_l2,
                           tv_l2, isolation_l2, control="forward", seed=None,
                           cutoff=None, observe_physics=None, binary_forward=False):
    """Compute per-cell clean increments and norms before the Euler time factor.

    The physics vector is orthogonalized or reversed before adding the same
    geometry update. A satisfied edge target produces a zero physics vector
    in all matched controls. With binary_forward the edge predictor sees a
    thresholded mask with a straight-through derivative. Geometry stays soft.
    """
    import torch

    from phc2d.inverse.generative.spectral_laws import periodic_tv_loss_torch

    if control not in {"forward", "reverse", "orthogonal"}:
        raise ValueError("Unknown direction control")
    if control == "orthogonal" and seed is None:
        raise ValueError("Orthogonal controls need a seed")

    def magnitude(t):
        return t.flatten(1).norm(dim=1)[:, None, None]

    def normalized(t):
        return t / magnitude(t).clamp_min(1e-12)

    with torch.enable_grad():
        v = clean.detach().requires_grad_()
        u = (beta * v).sigmoid()

        def descent(loss):
            return -torch.autograd.grad(loss.sum(), v, retain_graph=True)[0]

        zero = torch.zeros_like(u)
        tv = tv_l2 * normalized(descent(periodic_tv_loss_torch(u))) if tv_l2 else zero
        iso = isolation_l2 * normalized(descent(isolated_fraction(u))) if isolation_l2 else zero
        raw = zero
        if predict_edges is not None:
            field = (u > 0.5).to(u.dtype) + (u - u.detach()) if binary_forward else u
            lo, hi = predict_edges(field)
            raw = descent(edge_loss(lo, hi, target, delta))
        projected = raw if cutoff is None else lowpass_gradient(raw, cutoff)
        direction = normalized(projected)
        if control == "reverse":
            direction = -direction
        elif control == "orthogonal":
            generator = torch.Generator(device=u.device).manual_seed(seed)
            z = torch.randn(u.shape, device=u.device, dtype=u.dtype, generator=generator)
            z = z - (z * direction).sum((1, 2), keepdim=True) * direction
            direction = normalized(z) * (magnitude(projected) > 1e-12)
        physics = physics_l2 * direction
        if observe_physics is not None:
            observe_physics(raw.detach(), physics.detach())
        update = tv + iso + physics
        norms = torch.cat([magnitude(t).flatten(1) for t in (raw, physics, tv, update)], 1)
        return update.detach(), norms.detach()

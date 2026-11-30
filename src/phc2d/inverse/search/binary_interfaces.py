"""Projection-aware edits of a periodic binary cell against two band edges."""

from __future__ import annotations


def selective_edge_loss(edges, interval, exterior, margin):
    """Half squared hinge loss for interval coverage and exclusion on the requested side."""
    import torch

    low, high = edges.unbind(-1)
    left, right = interval.unbind(-1)
    exclusion = torch.where(exterior > right, high - exterior + margin, exterior - low + margin)
    return 0.5 * (torch.relu(low - left + margin).square()
                  + torch.relu(right + margin - high).square() + torch.relu(exclusion).square())


def refine_binary_interfaces(operator, mask, reference_edges, interval, exterior, *, margin,
                             flip_counts, rounds, random_order=None):
    """Rank finite boundary flips with a locally calibrated spectrum.

    The reference is an independent edge evaluation of the input mask. Every round
    re-evaluates each candidate and the unmodified mask with the same reduced operator.
    A NumPy generator in random_order replaces the sensitivity order for a matched control.
    """
    import torch

    if rounds < 1 or not flip_counts or any(n <= 0 for n in flip_counts):
        raise ValueError("expected positive rounds and candidate sizes")
    x = torch.as_tensor(mask, dtype=torch.float64)
    if x.ndim != 2 or not torch.all((x == 0) | (x == 1)):
        raise ValueError("expected one binary material mask")
    interval = torch.as_tensor(interval, dtype=x.dtype, device=x.device)
    exterior = torch.as_tensor(exterior, dtype=x.dtype, device=x.device)
    reference = torch.as_tensor(reference_edges, dtype=x.dtype, device=x.device)
    if interval.shape != (2,) or reference.shape != (2,) or exterior.ndim or not (
        interval[0] < interval[1] and (exterior < interval[0] or exterior > interval[1])
    ):
        raise ValueError("expected two reference edges, an ordered interval and an exterior frequency")
    air, material = operator.epsilon

    def edges(occupancy):
        inverse_epsilon = 1 / air - (1 / air - 1 / material) * occupancy
        fraction = (inverse_epsilon.reciprocal() - air) / (material - air)
        return operator.evaluate(fraction)[0]

    offset = reference - edges(x[None]).detach()[0]
    trace = []
    for _ in range(rounds):
        q = x.detach().clone().requires_grad_()
        objective = selective_edge_loss(edges(q[None]) + offset, interval, exterior, margin)
        slope = torch.autograd.grad(objective.sum(), q)[0]
        boundary = torch.stack([x != x.roll(shift, dim) for dim in (0, 1) for shift in (-1, 1)]).any(0)
        allowed = torch.where(boundary.ravel())[0]
        if random_order is None:
            change = (slope * (1 - 2 * x)).ravel()
            order = allowed[torch.argsort(change[allowed])]
        else:
            order = allowed[random_order.permutation(len(allowed))]
        trials = x.expand(len(flip_counts) + 1, -1, -1).clone()
        for j, count in enumerate(flip_counts, 1):
            selected = order[:count]
            trials[j].view(-1)[selected] = 1 - x.reshape(-1)[selected]
        new_edges = edges(trials) + offset
        losses = selective_edge_loss(new_edges, interval, exterior, margin)
        best = int(losses.argmin())
        trace.append(dict(candidate_losses=losses.tolist(), chosen=best, predicted=new_edges[best].tolist()))
        x = trials[best]
    return x.to(torch.uint8), trace

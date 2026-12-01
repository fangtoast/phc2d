"""Exhaustive group exchanges between two aligned checkpoint states."""

from __future__ import annotations

from fnmatch import fnmatchcase
from itertools import combinations
from math import comb, isfinite


def partition_state(base, donor, patterns):
    """Resolve a disjoint, exhaustive partition across equal checkpoint schemas."""
    if not patterns or set(base) != set(donor):
        raise ValueError("incompatible checkpoint keys or empty component partition")
    grouped = {name: [] for name in patterns}
    for key, value in base.items():
        other = donor[key]
        if value.shape != other.shape or value.dtype != other.dtype:
            raise ValueError(f"incompatible checkpoint tensor: {key}")
        owners = [name for name, globs in patterns.items() if any(fnmatchcase(key, g) for g in globs)]
        if len(owners) != 1:
            raise ValueError(f"{key} has {len(owners)} component owners")
        grouped[owners[0]].append(key)
    if any(not keys for keys in grouped.values()):
        raise ValueError("component matched no checkpoint tensors")
    return grouped


def exchanged_state(base, donor, groups, donor_groups):
    """Copy the mapping, preserving both source states; strict-load into a separate model."""
    requested = set(donor_groups)
    if requested - groups.keys():
        raise ValueError("unknown donor component")
    state = dict(base)
    for group in requested:
        for key in groups[group]:
            state[key] = donor[key]
    return state


def factorial_effects(scores, names):
    """Report raw metric changes donor minus base. Group order defines mask bits."""
    n = len(names)
    full = (1 << n) - 1
    if not n or set(scores) != set(range(full + 1)) or not all(isfinite(v) for v in scores.values()):
        raise ValueError("a complete finite factorial is required")
    effects = {}
    for bit, name in enumerate(names):
        flag = 1 << bit
        shapley = sum((scores[mask | flag] - scores[mask]) / (n * comb(n - 1, mask.bit_count()))
                      for mask in range(full + 1) if not mask & flag)
        effects[name] = {"install": scores[flag] - scores[0],
                         "remove_cost": scores[full] - scores[full ^ flag], "shapley": shapley}
    pairs = {}
    for a, b in combinations(range(n), 2):
        first, second = 1 << a, 1 << b
        pairs[f"{names[a]}+{names[b]}"] = (
            scores[first | second] - scores[first] - scores[second] + scores[0])
    return {"donor_minus_base": scores[full] - scores[0], "groups": effects,
            "pair_interaction_on_base": pairs}

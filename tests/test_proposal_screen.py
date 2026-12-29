"""Synthetic tests for preordering the development reference pool."""

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.proposal_screen import order


def test_unfavorable_alternatives_share_priority_and_union_is_preserved():
    ids = [17, 9, 43]
    available = {(0, 1), (0, 2), (0, 4), (0, 5), (1, 1), (2, 3), (2, 4)}
    cached = {(0, 1): "143"}
    status = np.array([["miss", "miss"], ["hit", "miss"], ["miss", "unresolved"]])
    actions = np.array([[[1, 4], [0, 0], [3, 3]], [[2, 5], [1, 0], [0, 3]]])
    values = np.array([[[1.0, -0.1], [0.1, -1], [-1, -1]], [[-0.1, -0.2], [-1, -1], [-2, -1]]])
    result = order(ids, available, cached, actions, values, status)
    assert result == order(ids, available, cached, actions[::-1], values[::-1], status)
    assert [r["phase"] for r in result] == [0, 0, 1, 1, 1, 2]
    assert {(r["family"], r["action"]) for r in result[:2]} == {(17, 2), (9, 1)}
    assert result[-1] == dict(family=43, action=4, phase=2)
    assert {(r["family"], r["action"]) for r in result} == {
        (ids[i], a) for i, a in available - cached.keys()
    }


def test_no_unknown_edits_or_missing_margins():
    actions = np.array([[[3, 2]]])
    data = np.array([[[0.0, -1.0]]])
    status = np.array([["hit", "hit"]])
    with pytest.raises(ValueError, match="unavailable"):
        order([1], {(0, 2)}, {}, actions, data, status)
    with pytest.raises(ValueError, match="bad screen"):
        order([1], {(0, 2), (0, 3)}, {}, actions, data * np.nan, status)


def test_sparse_changes_are_not_counted_as_confirmed_repairs():
    import json

    from phc2d.workflows.inverse.design_diagnostics.proposal_screen import analyze, rank

    n = 46
    old = dict(
        ids=np.arange(n),
        targets=np.tile([0.76, 0.80], (n, 1)),
        add=np.ones(n, bool),
        parent=np.tile([0.78, 0.79], (n, 52, 1)),
        edges=np.tile([0.78, 0.79], (n, 1, 1)),
        error=np.zeros((n, 1)),
    )
    sites = dict(
        broad=np.zeros((n, 2), int),
        thin=np.ones((n, 2), int),
        random=np.full((n, 2), 2),
        average=np.full((n, 2), 3),
        worst_seed=np.full((n, 2), 2),
    )
    sites["average"][36:] = 1
    spectra = {
        (i, d, s): np.tile([0.78, 0.79], (8, 1))
        for i, d in np.ndindex(n, 2)
        for s in range(4 if i < 36 else 3)
    }
    spectra[0, 0, 2][:] = [0.75, 0.77]
    spectra[1, 1, 0][:] = [0.79, 0.81]
    data = dict(
        ids=old["ids"],
        targets=old["targets"],
        selected=np.array(list(spectra)),
        observations=np.stack(list(spectra.values())),
    )
    for policy, choices in sites.items():
        data["action/" + policy], data["margin/" + policy] = rank(
            old["parent"], old["targets"], old["add"], choices, spectra
        )
    cached = {(i, a) for i in range(n) for a in (1, 2)} | {(37, 19), (37, 20)}
    result = analyze(old, sites, data, data, cached)
    json.dumps(result, allow_nan=False)
    assert len(result["dense_queue"]) == 254
    assert len(result["requests"]) == 92 and result["confirmed_comparison"] is None
    main = result["summary"]["worst_seed"]
    assert main["gained"] == main["lost"] == main["new_site_positive_on_parent_miss"] == 1
    data["action/worst_seed"][0, 0] = 0
    with pytest.raises(AssertionError):
        analyze(old, sites, data, data, cached)

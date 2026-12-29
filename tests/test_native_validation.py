import numpy as np
import pytest
from phc2d.workflows.inverse.design_diagnostics.native_validation import assemble, ordering, verdict


def test_unmatched_reuses_parent_but_does_not_create_an_ordering():
    r = dict(frequency=.5, noise=12, matched=False, sha256=["mask"]*3)
    x = dict(sha256="mask", lower=.25, upper=.75, margin=.25, error=.25,
             status="unresolved", converged=True, clean=[True]*3, same_k_error=0.)
    ref = assemble([r], {(0, 0):x})
    np.testing.assert_array_equal(ref["status"], [["unresolved"]*3])
    assert ordering(ref, {})["comparable"] == 0
    with pytest.raises(ValueError):
        assemble([r], {(0, 0):dict(x, status="hit")})


def test_edit_comparison_uses_both_errors_and_separates_ties():
    ref = dict(margin=np.array([[0., 1., 0.], [2., 2., 1.], [1., 1., 0.], [1., 1., 0.]]),
               matched=np.ones(4, bool), converged=np.ones((4, 3), bool),
               error=np.array([[.1, .5, .5], [.1, .1, .1], [.1, .1, .1], [.1, .1, .1]]))
    stats = ordering(ref, {"x":np.array([[1., 0.], [1., 0.], [0., 1.], [2., 2.]])})
    assert stats["separated"] == 3 and stats["methods"]["x"] == dict(correct=1, tied=1, wrong=[2])


def test_interval_must_exclude_zero_and_no_guard_may_regress():
    a = dict(retained=2, clean_hits=3, repaired=[4], unresolved=1)
    contrast = dict(nominal=dict(interval=[-.01, -.001]), supported=False)
    s = dict(methods={"direct/spread":a.copy(), "model":a}, comparisons={"model":contrast})
    assert verdict(s, "model")["passed"]
    for key, value in (("retained", 1), ("clean_hits", 2), ("repaired", []), ("unresolved", 2)):
        s["methods"]["direct/spread"] = dict(a, **{key:value})
        assert not verdict(s, "model")["passed"]
    s["methods"]["direct/spread"] = a
    contrast["nominal"]["interval"][1] = 0.
    assert not verdict(s, "model")["passed"]

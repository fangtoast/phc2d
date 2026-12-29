import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.native_coverage import at_eight, verify


def test_prefix_selects_routed_edit_only_and_keeps_skips():
    y = np.tile([.25, .75], (4, 2, 8, 1))
    y[0, 0, 7] = [.5, .8]
    y[1, 1, 5] = [.375, .9]
    x = dict(points16=np.tile(np.arange(16), (4, 1)), points=np.tile(np.arange(8), (4, 1)),
             targets=np.full((4, 1), .5), margin=np.full(4, .125))
    x["count/both8"] = np.array([[8, 8], [8, 8], [8, 8], [0, 0]])
    x["count/model16"] = np.array([[16, 0], [0, 16], [0, 16], [0, 0]])
    a = at_eight(x, y)
    np.testing.assert_array_equal(a["both8"], [2, 1, 1, 0])
    np.testing.assert_array_equal(a["model16"], [0, 0, 2, 0])
    x["points"][0, 1] = 9
    with pytest.raises(ValueError):
        at_eight(x, y)


def test_changed_digest_rejected(tmp_path):
    (tmp_path/"data").write_bytes(b"changed")
    with pytest.raises(ValueError):
        verify(tmp_path, {"data":"wrong"})

def test_extended_measurement_can_demote_but_not_promote_and_skip_is_unobserved():
    from phc2d.workflows.inverse.design_diagnostics.coverage_assessment import assess

    n = 4
    y = np.tile([.25, .75], (n, 2, 16, 1))
    y[0, 1, 15] = [.5, .75]
    y[1, 0, 8] = [.4, .75]
    y[3, :, 8:] = np.nan
    valid = np.array([True, True, True, False])
    x = dict(points16=np.tile(np.arange(16), (n, 1)), points=np.tile(np.arange(8), (n, 1)),
             targets=np.full((n, 1), .5), margin=np.full(n, .125), noise=np.arange(n),
             values=y[:, :, :8], ids=np.arange(n)+5, enabled=valid, skip=~valid, matched=np.ones(n, bool),
             prior=np.array([False, True, False, False]))
    x["count/both8"] = valid[:, None] * [8, 8]
    x["count/broad16"] = valid[:, None] * [0, 16]
    x["count/thin16"] = valid[:, None] * [16, 0]
    x.update({"first/"+k:a for k, a in at_eight(x, x["values"]).items()})
    args = (x, y, np.array(["miss"]*n), dict(seed=12, draws=100))
    metrics, a = assess(*args)
    assert metrics["methods"]["broad16"]["changed_new"] == [5]
    assert metrics["methods"]["thin16"]["changed"] == [6]
    assert metrics["methods"]["thin16"]["changed_new"] == []
    np.testing.assert_array_equal(a["broad16"], [0, 2, 2, 0])
    y[3, 1, 15] = [.25, .75]
    with pytest.raises(ValueError):
        assess(*args)

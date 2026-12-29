"""Checks for autonomous gap constraints."""
import pytest
from phc2d.inverse.generative.gap_discovery import GapRequest


def test_coverage_does_not_imply_centering():
    assert GapRequest(3, "cover", .49).accepts(.47, .54, .0002)
    req = GapRequest(3, "center", .49)
    assert not req.accepts(.47, .54, .0002)
    assert req.accepts(.47, .51, .0002)
    assert not req.accepts(.4719, .5119, .0002)
    assert not GapRequest(3, "cover", .49).accepts(.4899, .55, .0002)


def test_numerical_bounds_and_proxy_disagree():
    req = GapRequest(1)
    assert req.interval(.4, .6, .01) == pytest.approx((.36, .44))
    assert req.merit(.4, .6) == pytest.approx(.4)
    assert not req.accepts(.4, .401, .001)
    assert not req.accepts(.4, float("nan"))
    with pytest.raises(ValueError):
        req.interval(.5, .4, 0)
    assert GapRequest(3, "center", .49).merit(.4, .6) < req.merit(.4, .6)


@pytest.mark.parametrize("args", [(0,), (1, "other"), (1, "free", .4), (1, "center"), (2, "cover", -1)])
def test_invalid_request(args):
    with pytest.raises(ValueError):
        GapRequest(*args)



def test_restarts_keep_both_sources_and_deduplicate():
    from phc2d.inverse.generative.gap_discovery import select_restarts

    def record(key, upper):
        return key, {"lower": 0.4, "upper": upper, "mask_sha": key}

    original = [record("x", .48), record("y", .51), record("z", .55)]
    generated = [record("z", .55), record("u", .43), record("v", .45)]
    top = select_restarts(original, generated, 4, GapRequest(3), reserve=2)
    assert [p[0] for p in top] == ["z", "y", "v", "x"]
    with pytest.raises(ValueError):
        select_restarts(original, generated, 2, GapRequest(3), reserve=2)

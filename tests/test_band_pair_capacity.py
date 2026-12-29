"""Synthetic paired effects and promotion checks for six-arm studies."""

import pytest

from phc2d.workflows.forward.training_studies.band_pair_campaign import contrast


def _report(fn, fp, mre, narrow):
    return {
        "micro": dict(fn=fn, fp=fp, precision=0.6, recall=0.6),
        "spectrum": {"mre_b2_last_pct": mre},
        "width_bins": {"(0,0.005]": {"recall": narrow}},
        "per_pair": {"B8-B9": dict(fn=4, fp=5)},
    }


@pytest.fixture
def arms():
    return {
        "A": _report(126, 167, 0.56, 0.40),
        "B": _report(118, 178, 0.55, 0.36),
        "C": _report(125, 141, 0.57, 0.46),
        "D": _report(109, 100, 0.56, 0.52),
        "E": _report(119, 136, 0.52, 0.38),
        "F": _report(115, 121, 0.54, 0.51),
    }


@pytest.fixture
def rules():
    return dict(
        capacity_controls={"C": "E", "D": "F"},
        protected_pairs=["B8-B9"],
        max_mre_relative_regression=0.05,
        max_pair_extra_errors=3,
        goals=dict(mre_pct=0.5909, precision=0.75, recall=0.75, narrow_recall=0.6),
    )


def test_matched_width_effects_and_loss_interaction(arms, rules):
    report = contrast(dict(reversed(arms.items())), arms["A"], rules)
    assert set(report) == {"effects", "arms", "eligible"}
    assert set(report["eligible"]) == {"C", "D"}
    assert report["effects"]["fn"]["interaction"] == -8
    keys = ("C-E", "D-F", "F-E", "capacity_interaction")
    for metric, expected in {
        "fn": (6, -6, -4, -12),
        "fp": (5, -21, -15, -26),
        "mre_pct": (0.05, 0.02, 0.02, -0.03),
        "narrow_recall": (0.08, 0.01, 0.13, -0.07),
    }.items():
        assert [report["effects"][metric][k] for k in keys] == pytest.approx(expected)


@pytest.fixture
def width_rules(rules):
    del rules["capacity_controls"]
    return dict(rules, width_controls={"B": "E", "D": "F"})


def test_pair_edges_versus_signed_width_by_head(arms, width_rules):
    report = contrast(dict(reversed(arms.items())), arms["A"], width_rules)
    assert report["eligible"] == ["D"]
    for arm in "CEF":
        assert all(report["arms"][arm]["checks"].values())
        assert not report["arms"][arm]["eligible"]
    effects = report["effects"]
    assert effects["fn"]["interaction"] == -8
    keys = ("D-A", "B-E", "D-F", "E-A", "F-C", "width_interaction")
    for metric, expected in {
        "fn": (-17, -1, -6, -7, -10, -5),
        "fp": (-67, 42, -21, -31, -20, -63),
        "mre_pct": (0, 0.03, 0.02, -0.04, -0.03, -0.01),
        "narrow_recall": (0.12, -0.02, 0.01, -0.02, 0.05, 0.03),
    }.items():
        assert set(effects[metric]) == {"B-A", "C-A", "D-C", "interaction", *keys}
        assert [effects[metric][k] for k in keys] == pytest.approx(expected)
    arms["B"]["micro"]["fp"] = 160
    arms["D"]["per_pair"]["B8-B9"]["fn"] += 4
    assert contrast(arms, arms["A"], width_rules)["eligible"] == ["B"]


def test_pair_edges_missing_narrow_control_does_not_invent_effect(arms, width_rules):
    arms["E"]["width_bins"]["(0,0.005]"]["recall"] = None
    effects = contrast(arms, arms["A"], width_rules)["effects"]["narrow_recall"]
    assert {k for k, value in effects.items() if value is None} == {
        "B-E", "E-A", "width_interaction"
    }


def test_width_and_capacity_controls_are_not_interchangeable(arms, width_rules):
    with pytest.raises(ValueError, match="width_controls"):
        contrast(arms, arms["A"], dict(width_rules, capacity_controls={"C": "E", "D": "F"}))
    with pytest.raises(ValueError, match="width_controls"):
        contrast(arms, arms["A"], dict(width_rules, width_controls={"C": "E", "D": "F"}))
    del arms["F"]
    with pytest.raises(ValueError, match="width_controls"):
        contrast(arms, arms["A"], width_rules)


def test_controls_cannot_start_confirmation_or_override_gates(arms, rules):
    arms["C"]["per_pair"]["B8-B9"]["fp"] += 4
    arms["D"]["spectrum"]["mre_b2_last_pct"] = 0.59
    report = contrast(arms, arms["A"], rules)
    assert report["eligible"] == []
    for arm in "EF":
        assert all(report["arms"][arm]["checks"].values())
        assert not report["arms"][arm]["eligible"]
    arms["B"]["micro"]["fp"] = 160
    assert contrast(arms, arms["A"], rules)["eligible"] == ["B"]


@pytest.mark.parametrize("controls", [{"C": "F", "D": "E"}, {"C": "E"}, None])
def test_wrong_capacity_mapping_is_rejected(arms, rules, controls):
    rules["capacity_controls"] = controls
    with pytest.raises(ValueError, match="capacity_controls"):
        contrast(arms, arms["A"], rules)


@pytest.mark.parametrize("missing", ["E", "F"])
def test_missing_control_is_rejected(arms, rules, missing):
    del arms[missing]
    with pytest.raises(ValueError, match="capacity_controls"):
        contrast(arms, arms["A"], rules)


def test_no_narrow_positives_has_undefined_recall_effects(arms, rules):
    for arm in arms.values():
        arm["width_bins"]["(0,0.005]"]["recall"] = None
    report = contrast(arms, arms["A"], rules)
    assert set(report["effects"]["narrow_recall"].values()) == {None}


def test_legacy_auxiliary_arms_are_not_capacity_controls(arms, rules):
    del rules["capacity_controls"]
    original = contrast({k: arms[k] for k in "ABCD"}, arms["A"], rules)
    arms["G"] = arms["A"]
    legacy = contrast(arms, arms["A"], rules)
    assert set(legacy["effects"]) == {"fn", "fp", "mre_pct"}
    assert legacy["effects"]["fn"] == {"B-A": -8, "C-A": -1, "D-C": -16, "interaction": -8}
    for key in "EFG":
        del legacy["arms"][key]
    assert legacy == original

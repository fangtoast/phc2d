"""Control pairing, split isolation and promotion rules for the factorial study."""

from copy import deepcopy

import pytest
import yaml

from phc2d.workflows.forward.training_studies.band_pair_campaign import check_arm, contrast


@pytest.fixture
def config(request):
    from pathlib import Path

    study = getattr(request, "param", "041_paired_heads")
    path = Path(__file__).resolve().parents[1] / f"configs/research/exp_fwd_{study}.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_protection_and_eligibility(config):
    rules = config["campaign"]
    base = dict(micro=dict(fn=30, fp=40, recall=0.8, precision=0.78),
                spectrum=dict(mre_b2_last_pct=0.56),
                width_bins={"(0,0.005]": dict(recall=0.65)},
                per_pair={p: dict(fn=4, fp=5) for p in rules["protected_pairs"]})
    arms = {k: deepcopy(base) for k in "ABCDE"}
    for key in "BCDE":
        arms[key]["micro"].update(fn=29, fp=39)
    arms["B"]["spectrum"]["mre_b2_last_pct"] = 0.59
    arms["C"]["per_pair"]["B4-B5"]["fn"] = 8
    arms["D"]["micro"]["fn"] = 25
    report = contrast(arms, base, rules)
    assert report["eligible"] == ["D"]
    assert report["effects"]["fn"]["interaction"] == -3
    assert report["arms"]["B"]["goals_met"]["mre_pct"]
    assert not report["arms"]["B"]["checks"]["mre"]
    arms["D"]["micro"]["fp"] = 40
    assert not contrast(arms, base, rules)["eligible"]


def test_mismatched_rng_or_test_split_is_fatal(config):
    info = dict(arm="A", seed=0, epochs=300, samples_seen=2400000, optimizer_steps=37500,
                selection_split="validation", test_executed=False,
                initial_backbone_sha256="w", initial_head_sha256="h", architecture_fingerprint="a",
                train_subset_hash="t", idx_val_hash="v", idx_test_hash="z", k_points_sha256="k",
                dataset_sha256="d", rng_history_sha256="r")
    check_arm(config, "B", 0, dict(info, arm="B"), {"A": info})
    check_arm(config, "C", 0, dict(info, arm="C", initial_head_sha256="c"), {"A": info})
    for changed in (dict(test_executed=True), dict(initial_head_sha256="bad"),
                    dict(rng_history_sha256="bad"), dict(optimizer_steps=160)):
        with pytest.raises(ValueError):
            check_arm(config, "B", 0, dict(info, arm="B", **changed), {"A": info})


@pytest.mark.parametrize(
    "config,pilot,confirmation",
    [("041_paired_heads", "ABCDEFG", "ABCD"), ("046_pair_edges", "ABCDEF", "ABCDEF")],
    indirect=["config"],
)
@pytest.mark.parametrize("eligible, repeats", [([], []), (["B", "D"], ["D"])])
def test_repetition_and_recovery_have_fixed_scope(
    config, tmp_path, monkeypatch, eligible, repeats, pilot, confirmation
):
    """Exercise the actual campaign driver without reserving a GPU or training."""
    pytest.importorskip("fcntl")
    torch = pytest.importorskip("torch")
    from phc2d.workflows.forward.training_studies import band_pair_campaign as campaign

    conf = tmp_path / "config.yaml"
    conf.write_text(yaml.safe_dump(config), encoding="utf-8")
    out = tmp_path / "run"
    out.mkdir()
    monkeypatch.setattr(campaign, "make_run_dir", lambda _: out)
    monkeypatch.setattr(campaign, "load_reference", lambda _: (None, None))
    monkeypatch.setattr(torch.cuda, "get_device_name", lambda _: config["campaign"]["gpu_name"])
    seen = []

    def one_seed(cfg, directory, seed, names, reference, frozen, history, deadline):
        if not seen:
            seen.append("interrupt")
            raise TimeoutError("simulate an interrupted pilot")
        seen.append((seed, names))
        history.extend(names)
        return dict(eligible=eligible if seed == 0 else ["D"])

    monkeypatch.setattr(campaign, "_run_seed", one_seed)
    with pytest.raises(TimeoutError):
        campaign.run_campaign(conf)
    original = (out / "pilot.deadline").read_bytes()
    assert not (out / "results.json").exists()
    result = campaign.run_campaign(conf, resume=out)
    assert (out / "pilot.deadline").read_bytes() == original
    assert result["completed_arms"] == len(pilot) + (2 * len(confirmation) if eligible else 0)
    assert result["repeated_improvement"] == repeats
    assert seen[1] == (0, pilot)
    assert seen[2:] == ([(1, confirmation), (2, confirmation)] if eligible else [])
    with pytest.raises(FileExistsError):
        campaign.run_campaign(conf, resume=out)

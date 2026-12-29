"""Exercise the CPU-side admission and aggregation of parallel band-pair runs."""

import csv
import runpy
import subprocess
import time
from pathlib import Path

import pytest
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.runs import write_json
from phc2d.workflows.forward.training_studies import band_pair_parallel as parallel


def _metrics(errors=10):
    return {
        "micro": dict(fn=errors, fp=errors, precision=0.8, recall=0.8,
                      fn_at_true=3, fn_after_search=errors - 3),
        "spectrum": {"mre_b2_last_pct": 0.55},
        "width_bins": {"(0,0.005]": {"recall": 0.7}},
        "per_pair": {"B4-B5": dict(fn=2, fp=3)},
    }


@pytest.fixture
def profile(tmp_path, request):
    root = Path(__file__).resolve().parents[1]
    experiment = getattr(request, "param", "041")
    remote = root / f"configs/research/exp_fwd_{experiment}_paracloud.yaml"
    job = yaml.safe_load(remote.read_text(encoding="utf-8"))
    assert file_sha256(root / job["base"]) == job["base_sha256"]
    cfg = yaml.safe_load((root / job["base"]).read_text(encoding="utf-8"))
    assert cfg["experiment_id"] == f"EXP-FWD-{experiment}"
    cfg["training"].update(max_epochs=2, train_size=6, effective_batch_size=3)
    cfg["campaign"]["protected_pairs"] = ["B4-B5"]
    cfg["arms"] = dict(reversed(cfg["arms"].items()))
    ref = write_json(tmp_path / "reference/metrics.json", {"frozen": _metrics()})
    cfg["reference"] = dict(run=str(ref.parent), metrics_sha256=file_sha256(ref))
    base = tmp_path / "base.yaml"
    base.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    job.update(base=str(base), base_sha256=file_sha256(base))
    path = tmp_path / "parallel.yaml"
    path.write_text(yaml.safe_dump(job), encoding="utf-8")
    return path


def _records(cfg, suite, phase, winner=None, bad_meta=None, bad_pair=None):
    commit = parallel.read(suite / "run.meta.json")["git_commit"]
    for seed, arm in parallel.tasks(cfg, phase):
        dest = suite / f"seed_{seed}" / arm
        head = cfg["arms"][arm].get("dense_head_hidden_dim", "linear")
        info = dict(
            seed=seed,
            arm=arm,
            best_epoch=1,
            epochs=2,
            optimizer_steps=4,
            samples_seen=12,
            test_executed=False,
            selection_split="validation",
            training_seconds=1.0,
            initial_backbone_sha256=f"model-{seed}",
            initial_head_sha256=f"{head}-{seed}",
            initial_coefficients_sha256=f"coefficients-{seed}",
            initial_basis_sha256="frozen-basis",
            architecture_fingerprint=str(head),
            train_subset_hash="train",
            idx_val_hash="val",
            idx_test_hash="test",
            k_points_sha256="grid",
            dataset_sha256="data",
            rng_history_sha256=f"rng-{seed}",
        )
        meta = dict(
            device_name=cfg["campaign"]["gpu_name"],
            torch_version=cfg["parallel"]["torch"],
            git_commit=commit,
        )
        if bad_meta and arm == "F":
            meta[bad_meta] = "other"
        if bad_pair and arm == bad_pair[0]:
            info[bad_pair[1]] = "unpaired"
        paths = [
            write_json(dest / "results.json", info),
            write_json(dest / "metrics.json", _metrics(8 if arm == winner else 10)),
            write_json(dest / "run.meta.json", meta),
        ]
        write_json(dest / "complete.json", {"hashes": {p.name: file_sha256(p) for p in paths}})


@pytest.mark.parametrize(
    "profile,arms,repeats",
    [
        ("041", "ABCDEFG", "ABCD"),
        ("042", "ABCD", "ABCD"),
        ("043", "ABCD", "ABCD"),
        ("045", "ABCDEF", "ABCDEF"),
        ("046", "ABCDEF", "ABCDEF"),
        ("047", "ABCD", "ABCD"),
        ("048", "ABCD", "ABCD"),
        ("049", "ABCD", "ABCD"),
        ("050", "ABCDE", "ABCDE"),
        ("051", "ABCD", "ABCD"),
        ("052", "ABCD", "ABCD"),
        ("053", "ABCD", "ABCD"),
        ("054", "ABCD", "ABCD"),
        ("057", "ABCD", "ABCD"),
        ("058", "ABCD", "ABCD"),
        ("059", "ABCD", "ABCD"),
        ("060", "ABCD", "ABCD"),
    ],
    indirect=["profile"],
)
def test_pilot_then_two_complete_factorial_repeats(profile, tmp_path, arms, repeats):
    suite = tmp_path / "suite"
    cfg = parallel.prepare(profile, suite)
    assert parallel.tasks(cfg, "pilot") == [(0, a) for a in arms]
    assert parallel.tasks(cfg, "confirmation") == [(s, a) for s in (1, 2) for a in repeats]
    assert cfg["campaign"]["gpu_name"] == cfg["parallel"]["gpu_name"]
    with pytest.raises(FileExistsError):
        parallel.prepare(profile, suite)
    with pytest.raises(ValueError, match="phase"):
        parallel.tasks(cfg, "other")

    winner = "C" if cfg["experiment_id"] == "EXP-FWD-047" else "D"
    _records(cfg, suite, "pilot", winner)
    assert parallel.collect(cfg, suite, "pilot") is True
    assert not (suite / "results.json").exists()
    parallel.require_pilot(cfg, suite)
    _records(cfg, suite, "confirmation", winner)
    assert parallel.collect(cfg, suite, "confirmation") is False
    result = parallel.read(suite / "results.json")
    expected_count = len(arms) + 2 * len(repeats)
    assert result["completed_arms"] == expected_count
    assert result["repeated_improvement"] == [winner]
    assert not result["test_executed"] and not result["physical_validation"]
    with (suite / "history.csv").open() as stream:
        assert len(list(csv.DictReader(stream))) == expected_count
    with pytest.raises(ValueError, match="qualifying pilot"):
        parallel.require_pilot(cfg, suite)


def test_region_protocol_rejects_mismatched_attention_controls():
    from phc2d.workflows.forward.training_studies.band_pair_campaign import campaign_arms
    from phc2d.workflows.forward.training_studies.band_pair_training import _resolve

    cfg = yaml.safe_load(Path("configs/research/exp_fwd_053_region_query.yaml").read_text())
    assert campaign_arms(cfg) == ("ABCD", "ABCD")
    assert _resolve(cfg, "B", 0)["model"]["params"]["head_kind"] == "k_conditioned"
    assert _resolve(cfg, "C", 0)["model"]["name"] == "global_local_region_query_v1"
    assert _resolve(cfg, "D", 0)["model"]["params"]["region_readout"] == "attention"
    cfg["arms"]["D"]["region_grid"] = [3, 3]
    with pytest.raises(ValueError, match="region-query"):
        campaign_arms(cfg)


def test_region_edge_protocol_requires_matched_heads_and_increasing_doses():
    from phc2d.workflows.forward.training_studies.band_pair_campaign import campaign_arms
    from phc2d.workflows.forward.training_studies.band_pair_training import _resolve

    cfg = yaml.safe_load(Path("configs/research/exp_fwd_054_region_edge.yaml").read_text())
    assert campaign_arms(cfg) == ("ABCD", "ABCD")
    for a in "BCD":
        assert _resolve(cfg, a, 0)["model"]["params"]["region_readout"] == "attention"
    cfg["arms"]["C"]["loss"]["edge_weight"] = cfg["arms"]["D"]["loss"]["edge_weight"]
    with pytest.raises(ValueError, match="increasing"):
        campaign_arms(cfg)


@pytest.mark.parametrize("channels", [False, True])
def test_periodic_training_only_is_paired_and_replayable(channels):
    torch = pytest.importorskip("torch")
    from phc2d.workflows.forward.training_studies.band_pair_campaign import (
        campaign_arms, candidate_arms,
    )
    from phc2d.workflows.forward.training_studies.band_pair_training import (
        _resolve, training_predictor,
    )

    cfg = yaml.safe_load(Path("configs/research/exp_fwd_056_translation.yaml").read_text())
    assert campaign_arms(cfg) == ("ABCD", "ABCD")
    assert candidate_arms(cfg["campaign"]) == ("C", "D")
    x = torch.arange(24 * 2 * 5 * 7, dtype=torch.float32).reshape(24, 2, 5, 7)
    if not channels:
        x = x[:, 0]
    x.requires_grad_()

    def identity(model, inputs):
        return inputs

    def make(arm, seed=0, epoch=3):
        tr = _resolve(cfg, arm, seed)["training"]
        return training_predictor(identity, tr, epoch, "cpu", torch)

    state = torch.get_rng_state()
    assert make("A") is make("B") is identity
    full = make("D")
    d = full(None, x)
    c = make("C")(None, x)
    assert torch.equal(d, make("D")(None, x))
    for other in (full, make("D", seed=1), make("D", epoch=4)):
        assert not torch.equal(d, other(None, x))
    assert torch.equal(state, torch.get_rng_state())
    assert not torch.equal(c, x) and not torch.equal(c, d)
    for orig, half, shifted in zip(x, c, d):
        assert torch.equal(half, orig) or torch.equal(half, shifted)
        assert any(torch.equal(shifted, orig.roll((i, j), (-2, -1)))
                   for i in range(5) for j in range(7))
    d.sum().backward()
    torch.testing.assert_close(x.grad, torch.ones_like(x))
    cfg["arms"]["C"]["translation_probability"] = 1.0
    with pytest.raises(ValueError, match="translation arms"):
        campaign_arms(cfg)

    cfg = yaml.safe_load(Path("configs/research/exp_fwd_057_translation_edge.yaml").read_text())
    assert campaign_arms(cfg) == ("ABCD", "ABCD")
    assert candidate_arms(cfg["campaign"]) == ("C", "D")
    assert make("A") is identity
    predictors = [make(a) for a in "BCD"]
    for _ in range(3):
        b, c, d = (predict(None, x) for predict in predictors)
        assert torch.equal(b, c) and torch.equal(b, d) and not torch.equal(b, x)
    cfg["arms"]["B"]["translation_probability"] = 0.5
    with pytest.raises(ValueError, match="matched full translation"):
        campaign_arms(cfg)
    cfg["arms"]["B"]["translation_probability"] = 1.0
    cfg["arms"]["D"]["loss"]["edge_weight"] = 0.1
    with pytest.raises(ValueError, match="translation-edge weights"):
        campaign_arms(cfg)


def test_spectral_region_protocol_freezes_factorial_controls():
    from phc2d.workflows.forward.training_studies.band_pair_campaign import campaign_arms
    from phc2d.workflows.forward.training_studies.band_pair_training import _resolve

    cfg = yaml.safe_load(Path("configs/research/exp_fwd_055_spectral_region.yaml").read_text())
    assert campaign_arms(cfg) == ("ABCD", "ABCD")
    assert _resolve(cfg, "C", 0)["model"]["params"]["region_readout"] == "spectral_attention"
    cfg["arms"]["B"]["region_readout"] = "spectral_attention"
    with pytest.raises(ValueError, match="spectral-region"):
        campaign_arms(cfg)


@pytest.mark.parametrize("profile", ["047"], indirect=True)
def test_site_controls_keep_one_readout_and_separate_search_errors(profile, tmp_path):
    cfg = parallel.prepare(profile, tmp_path / "suite")
    arms = cfg["arms"]
    assert all(set(spec) == {"loss"} for spec in arms.values())
    assert not cfg["model"]["params"].get("dense_head_hidden_dim")
    assert arms["A"]["loss"] == "normalized_full_matrix_mse"
    single = dict(name="joint_extrema_v1", alpha=0.05, beta=0.05, tolerance=1e-6,
                  selection="predicted")
    assert arms["B"]["loss"] == single
    assert arms["C"]["loss"] == dict(single, predicted_top_k=4)
    assert arms["D"]["loss"] == dict(single, predicted_top_k=4, selection="random",
                                    random_seed=47000)
    reports = {a: _metrics(n) for a, n in zip("ABCD", (10, 9, 6, 8), strict=True)}
    reports["B"]["width_bins"]["(0,0.005]"]["recall"] = None
    result = parallel.contrast(reports, _metrics(), cfg["campaign"])
    assert result["eligible"] == ["C"]
    effects = result["effects"]
    assert effects["fn_after_search"] == {"B-A": -1, "C-A": -4, "C-B": -3,
                                         "C-D": -2, "D-A": -2}
    assert set(effects["fn_at_true"].values()) == {0}
    assert effects["narrow_recall"]["C-B"] is None


@pytest.mark.parametrize("profile", ["043", "045"], indirect=True)
def test_open_gap_loss_is_frozen_for_both_readouts(profile, tmp_path):
    suite = tmp_path / "suite"
    parallel.prepare(profile, suite)
    resolved = yaml.safe_load((suite / "config.resolved.yaml").read_text(encoding="utf-8"))
    arms = resolved["arms"]
    assert arms["A"]["loss"] == arms["C"]["loss"] == "normalized_full_matrix_mse"
    assert (
        arms["B"]["loss"]
        == arms["D"]["loss"]
        == {
            "name": "sampled_open_bce_v1",
            "open_weight": 0.2,
            "temperature": 0.0025,
            "positive_weight": 1.61169,
        }
    )
    if resolved["experiment_id"] == "EXP-FWD-045":
        rules = resolved["campaign"]
        assert (rules["pilot_hours"], rules["confirmation_hours"]) == (15, 30)
        assert rules["capacity_controls"] == {"C": "E", "D": "F"}
        assert arms["E"]["loss"] == arms["A"]["loss"]
        assert arms["F"]["loss"] == arms["B"]["loss"]
        for pair, width in (("AB", None), ("CD", 256), ("EF", 128)):
            assert all(arms[k].get("dense_head_hidden_dim") == width for k in pair)


@pytest.mark.parametrize("profile", ["046"], indirect=True)
def test_frozen_full_pair_edge_and_signed_width_controls(profile, tmp_path):
    suite = tmp_path / "suite"
    cfg = parallel.prepare(profile, suite)
    arms, rules = cfg["arms"], cfg["campaign"]
    assert rules["width_controls"] == {"B": "E", "D": "F"}
    assert "capacity_controls" not in rules
    assert (rules["pilot_hours"], rules["confirmation_hours"]) == (15, 30)
    for group, width in (("ABE", None), ("CDF", 256)):
        mse, edge, gap = (arms[a] for a in group)
        assert all(arms[a].get("dense_head_hidden_dim") == width for a in group)
        assert mse["loss"] == "normalized_full_matrix_mse"
        assert edge["loss"] == {"name": "sampled_pair_edge_huber_v1", "edge_weight": 0.1}
        assert gap["loss"] == {"name": "signed_gap_huber_v1", "gap_weight": 0.1}
    write_json(suite / "metrics.json", {"0": {"eligible": ["C"]}})
    with pytest.raises(ValueError, match="qualifying pilot"):
        parallel.require_pilot(cfg, suite)


@pytest.mark.parametrize(
    "profile,count,winner",
    [
        ("041", 7, "E"),
        ("042", 4, None),
        ("043", 4, None),
        ("045", 6, "E"),
        ("045", 6, "F"),
        ("046", 6, "C"),
        ("046", 6, "E"),
        ("046", 6, "F"),
        ("047", 4, "B"),
        ("047", 4, "D"),
        ("049", 4, "B"),
        ("049", 4, "C"),
        ("050", 5, "B"),
        ("050", 5, "E"),
        ("051", 4, "B"),
        ("052", 4, "B"),
        ("053", 4, "B"),
        ("054", 4, "B"),
        ("057", 4, "B"),
        ("058", 4, "B"),
        ("059", 4, "B"),
        ("060", 4, "B"),
    ],
    indirect=["profile"],
)
def test_no_eligible_pilot_stops_without_repeats(profile, tmp_path, count, winner):
    suite = tmp_path / "suite"
    cfg = parallel.prepare(profile, suite)
    _records(cfg, suite, "pilot", winner)
    assert parallel.collect(cfg, suite, "pilot") is False
    result = parallel.read(suite / "results.json")
    assert result["completed_arms"] == count
    assert result["pilot_eligible"] == result["repeated_improvement"] == []
    with pytest.raises(ValueError, match="qualifying pilot"):
        parallel.collect(cfg, suite, "confirmation")


@pytest.mark.parametrize("profile", ["045", "046"], indirect=True)
@pytest.mark.parametrize(
    "arm,field",
    [
        ("B", "initial_head_sha256"),
        ("D", "initial_head_sha256"),
        ("F", "initial_head_sha256"),
        ("E", "initial_backbone_sha256"),
        ("F", "rng_history_sha256"),
    ],
)
def test_six_arm_study_rejects_broken_pairing(profile, tmp_path, arm, field):
    suite = tmp_path / "suite"
    cfg = parallel.prepare(profile, suite)
    _records(cfg, suite, "pilot", winner="D", bad_pair=(arm, field))
    with pytest.raises(ValueError, match=field):
        parallel.collect(cfg, suite, "pilot")
    assert not (suite / "metrics.json").exists()


@pytest.mark.parametrize("field", ["device_name", "git_commit", "torch_version"])
def test_reject_mixed_provenance_even_with_valid_file_hashes(profile, tmp_path, field):
    suite = tmp_path / "suite"
    cfg = parallel.prepare(profile, suite)
    _records(cfg, suite, "pilot", bad_meta=field)
    with pytest.raises(ValueError, match="mixed platform or source"):
        parallel.collect(cfg, suite, "pilot")
    assert not (suite / "metrics.json").exists()


@pytest.mark.parametrize(
    "profile,arm", [("041", "D"), ("045", "F"), ("046", "E")], indirect=["profile"]
)
def test_confirmation_requires_all_markers_and_unchanged_evidence(profile, tmp_path, arm):
    suite = tmp_path / "suite"
    cfg = parallel.prepare(profile, suite)
    _records(cfg, suite, "pilot", "B")
    assert parallel.collect(cfg, suite, "pilot")
    _records(cfg, suite, "confirmation", "B")
    dest = suite / "seed_2" / arm
    marker = dest / "complete.json"
    saved = marker.read_bytes()
    marker.unlink()
    with pytest.raises(FileNotFoundError):
        parallel.collect(cfg, suite, "confirmation")
    marker.write_bytes(saved)
    write_json(dest / "metrics.json", _metrics(0))
    with pytest.raises(ValueError, match="modified"):
        parallel.collect(cfg, suite, "confirmation")
    assert not (suite / "results.json").exists()
    assert set(parallel.read(suite / "metrics.json")) == {"0"}


@pytest.mark.parametrize(
    "override,reason",
    [
        (dict(base_sha256="changed"), "base config"),
        (dict(max_parallel=7), "parallel task list"),
        (dict(minutes_per_task=180), "budget"),
    ],
)
def test_reject_invalid_parallel_profile_before_creating_suite(profile, tmp_path, override, reason):
    job = yaml.safe_load(profile.read_text(encoding="utf-8"))
    profile.write_text(yaml.safe_dump({**job, **override}), encoding="utf-8")
    suite = tmp_path / "suite"
    with pytest.raises(ValueError, match=reason):
        parallel.prepare(profile, suite)
    assert not suite.exists()


def test_n40_exclusions_preserve_hostlists(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    excluded = runpy.run_path(str(root / "jobs/paracloud_submit_exp_fwd_041.py"))["excluded_nodes"]
    extra = "g[0010,0020],g0768"
    monkeypatch.setenv("SBATCH_EXCLUDE", extra)
    assert excluded("n40") == extra + ",g0697,g0952,g0956"
    assert excluded("n56") == extra


@pytest.mark.parametrize(
    "profile,prefix,array,repeat_array",
    [
        ("041", "f041_", "--array=0-6%7", "--array=0-7%8"),
        ("042", "f042_", "--array=0-3%4", "--array=0-7%8"),
        ("043", "f043_", "--array=0-3%4", "--array=0-7%8"),
        ("045", "f045_", "--array=0-5%6", "--array=0-11%8"),
        ("046", "f046_", "--array=0-5%6", "--array=0-11%8"),
        ("047", "f047_", "--array=0-3%4", "--array=0-7%8"),
        ("048", "f048_", "--array=0-3%4", "--array=0-7%8"),
        ("049", "f049_", "--array=0-3%4", "--array=0-7%8"),
        ("050", "f050_", "--array=0-4%5", "--array=0-9%8"),
        ("051", "f051_", "--array=0-3%4", "--array=0-7%8"),
        ("052", "f052_", "--array=0-3%4", "--array=0-7%8"),
        ("053", "f053_", "--array=0-3%4", "--array=0-7%8"),
        ("054", "f054_", "--array=0-3%4", "--array=0-7%8"),
        ("055", "f055_", "--array=0-3%4", "--array=0-7%8"),
        ("056", "f056_", "--array=0-3%4", "--array=0-7%8"),
        ("057", "f057_", "--array=0-3%4", "--array=0-7%8"),
        ("058", "f058_", "--array=0-3%4", "--array=0-7%8"),
        ("059", "f059_", "--array=0-3%4", "--array=0-7%8"),
        ("060", "f060_", "--array=0-3%4", "--array=0-7%8"),
    ],
    indirect=["profile"],
)
def test_slurm_submission_is_once_per_phase(
    profile, tmp_path, monkeypatch, prefix, array, repeat_array
):
    suite = tmp_path / "suite"
    cfg = parallel.prepare(profile, suite)
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    driver = runpy.run_path(str(root / "jobs/paracloud_submit_exp_fwd_041.py"))
    excluded = {"f045_": "g0956", "f046_": "g0956,g0952", "f047_": "g0952,g0956"}.get(prefix)
    if excluded:
        monkeypatch.setenv("SBATCH_EXCLUDE", excluded)
    else:
        monkeypatch.delenv("SBATCH_EXCLUDE", raising=False)
    commands = []

    def sbatch(cmd, **kwargs):
        commands.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "987;cluster\n", "")

    monkeypatch.setattr(subprocess, "run", sbatch)
    for _ in range(2):
        assert driver["submit"](cfg, suite, "pilot") == "987"
    assert len(commands) == 1
    assert array in commands[0] and "--gres=gpu:1" in commands[0]
    assert commands[0][-1] == str(Path("jobs/paracloud_exp_fwd_041.sh"))
    assert commands[0][commands[0].index("-J") + 1] == prefix + "pilot"
    with pytest.raises(FileNotFoundError):
        driver["submit"](cfg, suite, "confirmation")
    _records(cfg, suite, "pilot", {"f047_": "C", "f049_": "D", "f050_": "C",
                                  "f051_": "C", "f052_": "C", "f053_": "C",
                                  "f054_": "C", "f055_": "C", "f056_": "C", "f057_": "C", "f058_": "D", "f059_": "D", "f060_": "D"}.get(prefix, "B"))
    assert parallel.collect(cfg, suite, "pilot")
    for _ in range(2):
        assert driver["submit"](cfg, suite, "confirmation") == "987"
    assert len(commands) == 2 and repeat_array in commands[1]
    assert commands[1][commands[1].index("-J") + 1] == prefix + "confirmation"
    for command in commands:
        flags = [arg for arg in command if arg.startswith("--exclude=")]
        expected = set(excluded.split(",")) if excluded else set()
        if cfg["parallel"]["platform"] == "n40":
            expected.update({"g0697", "g0952", "g0956", "g0768"})
        assert len(flags) == int(bool(expected))
        if expected:
            assert set(flags[0].removeprefix("--exclude=").split(",")) == expected


@pytest.mark.parametrize(
    "profile,changes,reason",
    [
        ("041", {"arms": "ABCD"}, "arm set"),
        ("042", {"arms": "ABC"}, "arm set"),
        ("042", {"arms": "ABCDE"}, "arm set"),
        ("042", {"confirmation_seeds": [1]}, "seed"),
        ("042", {"pilot_hours": 9}, "budget"),
        ("042", {"confirmation_hours": 19}, "budget"),
        ("043", {"arms": "ABC"}, "arm set"),
        ("043", {"arms": "ABCDE"}, "arm set"),
        ("043", {"pilot_seed": 1}, "seed"),
        ("043", {"confirmation_seeds": [2]}, "seed"),
        ("043", {"pilot_hours": 9}, "budget"),
        ("043", {"confirmation_hours": 19}, "budget"),
        ("045", {"arms": "ABCDE"}, "arm set"),
        ("045", {"arms": "ABCDEFG"}, "arm set"),
        ("045", {"pilot_seed": 1}, "seed"),
        ("045", {"confirmation_seeds": [2]}, "seed"),
        ("045", {"pilot_hours": 14}, "budget"),
        ("045", {"confirmation_hours": 29}, "budget"),
        ("046", {"arms": "ABCDE"}, "arm set"),
        ("046", {"width_controls": {"B": "F", "D": "E"}}, "width_controls"),
        ("046", {"confirmation_seeds": [2]}, "seed"),
        ("046", {"pilot_hours": 14}, "budget"),
        ("046", {"confirmation_hours": 29}, "budget"),
        ("047", {"arms": "ABCDE"}, "arm set"),
        ("047", {"site_controls": {"single": "D", "random": "B"}}, "site_controls"),
        ("047", {"width_controls": {"B": "E", "D": "F"}}, "mutually exclusive"),
        ("047", {"confirmation_seeds": [2]}, "seed"),
        ("047", {"pilot_hours": 9}, "budget"),
        ("047", {"confirmation_hours": 19}, "budget"),
        ("049", {"arms": "ABCDE"}, "arm set"),
        ("049", {"basis_edge_controls": {"linear_edge": "C", "basis_mse": "B"}},
         "basis_edge_controls"),
        ("049", {"pilot_hours": 9}, "budget"),
        ("050", {"arms": "ABCD"}, "arm set"),
        ("050", {"basis_dose_controls": {"basis_mse": "C", "full_edge": "E"}},
         "basis_dose_controls"),
        ("050", {"pilot_hours": 12}, "budget"),
        ("050", {"confirmation_hours": 24}, "budget"),
        ("051", {"arms": "ABCDE"}, "arm set"),
        ("051", {"cell_weight_controls": {"open": "D", "narrow": "C"}},
         "cell_weight_controls"),
        ("051", {"pilot_hours": 9}, "budget"),
        ("052", {"arms": "ABCDE"}, "arm set"),
        ("052", {"band_weight_controls": {"open": "D", "narrow": "C"}},
         "band_weight_controls"),
        ("052", {"pilot_hours": 9}, "budget"),
        ("053", {"arms": "ABCDE"}, "arm set"),
        ("053", {"region_controls": {"shared": "C", "mean": "B", "attention": "D"}},
         "region_controls"),
        ("053", {"pilot_hours": 9}, "budget"),
        ("054", {"arms": "ABCDE"}, "arm set"),
        ("054", {"region_edge_controls": {"base": "C", "small": "B", "large": "D"}},
         "region_edge_controls"),
        ("054", {"pilot_hours": 9}, "budget"),
    ],
    indirect=["profile"],
)
def test_prepare_checks_the_experiment_specific_scope(profile, tmp_path, changes, reason):
    job = yaml.safe_load(profile.read_text(encoding="utf-8"))
    base = Path(job["base"])
    cfg = yaml.safe_load(base.read_text(encoding="utf-8"))
    if "arms" in changes:
        cfg["arms"] = {a: cfg["arms"].get(a, {}) for a in changes["arms"]}
    else:
        cfg["campaign"].update(changes)
    base.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    job["base_sha256"] = file_sha256(base)
    profile.write_text(yaml.safe_dump(job), encoding="utf-8")
    suite = tmp_path / "suite"
    with pytest.raises(ValueError, match=reason):
        parallel.prepare(profile, suite)
    assert not suite.exists()


@pytest.mark.parametrize("profile", ["045", "046"], indirect=True)
@pytest.mark.parametrize("limit", [9, 0, -1, True, 7.5, "8", None])
def test_six_arm_profile_rejects_unsafe_parallelism(profile, tmp_path, limit):
    job = yaml.safe_load(profile.read_text(encoding="utf-8"))
    job["max_parallel"] = limit
    profile.write_text(yaml.safe_dump(job), encoding="utf-8")
    suite = tmp_path / "suite"
    with pytest.raises(ValueError, match="max_parallel"):
        parallel.prepare(profile, suite)
    assert not suite.exists()


@pytest.mark.parametrize("profile", ["045", "046"], indirect=True)
def test_reduced_capacity_does_not_reduce_task_count_or_gpu_hours(profile, tmp_path):
    job = yaml.safe_load(profile.read_text(encoding="utf-8"))
    job["max_parallel"] = 4
    profile.write_text(yaml.safe_dump(job), encoding="utf-8")
    cfg = parallel.prepare(profile, tmp_path / "suite")
    for phase, total in (("pilot", 6), ("confirmation", 12)):
        assert len(parallel.tasks(cfg, phase)) == total
        assert parallel.array_concurrency(cfg, total) == 4
        assert total * job["minutes_per_task"] == 60 * cfg["campaign"][phase + "_hours"]


def test_accounting_waits_for_all_tasks_and_rejects_failure(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    driver = runpy.run_path(str(root / "jobs/paracloud_submit_exp_fwd_041.py"))
    monkeypatch.setattr(time, "sleep", lambda _: None)
    one = "987_0|COMPLETED|0:0|01:28:42|gpu01\n"
    outputs = iter([one, one + one.replace("_0", "_1"), one.replace("COMPLETED", "FAILED")])
    monkeypatch.setattr(
        subprocess, "run", lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, next(outputs), "")
    )
    driver["wait_for_array"](tmp_path, "pilot", "987", 2)
    with pytest.raises(RuntimeError, match="task failed"):
        driver["wait_for_array"](tmp_path, "pilot", "987", 2)


@pytest.mark.parametrize("change", ["top_k", "weight", "translation", "readout"])
def test_relative_site_controls_are_paired(change):
    from phc2d.workflows.forward.training_studies.band_pair_campaign import (
        campaign_arms, candidate_arms,
    )
    cfg = yaml.safe_load(Path("configs/research/exp_fwd_058_relative_extrema.yaml").read_text())
    assert campaign_arms(cfg) == ("ABCD", "ABCD")
    assert candidate_arms(cfg["campaign"]) == ("C", "D")
    d = cfg["arms"]["D"]
    if change == "top_k":
        d["loss"]["predicted_top_k"] = 1
    elif change == "weight":
        d["loss"]["beta"] = .1
    elif change == "translation":
        d["translation_probability"] = .5
    else:
        d["region_heads"] = 2
    with pytest.raises(ValueError, match="relative extrema"):
        campaign_arms(cfg)


def test_component_controls_reject_duplicate_interventions():
    from phc2d.workflows.forward.training_studies.band_pair_campaign import campaign_arms, candidate_arms

    cfg = yaml.safe_load(Path("configs/research/exp_fwd_059_gap_components.yaml").read_text())
    assert campaign_arms(cfg) == ("ABCD", "ABCD")
    assert candidate_arms(cfg["campaign"]) == ("C", "D")
    cfg["arms"]["D"]["loss"]["component"] = "spacing"
    with pytest.raises(ValueError, match="relative extrema"):
        campaign_arms(cfg)


@pytest.mark.parametrize("arm", ["B", "C", "D"])
def test_shape_controls_freeze_paired_weights(arm):
    from phc2d.workflows.forward.training_studies.band_pair_campaign import campaign_arms, candidate_arms

    cfg = yaml.safe_load(Path("configs/research/exp_fwd_060_shape_weight.yaml").read_text())
    assert campaign_arms(cfg) == ("ABCD", "ABCD")
    assert candidate_arms(cfg["campaign"]) == ("C", "D")
    cfg["arms"][arm]["loss"]["shape_open_weight"] = 3
    with pytest.raises(ValueError, match="relative extrema"):
        campaign_arms(cfg)

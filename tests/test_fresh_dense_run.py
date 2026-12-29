"""Safety and coverage tests for the 154 dense runner, without a solver."""
from pathlib import Path
import subprocess

import numpy as np
import pytest
import yaml
from test_fresh_measurements import panel  # noqa: F401

from phc2d.workflows.inverse.design_diagnostics import fresh_dense_run as run


@pytest.fixture
def cfg():
    return yaml.safe_load(Path("configs/research/exp_inv_154_reference.yaml").read_bytes())


def test_phase_chain_includes_measurements_and_action_files(tmp_path):
    root = tmp_path
    prior = root / "lock.json"
    run.write(prior, {})
    locks = {}
    for phase, files in (("parents", ["parents_cost.json", "cell_0_0.npz"]),
                         ("predict", ["predictions.npz"]), ("children", ["children_cost.json"]),
                         ("decide", ["decisions.npz", "costs.json"])):
        start = root / (phase + "_start.json")
        run.write(start, {"pin": run.digest(prior)})
        for name in files:
            (root / name).write_bytes(b"test")
        for path in [prior, start, *(root / name for name in files)]:
            locks[path.as_posix()] = run.digest(path)
        prior = root / (phase + "_done.json")
        run.write(prior, locks)
    pin = run.digest(prior)
    assert run.stage_locks(root, pin)[prior.as_posix()] == pin
    with pytest.raises(ValueError, match="changed"):
        run.stage_locks(root, "wrong")
    (root / "predictions.npz").write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed"):
        run.stage_locks(root, pin)
    (root / "decide_done.json").write_text("{}")
    with pytest.raises(ValueError, match="incomplete"):
        run.stage_locks(root, run.digest(prior))


@pytest.fixture
def batch(tmp_path, cfg, monkeypatch):
    out, root = tmp_path / "reference", tmp_path / "sparse"
    out.mkdir()
    root.mkdir()
    run.write(out / "bound.json", dict(runner="test", decision="test"))
    pin = run.digest(out / "bound.json")
    cfg["budget"]["max_new"] = 3
    blocks = [[dict(family=0, arm=a, index=a) for a in (0, 1)], [dict(family=0, arm=2, index=2)]]
    ctx = cfg, root, blocks, np.zeros((3, 64, 64), np.uint8), {}
    calls = []

    def fake(cmd, **kwargs):
        assert kwargs["check"] and cmd[:3] == ["timeout", "-k", "10s"]
        assert cmd[3] == "1800s" and cmd[-2:] == ["--k-workers", "4"]
        assert cmd[cmd.index("--frequency") + 1] == "0.76"
        folder = Path(cmd[cmd.index("--output") + 1])
        calls.append(folder.name)
        folder.mkdir()
        (folder / "raw").write_bytes(b"spectrum")

    def inspect(out, root, entry, masks, cfg):
        return dict(hashes={"raw": run.digest(out / run.tag(entry) / "raw")}, converged=False)

    monkeypatch.setattr(run.subprocess, "run", fake)
    monkeypatch.setattr(run, "inspect", inspect)
    return out, pin, ctx, calls


def status(out, pin, ctx):
    return run.audit(out, pin, ctx[2], ctx[0]["budget"])[1]


def test_completion_requires_both_batches_and_exact_raw_spectra(batch):
    out, pin, ctx, calls = batch
    state = status(out, pin, ctx)
    with pytest.raises(ValueError, match="wrong batch"):
        run.start(out, pin, 1, ctx, state)
    run.start(out, pin, 0, ctx, state)
    state = status(out, pin, ctx)
    assert state["verified"] == 2 and not state["complete"]
    with pytest.raises(ValueError, match="wrong batch"):
        run.start(out, pin, 0, ctx, state)
    run.start(out, pin, 1, ctx, state)
    assert calls == ["cell_0_0", "cell_0_1", "cell_0_2"]
    assert status(out, pin, ctx)["complete"]
    with pytest.raises(ValueError, match="changed raw"):
        run.audit(out, pin, ctx[2], ctx[0]["budget"], lambda _: {})
    (out / "cell_0_0/raw").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="changed"):
        status(out, pin, ctx)


def test_pause_prior_outputs_and_budget_block_launch(batch):
    out, pin, ctx, calls = batch
    state = status(out, pin, ctx)
    (ctx[1] / "PAUSE").touch()
    with pytest.raises(ValueError, match="stopped"):
        run.start(out, pin, 0, ctx, state)
    (ctx[1] / "PAUSE").unlink()
    with pytest.raises(ValueError, match="exhausted"):
        run.start(out, pin, 0, ctx, dict(state, seconds=2520 * 60 - 40))
    (out / "cell_0_1.log").touch()
    with pytest.raises(ValueError, match="existing"):
        run.start(out, pin, 0, ctx, state)
    assert not calls and not (out / "start_0.json").exists()


def test_interrupted_batch_is_never_restarted(batch):
    out, pin, ctx, calls = batch
    run.write(out / "start_0.json", dict(pin=pin, spent=0))
    state = status(out, pin, ctx)
    assert not state["complete"]
    with pytest.raises(ValueError, match="already started"):
        run.start(out, pin, 0, ctx, state)
    (out / "start_1.json").touch()
    with pytest.raises(ValueError, match="unexpected records"):
        status(out, pin, ctx)
    assert not calls


def test_timeout_stops_without_second_launch(batch, monkeypatch):
    out, pin, ctx, calls = batch

    def timeout(cmd, **kwargs):
        calls.append(cmd)
        raise subprocess.CalledProcessError(124, cmd)

    monkeypatch.setattr(run.subprocess, "run", timeout)
    with pytest.raises(subprocess.CalledProcessError):
        run.start(out, pin, 0, ctx, status(out, pin, ctx))
    assert len(calls) == 1 and (out / "STOP.json").exists()
    assert not (out / "done_0.json").exists()
    with pytest.raises(ValueError, match="stopped"):
        status(out, pin, ctx)


def test_all_four_phases_bind_and_sixteen_synthetic_batches(panel, cfg, monkeypatch):
    from hashlib import sha256

    from phc2d.workflows.inverse.design_diagnostics import fresh_measurements as meter
    from phc2d.workflows.inverse.design_diagnostics.fresh_comparisons import conditions
    from phc2d.workflows.inverse.design_diagnostics import fresh_results as final

    root, pin = panel
    out = root / "dense"
    out.mkdir()
    run.write(out / "lock.json", {})
    monkeypatch.setattr(run, "REFERENCE", run.digest(out / "lock.json"))
    base, roster, masks, prior = meter.inputs({})
    base.update(fits=["original", "refit"], methods=["forward", "siamese", "response"],
                primary=["original", "original/siamese/adaptive68"], secondary=["broad", "original"])
    for row in roster:
        row["sha256"] = [sha256(x.tobytes()).hexdigest()
                         for x in masks[row["first"]:row["first"] + row["count"]]]
    blocks = run.schedule(roster, cfg)
    monkeypatch.setattr(run, "plan", lambda _: (cfg, root, blocks, masks, prior["solve_k"], base))
    monkeypatch.setattr(meter, "scores", lambda *_: {key: np.zeros((32, 3, 2)) for key, _ in conditions(base)})
    run.prepare(out)
    runner = run.digest(out / "runner.json")
    with pytest.raises(FileNotFoundError):
        run.bind(out, runner, pin)
    for stage in ("parents", "predict", "children", "decide"):
        meter.run(stage, root, pin)
        pin = run.digest(root / (stage + "_done.json"))
    with pytest.raises(ValueError, match="changed"):
        run.bind(out, runner, "wrong")
    run.bind(out, runner, pin)
    bound = run.digest(out / "bound.json")
    context, _, state = run.reconcile(out, bound, True)

    def synthetic_solve(folder, entry, mask, seconds, cfg):
        dest = folder / run.tag(entry)
        dest.mkdir()
        (dest / "raw").write_bytes(mask.tobytes())

    def synthetic_reference(folder, mask, k, observed, cfg):
        assert np.array_equal(np.frombuffer((folder / "raw").read_bytes(), np.uint8), mask.ravel())
        assert len(k) == len(observed)
        return dict(checked=len(k), hashes={"raw": run.digest(folder / "raw")}, edges=[.75, .81],
                    error=.0001, converged=folder.name != "cell_0_4", points=2150, max_difference=0.)

    monkeypatch.setattr(run, "solve", synthetic_solve)
    monkeypatch.setattr(run, "reference", synthetic_reference)
    for number in range(16):
        assert not state["complete"]
        run.start(out, bound, number, context, state)
        _, state = run.audit(out, bound, blocks, cfg["budget"])
    _, rows, state = run.reconcile(out, bound, True)
    assert state["complete"] and len(rows) == 156
    assert sum(row["output"]["checked"] for row in rows) == 4480 + 992
    cfg["comparisons"] = str(out)
    run.write(out / "protocol.json", dict(bootstrap=dict(seed=1, draws=100)))
    run.write(out / "analysis_lock.json", {(out / "runner.json").as_posix(): runner})
    monkeypatch.setattr(final, "settings", lambda _: (root, base, roster, masks, prior))
    final.finalize(out, run.digest(out / "analysis_lock.json"), bound)
    report = run.read(out / "analysis/metrics.json")
    assert report["primary"]["complete"] == 32
    assert report["secondary"]["complete"] == 31
    assert report["dense_reference"]["observations_checked"] == 5472
    assert report["sparse_collection"]["children"]["controls"]["points"] == 32
    assert len((out / "analysis/history.csv").read_text().splitlines()) == 3777
    run.verify(run.read(out / "analysis/results.json")["hashes"])
    with pytest.raises(FileExistsError):
        final.finalize(out, run.digest(out / "analysis_lock.json"), bound)
    (root / "cell_31_4.npz").write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed"):
        run.reconcile(out, bound, False)

"""Test sparse-only decisions with synthetic observations. Never start MPB."""
import csv

import numpy as np
import pytest
import yaml

from phc2d.workflows.inverse.design_diagnostics import proposal_decisions as dec
from phc2d.workflows.inverse.design_diagnostics.proposal_measurements import measure


def test_tie_priority_and_only_two_sites():
    parent = np.broadcast_to([.7, .9], (2, 52, 2))
    sites = np.array([[2, 7], [3, 0]])
    add = np.array([True, False])
    targets = np.array([[.76, .80], [.76, .80]])
    obs = {(i, d, sites[i, d]): np.tile([.65, .9], (8, 1)) for i, d in np.ndindex(2, 2)}
    actions, values = dec.rank(parent, targets, add, sites, obs)
    np.testing.assert_array_equal(actions, [[3, 0], [19, 0]])
    np.testing.assert_allclose(values[:, 0], [[.06, .11, .11]]*2)
    obs[0, 0, 2][4, 0] = .72
    assert dec.rank(parent, targets, add, sites, obs)[0][0, 0] == 26
    obs[0, 0, 2][6, 1] = np.nan
    with pytest.raises(ValueError, match="sparse"):
        dec.rank(parent, targets, add, sites, obs)


@pytest.fixture
def replay(tmp_path, monkeypatch):
    meter = tmp_path / "measurements"
    meter.mkdir()
    cells = np.zeros((1, 5, 8, 8), np.uint8)
    cells[0, :, :4] = 1
    banks = np.zeros((1, 2, 3, 8, 8), np.uint8)
    for d, s in np.ndindex(2, 3):
        banks[0, d, s] = cells[0, 0]
        banks[0, d, s, 4-d, s] = 1-d
    cells[0, 1:] = banks[0, :, 1::-1].reshape(4, 8, 8)
    common = dict(ids=np.array([5]), sizes=np.ones(1), points=np.arange(8)[None])
    old = dict(**common, add=np.array([True]), cells=cells, parent=np.tile([.75, .875], (1, 52, 1)),
               children=np.tile(np.float32([.6875, .875]), (1, 4, 8, 1)),
               k=np.arange(16).reshape(1, 8, 2), targets=np.array([[.76, .80]]))
    new = dict(**common, banks=banks, broad=np.array([[0, 0]]), thin=np.array([[1, 1]]),
               average=np.array([[0, 2]]), random=np.array([[2, 2]]), worst_seed=np.array([[2, 1]]))
    cfg = dict(source=str(tmp_path), observations=str(tmp_path / "old.npz"), order_seed=82,
               controls=[[0, d, s] for d, s in np.ndindex(2, 2)], solver=dict(max_difference=5e-6),
               budget=dict(new_points=16, control_points=32, minutes=1))
    history = tmp_path / "history.csv"
    with history.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["family", "target", "original_add", "broad", "thin"] +
                        [f"margin_{i}" for i in range(5)])
        for t in old["targets"][0]:
            writer.writerow([5, float(t), 1, 2, 1, float(t-.75)] + [float(min(t-.6875, .875-t))]*4)
    dec.save(tmp_path / "old.npz", **old)
    dec.save(tmp_path / "proposals.npz", **new)
    tasks, selected = dec.schedule(old, new, cfg)
    dec.save(meter / "design.npz", tasks=tasks, selected=selected)
    (meter / "config.resolved.yaml").write_text(yaml.safe_dump(cfg))
    lock = meter / "lock.json"
    dec.write(lock, {p.as_posix(): dec.digest(p) for p in meter.iterdir()})
    monkeypatch.setattr(dec, "METER", dec.digest(lock))
    monkeypatch.setattr(dec, "HISTORY", dec.digest(history))
    dec.run(meter)
    pin = dec.digest(tmp_path / "decision_lock.json")

    def sample(mask, k):
        y = np.zeros((8, 10))
        y[:, 7:] = [.6875, .875, 1.]
        if np.array_equal(mask, banks[0, 0, 2]):
            y[:, 7:] = [.65, .9, 1.]
        else:
            y[:, 7] += 1e-6
        return y, .25, {}

    dec.write(meter / "started.json", dict(pin=dec.METER))
    raw = measure(meter, old, new, cfg, tasks, sample)
    raw.update(dec.read(lock))
    for name in ("lock.json", "started.json", "costs.json"):
        path = meter / name
        raw[path.as_posix()] = dec.digest(path)
    dec.write(meter / "done.json", raw)
    return meter, pin


def test_chain_and_reuse_cached_controls(replay):
    meter, pin = replay
    dec.run(meter, pin)
    result = dec.load(meter.parent / "decisions.npz")
    np.testing.assert_array_equal(result["action/worst_seed"], [[3, 3]])
    np.testing.assert_array_equal(result["action/broad"], [[1, 1]])
    np.testing.assert_array_equal(result["observations"][0, :, 0], [.6875]*8)
    summary = dec.read(meter.parent / "sparse.json")
    assert summary["physical_comparison"] is None and summary["requests"] == 2


def test_damaged_output_and_pause(replay):
    meter, pin = replay
    (meter / "raw_0_0_2.npz").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="changed"):
        dec.run(meter, pin)
    (meter / "STOP.json").touch()
    with pytest.raises(ValueError, match="paused"):
        dec.run(meter, pin)
    assert not (meter.parent / "decisions.npz").exists()

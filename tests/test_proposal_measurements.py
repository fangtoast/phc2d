"""Exercise the 155 measurement path using tiny synthetic masks and no solver."""
from contextlib import nullcontext
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from phc2d.workflows.inverse.design_diagnostics import proposal_measurements as m


@pytest.fixture
def panel():
    banks = np.zeros((2, 2, 3, 6, 6), np.uint8)
    cells = np.zeros((2, 5, 6, 6), np.uint8)
    cells[:, 0, :3] = 1
    cells[1, 0, 0] = 0
    for i, d, s in np.ndindex(2, 2, 3):
        banks[i, d, s] = cells[i, 0]
        banks[i, d, s, 4 - 3*d, s] = 1 - d
    cells[0, 1:] = banks[0, :, 1::-1].reshape(4, 6, 6)
    cells[1, 1:] = banks[1, ::-1, 1::-1].reshape(4, 6, 6)
    common = dict(ids=np.arange(2), sizes=np.ones(2), points=np.arange(16).reshape(2, 8))
    old = dict(**common, k=np.arange(32).reshape(2, 8, 2), cells=cells, add=np.array([True, False]),
               children=np.broadcast_to([.72, .83], (2, 4, 8, 2)))
    new = dict(**common, banks=banks, broad=np.zeros((2, 2), int), thin=np.ones((2, 2), int),
               average=np.array([[0, 2], [1, 2]]), worst_seed=np.array([[2, 1], [0, 0]]),
               random=np.full((2, 2), 2))
    cfg = dict(controls=[[0, 0, 0], [0, 0, 1], [1, 1, 0], [1, 1, 1]], order_seed=42,
               solver=dict(max_difference=5e-6), budget=dict(new_points=32, control_points=32, minutes=1))
    return old, new, cfg


def test_direction_mapping_and_union(panel):
    tasks, selected = m.schedule(*panel)
    assert len(selected) == 12
    assert tasks[:4].tolist() == panel[2]["controls"]
    assert sorted(map(tuple, tasks[4:])) == [(i, d, 2) for i, d in np.ndindex(2, 2)]
    panel[0]["add"][1] = True
    with pytest.raises(AssertionError):
        m.schedule(*panel)


def test_reject_repeated_mask_and_changed_budget(panel):
    old, new, cfg = panel
    cfg["budget"]["new_points"] = 24
    with pytest.raises(ValueError, match="budget"):
        m.schedule(*panel)
    new["banks"][0, 1, 2] = old["cells"][0, 3]
    with pytest.raises(ValueError, match="duplicate"):
        m.schedule(*panel)


@pytest.mark.parametrize("offset", [0., 1e-5])
def test_run_and_fail_closed(tmp_path, monkeypatch, panel, offset):
    old, new, cfg = panel
    monkeypatch.setattr(m, "sys", SimpleNamespace(platform="linux", prefix="meep_env"))
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        monkeypatch.setenv(name, "1")
    monkeypatch.setattr(m, "ProcessPoolExecutor", lambda **kw: nullcontext())

    def solve(pool, mask, k, solver):
        y = np.zeros((len(k), 10))
        y[:, 7:] = [.72, .83, .9]
        return y + offset, 1., {}

    monkeypatch.setattr(m, "solve", solve)
    tasks, selected = m.schedule(*panel)
    m.save(tmp_path / "design.npz", tasks=tasks, selected=selected)
    m.save(tmp_path / "proposals.npz", **new)
    m.save(tmp_path / "old.npz", **old)
    cfg.update(source=str(tmp_path), observations=str(tmp_path / "old.npz"))
    (tmp_path / "config.resolved.yaml").write_text(yaml.safe_dump(cfg))
    lock = tmp_path / "lock.json"
    m.write(lock, {p.as_posix(): m.digest(p) for p in tmp_path.iterdir()})
    pin = m.digest(lock)
    with pytest.raises(ValueError, match="changed"):
        m.run(tmp_path, "wrong")
    if offset:
        with pytest.raises(ValueError, match="control point"):
            m.run(tmp_path, pin)
        assert (tmp_path / "STOP.json").exists() and len(list(tmp_path.glob("raw*"))) == 1
        assert not (tmp_path / "done.json").exists()
    else:
        m.run(tmp_path, pin)
        m.verify(m.read(tmp_path / "done.json"))
        assert m.read(tmp_path / "costs.json")["points"] == 64
        for i, d, s in tasks:
            raw = m.load(tmp_path / f"raw_{i}_{d}_{s}.npz")
            np.testing.assert_array_equal(raw["mask"], new["banks"][i, d, s])
            np.testing.assert_array_equal(raw["k"], old["k"][i])
    with pytest.raises(ValueError, match="existing"):
        m.run(tmp_path, pin)

"""Run the full local measurement sequence without MPB, GPU or new labels."""
from concurrent.futures import Future
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics import fresh_measurements as meter


class InlinePool:
    def __init__(self, **kwargs):
        assert kwargs["max_workers"] == 4

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def submit(self, fn, *args):
        job = Future()
        job.set_result(fn(*args))
        return job


def fake_part(mask, query, resolution):
    bands = np.broadcast_to(np.arange(10, dtype=np.float32) / 10, (len(query), 10))
    return bands, .01, dict(grid_sha256=meter.sha256(mask.tobytes()).hexdigest(),
                             resolution=resolution, mesh_size=3, polarization="TE", num_bands=10,
                             band_guard_count=4, epsilon_material=8.9, epsilon_air=1.,
                             eigensolver_tolerance=1e-7)


class Sequence:
    def __init__(self, start):
        self.start = start

    def query(self, name, observe):
        base = np.arange(44)
        observe(base)
        extra = np.arange(self.start, self.start + 24)
        for chunk in np.split(extra, 3):
            observe(chunk)
        return np.r_[base, extra], None, None


@pytest.fixture
def panel(tmp_path, monkeypatch):
    monkeypatch.setattr(meter, "sys", SimpleNamespace(platform="linux", prefix="/env/meep_env"))
    monkeypatch.setattr(meter, "ProcessPoolExecutor", InlinePool)
    monkeypatch.setattr(meter, "solve_part", fake_part)
    k = np.random.default_rng(154).uniform(-.5, .5, (140, 2))
    prior = dict(k=k.astype(np.float32), solve_k=k, history=None,
                 blind=np.r_[:44, 92:116], fixed=np.r_[:44, 116:140])
    roster = []
    first = 0
    for i in range(32):
        count = 3 if i in (16, 22) else 5
        roster.append(dict(first=first, count=count, add=bool(i % 2)))
        first += count
    cells = np.zeros((first, 64, 64), np.uint8)
    cells[np.arange(first), np.arange(first) // 64, np.arange(first) % 64] = 1
    base = dict(arms=["adaptive", "kernel", "blind", "fixed"], prefixes=[52, 68],
                queries=dict(parent=52, children=8, anchors=4), targets={8: [.76, .8]},
                development=str(tmp_path))
    monkeypatch.setattr(meter, "inputs", lambda cfg: (base, roster, cells, prior))
    monkeypatch.setattr(meter, "samplers", lambda *_: (Sequence(44), Sequence(68),
                                                       prior["blind"], prior["fixed"]))
    monkeypatch.setattr(meter, "scores", lambda *_: {str(i): np.zeros((32, 3, 2)) for i in range(48)})
    meter.write(tmp_path / "network.json", {})
    config = tmp_path / "config.resolved.yaml"
    config.write_bytes(Path("configs/research/exp_inv_154_measurements.yaml").read_bytes())
    design = tmp_path / "design.npz"
    meter.save(design, order=np.arange(31, -1, -1), control_ids=np.tile(np.arange(8), (4, 1)),
               clean=np.ones(156, bool), control_masks=cells[:8].reshape(4, 2, 64, 64),
               control_values=np.broadcast_to([.7, .8], (4, 2, 8, 2)))
    lock = tmp_path / "lock.json"
    meter.write(lock, {p.as_posix(): meter.digest(p) for p in (config, design)})
    return tmp_path, meter.digest(lock)


def test_four_stage_chain_and_fallback(panel):
    root, pin = panel
    with pytest.raises(ValueError, match="digest"):
        meter.run("parents", root, "wrong")
    with pytest.raises(FileNotFoundError):
        meter.run("children", root, pin)
    for stage in ("parents", "predict", "children", "decide"):
        meter.run(stage, root, pin)
        with pytest.raises(FileExistsError):
            meter.run(stage, root, pin)
        done = root / (stage + "_done.json")
        meter.verify(meter.read(done))
        pin = meter.digest(done)
    for name, total in (("parents", 4480), ("children", 992)):
        cost = meter.read(root / (name + "_cost.json"))
        assert cost["new_points"] == total
        assert sum(r["points"] for r in cost["records"].values()) == total + 32
    assert not (root / "cell_16_3.npz").exists()
    assert meter.load(root / "predictions.npz")["child_ids"].shape == (32, 8)
    assert len(meter.load(root / "decisions.npz")) == 20
    assert meter.read(root / "costs.json")["all_four"]["shared"] == 30 * 84 + 2 * 68


def test_tampered_parent_prevents_predictions(panel):
    root, pin = panel
    meter.run("parents", root, pin)
    (root / "cell_0_0.npz").write_bytes(b"lost")
    with pytest.raises(ValueError, match="changed"):
        meter.run("predict", root, meter.digest(root / "parents_done.json"))
    assert not (root / "predict_start.json").exists()


def test_control_discrepancy_stops_before_fresh_data(panel, monkeypatch):
    root, pin = panel

    def bad(*args):
        y, cpu, meta = fake_part(*args)
        return y + 1e-5, cpu, meta

    monkeypatch.setattr(meter, "solve_part", bad)
    with pytest.raises(ValueError, match="control point"):
        meter.run("parents", root, pin)
    assert (root / "control_parents_0.npz").exists() and not list(root.glob("cell_*"))
    with pytest.raises(ValueError, match="stopped"):
        meter.run("parents", root, pin)


def test_reject_wrong_solver_and_repeated_points(panel):
    with pytest.raises(ValueError, match="invalid physical"):
        meter.solve(InlinePool(max_workers=4), np.zeros((64, 64)), np.zeros((2, 2)),
                    dict(resolution=64, workers=4))
    with pytest.raises(ValueError, match="repeated"):
        meter.collect(panel[0] / "invalid.npz", None, np.zeros((3, 2)), None,
                      points=[0, 0], limit=8)

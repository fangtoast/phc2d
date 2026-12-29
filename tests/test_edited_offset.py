"""Three-scenario decision rules and a solver-free two-stage integration test."""
from dataclasses import asdict
from pathlib import Path
import sys

import numpy as np
import pytest
import yaml

from phc2d.workflows.inverse.design_diagnostics import edited_offset as testee


def test_positive_overlap_does_not_imply_target_coverage():
    left = testee.scenario(.762, .782, .0001, True, .76)
    middle = testee.scenario(.751, .77, .0001, True, .76)
    right = testee.scenario(.73, .763, .0002, True, .76)
    result = testee.common([left, middle, right])
    assert result["status"] == "miss" and result["overlap"] == "positive"
    assert result["width"] == pytest.approx(.001)
    assert result["tight"] == pytest.approx(.0007)
    assert result["worst"] == pytest.approx(-.002)
    right = testee.scenario(.73, .7621, .0002, True, .76)
    assert testee.common([left, middle, right])["overlap"] == "unresolved"
    right = testee.scenario(.73, .761, .0002, True, .76)
    assert testee.common([left, middle, right])["overlap"] == "absent"


def test_missing_convergence_and_exact_boundary():
    unresolved = testee.scenario(.75, .79, .0001, False, .76)
    assert testee.common([unresolved]*3)["overlap"] == "unresolved"
    assert testee.common([unresolved]*3)["status"] == "unresolved"
    assert testee.scenario(.5, .875, .125, True, .75)["status"] == "unresolved"
    with pytest.raises(ValueError):
        testee.scenario(.5, .875, -1, True, .75)


def test_saved_path_matches_fresh_stages(tmp_path, monkeypatch):
    cfg = yaml.safe_load((Path(__file__).resolve().parents[1] /
                          "configs/research/exp_inv_153_edited_offset.yaml").read_bytes())
    out = tmp_path / "test"
    out.mkdir()
    masks = np.zeros((2, 512, 512), dtype=np.uint8)
    masks[1, :16] = 1
    nominal = testee.scenario(.75, .78, .0002, True, .76)
    testee.write(out / "preflight.json", dict(nominal=nominal, controls=28))
    np.save(out / "masks.npy", masks)
    (out / "config.resolved.yaml").write_text(yaml.safe_dump(cfg))
    testee.write(out / "lock.json", {})
    pin = testee.digest(out / "lock.json")
    monkeypatch.setattr(testee, "inputs", lambda cfg: (masks, nominal))
    monkeypatch.setattr(sys, "prefix", "meep_env")
    monkeypatch.setattr(sys, "platform", "linux")

    def fake(mask, query, path, *, resolution, stage, k_workers):
        solver = testee.grid.solver_config(resolution, epsilon_material=8.9)
        assert solver.mesh_size == 16 and 1 <= k_workers <= 4
        info = dict(stage=stage, solver=asdict(solver), k_points=query.tolist(),
                    mask_sha256=testee.sha256(mask.tobytes()).hexdigest())
        (path / "shards").mkdir(parents=True)
        y = np.tile(np.linspace(.05, .65, 10, dtype=np.float32), (len(query), 1))
        y[:, 7:] = [.74, .79, .84]
        if resolution != 256:
            info["k_block_lengths"] = [1, 1]
            for i, row in enumerate(y):
                np.save(path / "shards" / f"k_{i:04d}.npy", row[None])
        testee.write(path / "identity.json", info)
        return y, {}

    monkeypatch.setattr(testee.grid, "solve_mask_stage", fake)
    with pytest.raises(ValueError, match="lock"):
        testee.measure(out, 0, "wrong")
    with pytest.raises(FileNotFoundError):
        testee.measure(out, 1, pin)
    testee.measure(out, 0, pin)
    assert not (out / "results.json").exists()
    with pytest.raises(ValueError, match="overwrite"):
        testee.measure(out, 0, pin)
    testee.measure(out, 1, pin)
    assert testee.read(out / "results.json")["criteria"]["status"] == "hit"
    assert testee.grid.solver_config(256).mesh_size == 3

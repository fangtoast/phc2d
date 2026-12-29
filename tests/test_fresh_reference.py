"""Offline coverage and convergence checks. No MPB or prospective outcomes."""
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pytest
import yaml

from phc2d.replay import generated_masks
from phc2d.workflows.inverse.design_diagnostics.fresh_reference import reference, schedule


@pytest.fixture
def cfg():
    return yaml.safe_load(Path("configs/research/exp_inv_154_reference.yaml").read_bytes())


def test_fixed_batches_keep_every_action_and_both_unpaired_families(cfg):
    roster = []
    start = 0
    for i in range(32):
        n = 3 if i in (16, 22) else 5
        roster.append(dict(count=n, first=start, sha256=[str(start + j) for j in range(n)]))
        start += n
    blocks = schedule(roster, cfg)
    assert blocks == schedule(roster, cfg) and len(blocks) == 16
    assert sorted(e["index"] for block in blocks for e in block) == list(range(156))
    assert all(len({e["family"] for e in block}) == 2 for block in blocks)
    roster[1]["sha256"][0] = "0"
    with pytest.raises(ValueError, match="duplicate"):
        schedule(roster, cfg)
    roster[16]["count"] = 5
    with pytest.raises(ValueError, match="coverage"):
        schedule(roster, cfg)


@pytest.fixture
def synthetic(tmp_path, monkeypatch, cfg):
    mask = np.zeros((64, 64), np.uint8)
    mask[20:40] = 1

    def fake_stage(mask, points, output, *, resolution, stage, **kwargs):
        y = np.tile(np.arange(10, dtype=np.float32) * .1, (len(points), 1))
        if resolution != 128:
            if resolution == 192:
                y[0, 7] += .002
            (output / "shards").mkdir(parents=True)
            identity = dict(k_points=points.tolist(), mask_sha256=sha256(mask.tobytes()).hexdigest(),
                            solver=asdict(generated_masks.solver_config(resolution)))
            (output / "identity.json").write_text(json.dumps(identity))
            np.save(output / "shards/candidate.npy", y)
        return y, {}

    monkeypatch.setattr(generated_masks, "solve_mask_stage", fake_stage)
    generated_masks.refine_mask(mask, tmp_path, **cfg["solver"])
    with np.load(tmp_path / "refined_spectrum.npz") as data:
        _, ix = np.unique(data["k_points"], axis=0, return_index=True)
        return tmp_path, mask, data["k_points"][ix[:140]], data["bands"][ix[:140], 7:9]


def test_retain_unconverged_and_check_last_parent_observation(synthetic, cfg):
    root, mask, k, observed = synthetic
    rec = reference(root, mask, k, observed, cfg)
    assert rec["checked"] == 140 and rec["max_difference"] == 0
    assert rec["resolution"] == pytest.approx(.002, abs=1e-7)
    assert not rec["converged"] and rec["sampling"] == 0
    assert reference(root, mask, k[:8], observed[:8], cfg)["checked"] == 8
    observed[-1, 1] += .00001
    with pytest.raises(ValueError, match="discrepancy"):
        reference(root, mask, k, observed, cfg)


def test_numerical_gate_and_resolution_shard_checked_independently(synthetic, cfg):
    root, mask, k, observed = synthetic
    path = root / "refinement.json"
    report = json.loads(path.read_bytes())
    report["numerical_gate"] = True
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="convergence"):
        reference(root, mask, k, observed, cfg)
    report["numerical_gate"] = False
    path.write_text(json.dumps(report))
    path = root / "resolution_160/shards/candidate.npy"
    data = np.load(path)
    data[1, 8] += .01
    np.save(path, data)
    with pytest.raises(ValueError, match="convergence"):
        reference(root, mask, k, observed, cfg)


def test_wrong_grid_or_duplicate_sparse_queries_fail(synthetic, cfg):
    root, mask, k, observed = synthetic
    k[-1] = k[0]
    with pytest.raises(ValueError, match="coordinates"):
        reference(root, mask, k, observed, cfg)
    path = root / "refined_spectrum.npz"
    with np.load(path) as z:
        raw = dict(z)
    raw["k_points"][-1] += .001
    np.savez(path, **raw)
    with pytest.raises(AssertionError):
        reference(root, mask, k[:8], observed[:8], cfg)

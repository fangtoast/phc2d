import json
import hashlib
from types import SimpleNamespace

import numpy as np
import pytest

from phc2d.workflows.inverse.active_learning.refinement_batch import run


def test_pack_executes_every_candidate_and_reports_failure(tmp_path, monkeypatch):
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    mask = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    digest = hashlib.sha256(mask.tobytes()).hexdigest()
    for i in range(5):
        np.save(inputs / f"candidate_{i:04d}.npy", mask)
    (inputs / "manifest.json").write_text(json.dumps({"lower_band": 7,
        "candidates": [{"index": i, "mask_sha256": digest} for i in range(5)]}))
    commands = []

    def fake(command, **kwargs):
        commands.append(command)
        return SimpleNamespace(returncode=1 if "candidate_0003.npy" in command[6] else 0)

    monkeypatch.setattr("phc2d.workflows.inverse.active_learning.refinement_batch.subprocess.run", fake)
    result = run(inputs, tmp_path / "out", start=1, stop=5, workers=2, lower_band=7, frequency=.57)
    assert len(commands) == 4
    assert [r["index"] for r in result["candidates"]] == [1, 2, 3, 4]
    assert result["candidates"][2]["status"] == "failed"
    assert (tmp_path / "out/pack_0001_0005.json").is_file()
    with pytest.raises(ValueError):
        run(inputs, tmp_path / "invalid", start=0, stop=6, workers=1, lower_band=7, frequency=.57)

"""Check budget reservations and watchdog behavior for the demo.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
import yaml

from phc2d.workflows.inverse.diffusion_pilot.pipeline import ALLOWED_STAGES, _stage_outputs_valid, run_pipeline


def test_research_config_has_registered_stages_and_resource_limits():
    path = Path(__file__).resolve().parents[1] / "configs/research/generative_inverse/demo_pipeline.yaml"
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert config["budget"] == {"cpu_core_hours": 64, "gpu_hours": 4}
    assert all(stage["action"] in ALLOWED_STAGES for stage in config["stages"])
    assert all(stage["outputs"] and stage["timeout_seconds"] > 0 for stage in config["stages"])


def test_solver_failure_is_terminal_evidence_not_missing_output(tmp_path):
    (tmp_path / "identity.json").write_text(json.dumps({"count": 2}), encoding="utf-8")
    path = tmp_path / "scores.json"
    path.write_text(json.dumps([{"sample_id": "a", "status": "computed", "gap": {}},
                                {"sample_id": "b", "status": "solver_execution_failed"}]), encoding="utf-8")
    assert _stage_outputs_valid("coarse", [path])
    path.write_text(json.dumps([{"sample_id": "a", "status": "computed", "gap": {}}]), encoding="utf-8")
    assert not _stage_outputs_valid("coarse", [path])


@pytest.mark.skipif(os.name != "posix", reason="budget enforcement requires POSIX")
def test_budget_exhaustion_prevents_stage_dispatch(tmp_path):
    config = {"run_directory": str(tmp_path / "run"), "budget": {"cpu_core_hours": 0.0005, "gpu_hours": 0},
              "stages": [{"id": "random", "action": "random", "args": ["--output", str(tmp_path / "out")],
                          "outputs": [str(tmp_path / "out" / "random_candidates.npz")],
                          "cpu_slots": 1, "timeout_seconds": 10}]}
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    result = run_pipeline(path)
    assert result["status"] == "budget_exhausted"
    assert not (tmp_path / "out").exists()
    assert run_pipeline(path)["status"] == "budget_exhausted"


@pytest.mark.skipif(os.name != "posix", reason="watchdog uses process groups")
def test_watchdog_kills_timed_out_child(tmp_path):
    receipt = tmp_path / "receipt.json"
    subprocess.run([sys.executable, "-m", "phc2d.hpc.process_timeout", "--timeout", "0.1",
                    "--receipt", str(receipt), "--", sys.executable, "-c", "import time; time.sleep(10)"], check=True)
    value = json.loads(receipt.read_text(encoding="utf-8"))
    assert value["exit_code"] < 0
    assert value["elapsed_seconds"] < 5


@pytest.mark.skipif(os.name != "posix", reason="budget enforcement requires POSIX")
def test_geometry_stage_completes_once_and_resumes_without_rewriting(tmp_path):
    geometry = tmp_path / "geometry.npz"
    config = {"run_directory": str(tmp_path / "run"), "budget": {"cpu_core_hours": 0.1, "gpu_hours": 0},
              "stages": [{"id": "geometry", "action": "geometry", "args": ["--output", str(geometry),
                          "--bases-per-family", "10", "--views-per-base", "1"],
                          "outputs": [str(geometry)], "cpu_slots": 1, "timeout_seconds": 60}]}
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    result = run_pipeline(path)
    assert result["status"] == "complete"
    before = geometry.stat().st_mtime_ns
    resumed = run_pipeline(path)
    assert resumed["status"] == "complete"
    assert geometry.stat().st_mtime_ns == before


@pytest.mark.skipif(os.name != "posix", reason="budget enforcement requires POSIX")
def test_partial_stage_does_not_mark_completed(tmp_path):
    config = {"run_directory": str(tmp_path / "run"), "budget": {"cpu_core_hours": 0.1, "gpu_hours": 0},
              "stages": [{"id": "broken", "action": "sample", "args": ["--checkpoint", str(tmp_path / "missing.pt"),
                          "--output", str(tmp_path / "samples.npz")], "outputs": [str(tmp_path / "samples.npz")],
                          "cpu_slots": 1, "timeout_seconds": 60}]}
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    result = run_pipeline(path)
    assert result["status"] == "partial"
    assert result["last_failure"]["stage"] == "broken"
    assert not result["completed"]

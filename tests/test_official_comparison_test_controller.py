"""GPU capacity accounting for incremental EXP-FWD-031 tests.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from types import SimpleNamespace

import hashlib

from jobs.paracloud_official_comparison_test_controller import gpu_jobs, snapshot_submission


def test_submission_freezes_worker_source_and_revision(tmp_path):
    worker, source = tmp_path / "worker.sh", tmp_path / "evaluator.py"
    worker.write_bytes(b"worker")
    source.write_bytes(b"evaluate")
    (tmp_path / "DEPLOYED_GIT_COMMIT").write_text("a" * 40)
    claim = tmp_path / "claim"
    claim.mkdir()
    record = snapshot_submission(claim, worker, source, tmp_path)
    source.write_bytes(b"edited after submission")
    worker.write_bytes(b"new deployment")
    assert record["deployment_commit"] == "a" * 40
    for name, frozen in (("worker", claim / "worker.sh"), ("source", claim / "evaluator.py")):
        assert record[name] == str(frozen.resolve())
        assert hashlib.sha256(frozen.read_bytes()).hexdigest() == record[name + "_sha256"]
    assert (claim / "evaluator.py").read_bytes() == b"evaluate"
    assert (claim / "worker.sh").read_bytes() == b"worker"
    fresh = tmp_path / "new"
    fresh.mkdir()
    assert "source" not in snapshot_submission(fresh, worker, None, tmp_path)


def test_gpu_jobs_counts_running_and_pending_allocations(monkeypatch):
    monkeypatch.setenv("USER", "test-user")

    def fake_run(command, **kwargs):
        assert command[:3] == ["squeue", "-u", "test-user"]
        return SimpleNamespace(stdout="gpu:1\ngres/gpu:1\nN/A\ngpu:1\n")

    monkeypatch.setattr("subprocess.run", fake_run)
    assert gpu_jobs() == 3

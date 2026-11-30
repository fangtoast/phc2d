"""Exercise concurrent claims and failure isolation for shared refinements.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import concurrent.futures
import json
import multiprocessing
import threading
import time

import pytest

from phc2d.workflows.inverse.active_learning import refinement_queue as queue


def inputs_at(path, count=20):
    path.mkdir()
    (path / "manifest.json").write_text(json.dumps({"lower_band": 3,
        "candidates": [{"index": i} for i in range(count)]}))
    return path


def test_concurrent_allocations_claim_each_candidate_once(tmp_path, monkeypatch):
    inputs = inputs_at(tmp_path / "inputs")
    shared = tmp_path / "queue"
    queue.initialize(inputs, shared, lower_band=3, frequency=.46)
    seen = []
    lock = threading.Lock()

    def fake_run(_inputs, _output, *, start, stop, workers, lower_band, frequency):
        assert stop == start + 1 and workers == 1 and lower_band == 3 and frequency == .46
        with lock:
            seen.append(start)
        time.sleep(.005)
        return {"candidates": [{"index": start, "status": "completed", "exit_code": 0}]}

    monkeypatch.setattr(queue, "run_pack", fake_run)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(lambda _: queue.work(inputs, shared, workers=3), range(3)))
    assert sorted(seen) == list(range(20))
    assert queue.status(inputs, shared) == {"count": 20, "unclaimed": 0,
        "claimed_without_outcome": 0, "completed": 20, "failed": 0}
    assert queue.work(inputs, shared, workers=1)["claimed_by_worker"] == 0


def test_interrupted_claim_is_not_retried_and_identity_is_frozen(tmp_path, monkeypatch):
    inputs = inputs_at(tmp_path / "inputs", count=2)
    shared = tmp_path / "queue"
    queue.initialize(inputs, shared, lower_band=3, frequency=.46)
    (shared / "claims/candidate_0000").mkdir()
    monkeypatch.setattr(queue, "run_pack", lambda *a, **k: {
        "candidates": [{"index": 1, "status": "failed", "exit_code": 1}]})
    result = queue.work(inputs, shared, workers=1)
    assert result["claimed_without_outcome"] == 1 and result["failed"] == 1
    assert queue.work(inputs, shared, workers=1)["claimed_by_worker"] == 0
    (inputs / "manifest.json").write_text('{}')
    with pytest.raises(ValueError, match="identity mismatch"):
        queue.status(inputs, shared)


@pytest.mark.skipif("fork" not in multiprocessing.get_all_start_methods(), reason="requires fork")
def test_separate_processes_share_atomic_claims(tmp_path, monkeypatch):
    inputs = inputs_at(tmp_path / "inputs", count=24)
    shared = tmp_path / "queue"
    queue.initialize(inputs, shared, lower_band=3, frequency=.46)
    context = multiprocessing.get_context("fork")
    calls = context.Queue()

    def fake_run(_inputs, _output, *, start, **_kwargs):
        calls.put(start)
        time.sleep(.003)
        return {"candidates": [{"index": start, "status": "completed", "exit_code": 0}]}

    monkeypatch.setattr(queue, "run_pack", fake_run)
    processes = [context.Process(target=queue.work, args=(inputs, shared), kwargs={"workers": 2})
                 for _ in range(3)]
    for process in processes:
        process.start()
    seen = [calls.get(timeout=15) for _ in range(24)]
    for process in processes:
        process.join(timeout=15)
        assert process.exitcode == 0
    assert sorted(seen) == list(range(24))
    assert queue.status(inputs, shared)["completed"] == 24

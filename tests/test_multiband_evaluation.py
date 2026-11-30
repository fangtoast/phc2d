"""CPU-budget behavior for multi-band physical replay.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import sys
import json

import pytest

from phc2d.workflows.inverse.conditional_generation.evaluation import (
    _bounded_solver, evaluation_status, freeze_protocol, reconcile_solver_budget, run_evaluation,
)


@pytest.mark.skipif(sys.platform == "win32", reason="formal MPB execution uses Linux process groups")
def test_solver_budget_stops_long_running_process(tmp_path):
    result = _bounded_solver([sys.executable, "-c", "import time; time.sleep(5)"],
                             tmp_path / "solver.log", cpu_seconds=3, workers=1)
    assert result["status"] == "cpu_budget_exhausted"
    assert 1 <= result["cpu_seconds_upper_bound"] <= 3


@pytest.mark.skipif(sys.platform == "win32", reason="formal MPB execution uses Linux process groups")
def test_solver_budget_records_success(tmp_path):
    result = _bounded_solver([sys.executable, "-c", "print('ok')"],
                             tmp_path / "solver.log", cpu_seconds=10, workers=1)
    assert result["status"] == "complete"


def test_calibration_requires_two_distinct_passing_band_pairs(tmp_path):
    directories = []
    for pair in (3, 4):
        directory = tmp_path / str(pair)
        directory.mkdir()
        identity = {"base_resolution": 128, "resolution_levels": [160, 192],
                    "fine_sampling_gate": True, "tolerance": .0005, "lower_band": pair}
        result = {"numerical_gate": True, "sampling_error": .0001, "resolution_error": .0002}
        (directory / "identity.json").write_text(json.dumps(identity))
        (directory / "refinement.json").write_text(json.dumps(result))
        directories.append(directory)
    output = tmp_path / "protocol.json"
    assert freeze_protocol(directories, output)["status"] == "calibrated"


def test_completed_mpb_shards_enter_conservative_cpu_budget(tmp_path):
    shards = tmp_path / "sparse_b3" / "variants_mpb" / "shards"
    shards.mkdir(parents=True)
    (shards / "candidate_0000.json").write_text(json.dumps({"solve_time_s": 100.0}))
    ledger = {"cpu_preparation_and_tests_allowance_s": 1000,
              "cpu_reserved_or_used_upper_bound_s": 0}
    result = reconcile_solver_budget(tmp_path, ledger)
    assert result["mpb_completed_shard_count"] == 1
    assert result["cpu_reserved_or_used_upper_bound_s"] == 1120


def test_pair_selection_rejects_duplicate_and_out_of_range(tmp_path):
    targets = tmp_path / 'targets.json'
    targets.write_text(json.dumps({'target_frequencies': [.3, .4, .5]}))
    for pairs in ([1, 1], [0], [4], []):
        with pytest.raises(ValueError, match='unique valid'):
            run_evaluation(tmp_path, tmp_path, targets, tmp_path, tmp_path, tmp_path, pairs=pairs)


def test_stopped_solver_cannot_be_labeled_complete():
    assert evaluation_status([{"status": "cpu_budget_exhausted"}], 1, 0.5) == "cpu_budget_exhausted"
    assert evaluation_status([{"status": "completed"}], 2, 10) == "cpu_budget_exhausted"
    assert evaluation_status([{"status": "completed"}], 1, 10) == "evaluation_complete"

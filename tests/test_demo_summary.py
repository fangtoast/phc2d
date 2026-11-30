"""Partial-aware report preserves missing evidence and denominators.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import json

from phc2d.workflows.inverse.diffusion_pilot.summary import build_summary


def test_partial_report_does_not_turn_missing_physical_results_into_zero(tmp_path):
    selection = tmp_path / "selection"
    selection.mkdir()
    (selection / "selection.json").write_text(json.dumps({"candidate_count": 2, "selected_count": 1,
        "candidates": [{"valid": True, "duplicate_of": None, "nearest_training_hamming": 0.1},
                       {"valid": False, "duplicate_of": None, "nearest_training_hamming": 0.0}]}), encoding="utf-8")
    result = build_summary(tmp_path / "report", ddpm_selection=selection)
    assert result["status"] == "partial"
    assert result["methods"]["ddpm"]["generated"] == 2
    assert result["methods"]["ddpm"]["nearest_train_exact_matches"] == 1
    assert result["methods"]["ddpm"]["coarse_target_hits"] is None
    assert result["methods"]["random"]["generated"] is None
    assert result["resource_ledger"] is None
    scores = tmp_path / "scores.json"
    scores.write_text(json.dumps([{"status": "solver_execution_failed"}]), encoding="utf-8")
    failed = build_summary(tmp_path / "failed_report", ddpm_selection=selection, ddpm_coarse=scores)
    assert failed["methods"]["ddpm"]["coarse_failed"] == 1
    assert failed["methods"]["ddpm"]["coarse_target_hits"] is None
    assert failed["status"] == "partial"

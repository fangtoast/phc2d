import json
from pathlib import Path

from phc2d.workflows.inverse.conditional_generation.acceptance import build_audit


def test_audit_distinguishes_multi_batch_and_fixed_budget(tmp_path: Path):
    data = tmp_path / "conditional_data_final"
    data.mkdir()
    (data / "geometry.npz").write_bytes(b"geometry")
    (data / "targets.json").write_text(json.dumps({"status": "frozen", "target_frequencies": [0] * 9}))
    (data / "isolation_audit.json").write_text(json.dumps({"passed": True, "samples": 9}))
    for folder, payload in {
        "prior_isolated": {"status": "geometry_gate_pass"},
        "conditional_training": {"status": "conditional_training_complete"},
        "conditional_targeted": {"status": "conditional_training_complete"},
        "conditional_focused": {"status": "conditional_training_complete"},
    }.items():
        p = tmp_path / folder
        p.mkdir()
        (p / "metrics.json").write_text(json.dumps(payload))
    for folder in ("samples_focused", "samples_focused_resample", "samples_focused_seed24", "samples_focused_seed25"):
        p = tmp_path / folder
        p.mkdir()
        (p / "metrics.json").write_text(json.dumps({"checkpoint_sha256": "same"}))
    (tmp_path / "global_resource_summary.json").write_text(json.dumps({"cpu_total_upper_s": 230400}))
    (tmp_path / "fixed_batch_eval").mkdir()
    (tmp_path / "fixed_batch_eval/audit.json").write_text(json.dumps({"fixed_batch_9_of_9": False}))
    (tmp_path / "same_checkpoint_eval").mkdir()
    (tmp_path / "same_checkpoint_eval/results.json").write_text(json.dumps({
        "targets": [{"lower_band": i, "passed": 1} for i in range(1, 4)]
    }))
    result = build_audit(tmp_path)
    assert result["checkpoint"]["same_checkpoint_rounds"]
    assert not result["targets"]["single_fixed_batch_9_of_9"]
    assert result["targets"]["same_checkpoint_pass_count"] == 3

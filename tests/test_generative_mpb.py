"""Regression tests for generated-cell MPB evaluation contracts.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import json

import numpy as np
import pytest

from phc2d.replay.generated_masks import (
    _dataset_hash, _freeze_identity, coarse_masks, extend_refinement, gap_record, refine_mask,
    select_for_refinement, select_reference,
)


def test_gap_record_uses_frequency_sorted_bands_and_strict_hit():
    bands = np.array([[.1, .2, .3, .50, .65], [.1, .2, .3, .54, .62]])
    result = gap_record(bands, 4, .57)
    assert result["lower_edge_frequency"] == .54
    assert result["upper_edge_frequency"] == .62
    assert result["target_margin"] == pytest.approx(.03)
    assert result["gap_ratio"] == pytest.approx(2 * .08 / 1.16)
    assert result["sampled_target_hit"]
    assert not gap_record(bands, 4, .54)["sampled_target_hit"]


def test_frozen_identity_rejects_changed_inputs(tmp_path):
    _freeze_identity(tmp_path, {"input": "one"})
    _freeze_identity(tmp_path, {"input": "one"})
    with pytest.raises(ValueError, match="different solver identity"):
        _freeze_identity(tmp_path, {"input": "two"})


def test_refinement_preserves_coarse_extrema_and_reports_finite_grid(monkeypatch, tmp_path):
    def fake_solver(mask, points, output, *, resolution, stage):
        bands = np.tile(np.linspace(.1, 1.0, 10), (len(points), 1))
        return bands, {}

    monkeypatch.setattr("phc2d.replay.generated_masks.solve_mask_stage", fake_solver)
    result = refine_mask(np.ones((8, 8), dtype=np.uint8), tmp_path,
                         lower_band=4, frequency=.45)
    assert len(result["sampled_grids_and_refinement"]) == 5
    assert result["numerical_gate"]
    assert result["target_hit"]
    assert result["interpretation"] == "finite_grid_local_refinement"
    assert (tmp_path / "refined_spectrum.npz").exists()


def test_refinement_accepts_frozen_high_resolution_protocol(monkeypatch, tmp_path):
    calls = []
    def fake_solver(mask, points, output, *, resolution, stage):
        calls.append(resolution)
        return np.tile(np.linspace(.1, 1.0, 10), (len(points), 1)), {}
    monkeypatch.setattr("phc2d.replay.generated_masks.solve_mask_stage", fake_solver)
    result = refine_mask(np.ones((8, 8), dtype=np.uint8), tmp_path, lower_band=4,
                         frequency=.45, base_resolution=128,
                         resolution_levels=(160, 192), fine_sampling_gate=True)
    assert result["numerical_gate"]
    assert calls[-2:] == [160, 192] and all(value == 128 for value in calls[:-2])
    identity = json.loads((tmp_path / "identity.json").read_text())
    assert identity["resolution_levels"] == [160, 192]


def test_refinement_extension_reuses_completed_spectrum(monkeypatch, tmp_path):
    calls = []
    def fake_solver(mask, points, output, *, resolution, stage):
        calls.append(stage)
        return np.tile(np.linspace(.1, 1.0, 10), (len(points), 1)), {}
    monkeypatch.setattr("phc2d.replay.generated_masks.solve_mask_stage", fake_solver)
    mask = np.ones((8, 8), dtype=np.uint8)
    prior = tmp_path / "prior"
    refine_mask(mask, prior, lower_band=4, frequency=.45, base_resolution=128,
                resolution_levels=(160, 192), fine_sampling_gate=True)
    calls.clear()
    result = extend_refinement(mask, prior, tmp_path / "extended", grid_side=33)
    assert result["numerical_gate"]
    assert calls[0] == "grid_33" and "grid_9" not in calls and "grid_25" not in calls
    identity = json.loads((tmp_path / "extended" / "identity.json").read_text())
    assert identity["grid_sides"] == [9, 17, 25, 33]


def test_coarse_selection_preserves_source_identity(tmp_path):
    source = tmp_path / "selected.npz"
    np.savez(source, binary_mask=np.zeros((2, 4, 4), dtype=np.uint8),
             source_index=[11, 42], candidate_id=["a", "b"], geometry_hash=["x", "y"])
    scores = tmp_path / "scores.json"
    (tmp_path / "identity.json").write_text(json.dumps({"source_sha256": _dataset_hash(source)}), encoding="utf-8")
    scores.write_text(json.dumps([
        {"status": "computed", "sample_index": 0, "sample_id": "candidate_0000",
         "gap": {"target_margin": -0.1, "gap_ratio": 0.02}},
        {"status": "computed", "sample_index": 1, "sample_id": "candidate_0001",
         "gap": {"target_margin": 0.1, "gap_ratio": 0.03}},
    ]), encoding="utf-8")
    result = select_for_refinement(source, scores, tmp_path / "out", limit=1)
    assert result["selected"][0]["candidate_id"] == "b"
    assert result["selected"][0]["source_index"] == 42


def test_reference_selection_excludes_test_split(tmp_path):
    h5py = pytest.importorskip("h5py")
    dataset = tmp_path / "source.h5"
    with h5py.File(dataset, "w") as handle:
        handle["idx_train"] = [0]
        handle["idx_val"] = [1]
        handle["idx_test"] = [2]
        spectra = np.tile([.1, .2, .3, .52, .61], (3, 2, 1))
        spectra[1, :, 3:5] = [.54, .60]
        spectra[2, :, 3:5] = [.4, .75]
        handle["Wh"] = spectra
        handle["material_weight_grid_64"] = np.ones((3, 4, 4), dtype=np.uint8)
        handle["sample_id"] = np.asarray([b"train", b"val", b"test"])
    result = select_reference(dataset, tmp_path / "out")
    assert result["sample_id"] == "train"
    assert result["dataset_index"] == 0


def test_report_creates_traceable_figures(monkeypatch, tmp_path):
    from phc2d.workflows.inverse.diffusion_pilot.replay_report import render_report

    mask = tmp_path / "mask.npy"
    np.save(mask, np.ones((8, 8), dtype=np.uint8))
    refinement_dir = tmp_path / "refinement"
    refinement_dir.mkdir()
    records = [{"lower_edge_frequency": .5, "upper_edge_frequency": .6}] * 5
    (refinement_dir / "refinement.json").write_text(
        json.dumps({"frequency": .57, "sampled_grids_and_refinement": records}), encoding="utf-8"
    )
    monkeypatch.setattr(
        "phc2d.workflows.inverse.diffusion_pilot.replay_report.solve_mask_stage",
        lambda mask, points, output, **kwargs: (np.ones((len(points), 10)), {"status": "computed"}),
    )
    report = tmp_path / "report"
    summary = render_report(mask, refinement_dir, report)
    assert summary["sources"]["mask_sha256"]
    assert summary["path_plot_role"] == "display_only_not_full_bz_gap"
    assert all((report / filename).exists() for filename in
               ("unit_cell.png", "band_path.png", "gap_convergence.png", "summary.json"))


def test_label_summary_retains_failed_cases(tmp_path):
    from phc2d.workflows.inverse.diffusion_pilot.replay_report import summarize_labels

    path = tmp_path / "labels.json"
    path.write_text(json.dumps([
        {"family_id": "circle", "status": "computed", "gap": {
            "signed_width": .01, "target_margin": -.02, "sampled_target_hit": False}},
        {"family_id": "circle", "status": "solver_execution_failed"},
    ]), encoding="utf-8")
    summary = summarize_labels(path, tmp_path / "report")
    assert summary["families"]["circle"]["registered"] == 2
    assert summary["families"]["circle"]["failed"] == 1
    assert summary["families"]["circle"]["positive_gap"] == 1


def test_empty_candidate_pool_and_all_failed_selection_are_recorded(tmp_path):
    source = tmp_path / "empty.npz"
    np.savez(source, binary_mask=np.empty((0, 8, 8), dtype=np.uint8),
             source_index=np.empty(0, dtype=int), candidate_id=np.empty(0, dtype=str),
             geometry_hash=np.empty(0, dtype=str))
    coarse = tmp_path / "coarse"
    summary = coarse_masks(source, coarse, workers=1)
    assert summary["sample_count"] == 0
    assert json.loads((coarse / "scores.json").read_text(encoding="utf-8")) == []
    selected = select_for_refinement(source, coarse / "scores.json", tmp_path / "selection")
    assert selected["selected"] == []

    source = tmp_path / "failed.npz"
    np.savez(source, binary_mask=np.zeros((1, 8, 8), dtype=np.uint8),
             source_index=[1], candidate_id=["a"], geometry_hash=["x"])
    scores = tmp_path / "failed.json"
    (tmp_path / "identity.json").write_text(json.dumps({"source_sha256": _dataset_hash(source)}), encoding="utf-8")
    scores.write_text(json.dumps([{"status": "solver_execution_failed"}]), encoding="utf-8")
    selected = select_for_refinement(source, scores, tmp_path / "failed_selection")
    assert selected["selected"] == []
    assert selected["registered"] == 1


def test_blocked_stage_preserves_order_duplicates_and_resume_identity(tmp_path, monkeypatch):
    import phc2d.replay.generated_masks as gm
    from types import SimpleNamespace

    def fake_run(jobs, *, config, **kwargs):
        assert config.workers == 3
        assert [len(j.k_points) for j in jobs] == [3, 2, 2]
        return [SimpleNamespace(sample_index=j.sample_index, sample_id=j.sample_id,
                                status="computed", shard_payload=lambda: {},
                                bands=np.repeat(j.k_points[:, :1], j.solver_config.num_bands, axis=1))
                for j in reversed(jobs)], {}

    monkeypatch.setattr(gm, "run_mpb_worker_jobs", fake_run)
    monkeypatch.setattr(gm.os, "sched_getaffinity", lambda pid: {2, 7, 9}, raising=False)
    points = np.array([[i, 0.] for i in (4, 2, 1, 1, 7, 3, 0)])
    mask = np.eye(4, dtype=np.uint8)
    def solve(n):
        return gm.solve_mask_stage(mask, points, tmp_path, resolution=64, stage="test", k_workers=n)
    bands, report = solve(3)
    np.testing.assert_array_equal(bands[:, 0], points[:, 0])
    assert len(report["blocks"]) == 3
    with pytest.raises(ValueError, match="identity"):
        solve(2)
    with pytest.raises(ValueError, match="affinity"):
        solve(4)
    with pytest.raises(ValueError, match="positive"):
        solve(0)
    monkeypatch.setattr(gm, "run_mpb_worker_jobs", lambda *a, **k: ([], {}))
    with pytest.raises(RuntimeError, match="incomplete"):
        solve(3)


def test_only_largest_grid_uses_k_workers(tmp_path, monkeypatch):
    calls = {}
    def solve(mask, points, output, *, resolution, stage, k_workers=1):
        calls[stage] = k_workers
        return np.tile(np.linspace(.1, 1., 10), (len(points), 1)), {}
    monkeypatch.setattr("phc2d.replay.generated_masks.solve_mask_stage", solve)
    refine_mask(np.eye(8, dtype=np.uint8), tmp_path, grid_sides=(9, 17, 25, 33), k_workers=8)
    assert calls.pop("grid_33") == 8
    assert set(calls.values()) == {1}

    refine_mask(np.eye(8, dtype=np.uint8), tmp_path / "all", grid_sides=(9, 17, 25, 33),
                k_workers=8, parallel_grids=True)
    for side in (9, 17, 25, 33):
        assert calls.pop(f"grid_{side}") == 8
    assert set(calls.values()) == {1}

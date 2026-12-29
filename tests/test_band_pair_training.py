"""Contract checks for paired full-cell training, without a research dataset."""

import csv
import json
from pathlib import Path

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.checkpoints import read_full_cell_weights
from phc2d.workflows.forward.training_studies import band_pair_training as workflow


@pytest.fixture
def setup_data(tmp_path):
    torch = pytest.importorskip("torch")
    h5py = pytest.importorskip("h5py")
    rng = np.random.default_rng(133)
    path = tmp_path / "fixture.h5"
    with h5py.File(path, "w") as h:
        h["idx_train"] = np.arange(6)
        h["idx_val"] = [7, 6]
        h["idx_test"] = [8]
        h["k_points"] = rng.random((5, 2)).astype("f4")
        h["grid"] = rng.random((9, 8, 8)).astype("f4")
        values = np.sort(rng.uniform(0.1, 0.8, size=(9, 5, 3)), axis=-1).astype("f4")
        values[-1] = np.nan
        h["Wh"] = values
    mse = "normalized_full_matrix_mse"
    joint = dict(
        name="joint_extrema_v1", alpha=0.05, beta=0.05, tolerance=1e-6, selection="predicted"
    )
    config = {
        "experiment_id": "synthetic",
        "dataset": {
            "path": str(path),
            "grid_field": "grid",
            "expected_dataset_sha256": file_sha256(path),
        },
        "representation": {"layout": "image", "resolution": 8, "sampling": "continuous"},
        "model": {
            "name": "global_local_band_operator_v1",
            "params": dict(
                width=4,
                depth=2,
                modes=[2, 2],
                local_kernel=3,
                drop_path=0.3,
                channel_expansion=1,
                norm_groups=1,
            ),
        },
        "training": dict(
            train_size=6,
            micro_batch_size=3,
            effective_batch_size=3,
            learning_rate=0.0005,
            weight_decay=1e-5,
            max_epochs=2,
        ),
        "runtime": dict(device="cpu", num_workers=0),
        "arms": {
            "A": dict(loss=mse),
            "B": dict(loss=joint),
            "C": dict(loss=mse, dense_head_hidden_dim=9),
            "D": dict(loss=joint, dense_head_hidden_dim=9),
            "E": dict(loss=dict(joint, alpha=0.1, beta=0.0)),
            "F": dict(loss=dict(joint, selection="random", random_seed=41)),
            "G": dict(loss=dict(name="target_pair_edge_huber_v1", lower_band=2, edge_weight=0.1)),
        },
    }
    previous = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        yield config, values, torch
    finally:
        torch.set_num_threads(previous)


def test_paired_backbone_and_head_selection(setup_data, tmp_path):
    config, values, torch = setup_data
    results = {}
    for arm in config["arms"]:
        out = tmp_path / arm
        result = workflow.run_arm(config, arm, 0, out)
        results[arm] = result
        assert result["optimizer_steps"] == 4 and not result["test_executed"]
        assert result["replay_mre_pct"] == pytest.approx(result["best_mre_pct"], rel=1e-5)
        assert result["checkpoint_sha256"] == file_sha256(out / "model.pt")
        assert result == json.loads((out / "results.json").read_text())
        payload = read_full_cell_weights(out / "model.pt", device="cpu", torch=torch)
        assert payload["selection_split"] == "validation"
        assert payload["resolved_config"]["training"]["loss"] == config["arms"][arm]["loss"]
        assert payload["resolved_config"]["representation"]["resolution"] == 8
        with (out / "history.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        assert all(np.isfinite(float(number)) for row in rows for number in row.values())
        best = min(rows, key=lambda row: float(row["val_bands_2_10_mre_pct"]))
        assert int(best["epoch"]) == payload["epoch"] == result["best_epoch"]
        with np.load(out / "predictions.npz") as p:
            np.testing.assert_array_equal(p["idx_val"], [7, 6])
            np.testing.assert_array_equal(p["truth"], values[[7, 6]])
            assert p["prediction"].shape == p["truth"].shape
    assert len({item["initial_backbone_sha256"] for item in results.values()}) == 1
    assert len({item["rng_history_sha256"] for item in results.values()}) == 1
    for key in ("architecture_fingerprint", "initial_head_sha256"):
        assert results["A"][key] != results["C"][key]
        assert results["A"][key] == results["B"][key]
        assert results["C"][key] == results["D"][key]
    with pytest.raises(FileExistsError):
        workflow.run_arm(config, "A", 0, tmp_path / "A")


def test_cosine_schedule_reaches_endpoints(setup_data, tmp_path):
    config, _, _ = setup_data
    config["training"].update(lr_schedule="cosine", min_lr=1e-5)
    out = tmp_path / "cosine"
    workflow.run_arm(config, "A", 0, out)
    with (out / "history.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert float(rows[0]["learning_rate"]) == pytest.approx(5e-4)
    assert float(rows[-1]["learning_rate"]) == pytest.approx(1e-5)


def test_f064_enables_finite_gradient_check(setup_data, tmp_path, monkeypatch):
    config, _, _ = setup_data
    config["experiment_id"] = "EXP-FWD-064"
    observed = []
    original = workflow.train_full_cell_epoch

    def train(*args, **kwargs):
        observed.append(kwargs["require_finite_gradients"])
        return original(*args, **kwargs)

    monkeypatch.setattr(workflow, "train_full_cell_epoch", train)
    workflow.run_arm(config, "A", 0, tmp_path / "checked")
    assert observed == [True, True]


@pytest.mark.parametrize("cosine", [False, True])
def test_timeout_followed_by_exact_recovery_with_random_loss(setup_data, tmp_path, monkeypatch, cosine):
    config, _, torch = setup_data
    if cosine:
        config["training"].update(lr_schedule="cosine", min_lr=1e-5)
    out = tmp_path / "resumed"
    original = workflow.train_full_cell_epoch
    clock = [0.0]

    def train(*args, **kwargs):
        result = original(*args, **kwargs)
        clock[0] += 1
        return result

    with monkeypatch.context() as patch:
        patch.setattr(workflow, "train_full_cell_epoch", train)
        patch.setattr(workflow, "perf_counter", lambda: clock[0])
        with pytest.raises(TimeoutError, match="after epoch 1"):
            workflow.run_arm(config, "F", 0, out, deadline=0.5)
    assert (out / "training_state.pt").exists() and not (out / "results.json").exists()
    with pytest.raises(ValueError, match="different configuration"):
        workflow.run_arm(config, "F", 1, out)
    resumed = workflow.run_arm(config, "F", 0, out)
    reference = workflow.run_arm(config, "F", 0, tmp_path / "reference")
    assert resumed["best_mre_pct"] == reference["best_mre_pct"]
    assert resumed["rng_history_sha256"] == reference["rng_history_sha256"]

    def state(directory: Path):
        return read_full_cell_weights(directory / "training_state.pt", device="cpu", torch=torch)

    actual, expected = state(out), state(tmp_path / "reference")
    for key in ("point_rng", "shuffle_rng", "torch_rng", "state_dict"):
        torch.testing.assert_close(actual[key], expected[key], rtol=0, atol=0)


def test_no_final_fit_or_overlapping_validation(setup_data, tmp_path):
    config, _, _ = setup_data
    config["training"]["train_size"] = 9
    with pytest.raises(ValueError, match="only idx_train"):
        workflow.run_arm(config, "A", 0, tmp_path / "forbidden")
    import h5py

    with h5py.File(config["dataset"]["path"], "r+") as h:
        h["idx_val"][0] = h["idx_train"][0]
    with pytest.raises(ValueError, match="disjoint"):
        workflow.run_arm(config, "A", 0, tmp_path / "forbidden")

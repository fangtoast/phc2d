import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.inverse.active_learning.edge_comparison import run, select_candidates


def test_acquisition_is_disjoint_and_reproducible():
    predictions = np.random.default_rng(9).normal(size=(3, 100, 9, 2))
    available = np.arange(10, 100)
    for strategy in ("random", "uncertainty", "target"):
        first = select_candidates(predictions, available, strategy=strategy, batch_size=64,
                                  rng=np.random.default_rng(22), targets=[(3, .46), (4, .57)])
        second = select_candidates(predictions, available, strategy=strategy, batch_size=64,
                                   rng=np.random.default_rng(22), targets=[(3, .46), (4, .57)])
        np.testing.assert_array_equal(first, second)
        assert len(np.unique(first)) == 64
        assert set(first).issubset(set(available))
    with pytest.raises(ValueError):
        select_candidates(predictions, available[:2], strategy="target", batch_size=64,
                          rng=np.random.default_rng(22), targets=[(3, .46)])


def test_offline_replay_never_selects_initial_or_validation(tmp_path):
    pytest.importorskip("torch")
    masks = np.random.default_rng(4).integers(0, 2, (16, 16, 16), dtype=np.uint8)
    split = np.array(["initial"] * 4 + ["pool"] * 8 + ["validation"] * 4)
    labels = np.full((16, 9), .4, dtype=np.float32)
    np.savez(tmp_path / "pool.npz", binary_mask=masks, lower=labels, upper=labels + .2,
             split=split, source_row=np.arange(16))
    (tmp_path / "manifest.json").write_text(json.dumps({
        "pool_sha256": file_sha256(tmp_path / "pool.npz"), "geometry": "test"}))
    result = run(tmp_path, tmp_path / "result", strategy="target", seed=4,
                 rounds=2, batch_size=4, epochs=1, device="cpu")
    selected = sum((item["selected_pool_indices"] for item in result["history"]), [])
    assert set(selected) == set(range(4, 12))
    assert result["history"][0]["target_hits_81_point"]["b3_0.46"] == 4
    assert (tmp_path / "result/round_01_member_0.pt").is_file()
    with np.load(tmp_path / "result/round_01_predictions.npz") as predictions:
        np.testing.assert_array_equal(predictions["available"], np.arange(4, 12))
    other = run(tmp_path, tmp_path / "convnext", strategy="random", seed=4,
                rounds=1, batch_size=4, epochs=1, device="cpu", model_kind="convnext")
    assert other["model_kind"] == "convnext"
def test_weighted_edge_loss_preserves_default_and_emphasizes_target_hits():
    import torch
    from phc2d.workflows.inverse.active_learning.edge_comparison import weighted_edge_loss

    labels = torch.tensor([[[.4, .5], [.1, .2]], [[.2, .3], [.1, .2]]])
    prediction = labels.clone()
    prediction[0, 0] += .1
    ordinary = weighted_edge_loss(prediction, labels, targets=[(1, .45)])
    weighted = weighted_edge_loss(prediction, labels, targets=[(1, .45), (1, .48)],
                                  positive_weight=10, target_band_weight=4)
    assert torch.allclose(ordinary, torch.nn.functional.mse_loss(prediction, labels))
    assert weighted > ordinary

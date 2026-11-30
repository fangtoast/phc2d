"""Test candidate identity, torus deduplication and selection reproducibility.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import json

import numpy as np

from phc2d.inverse.generative.mask_selection import freeze_candidates


def test_candidate_audit_and_frozen_selection(tmp_path):
    first = np.ones((16, 16), dtype=np.uint8)
    first[3:8, 5:10] = 0
    shifted = np.roll(first, 4, axis=0)
    second = np.ones((16, 16), dtype=np.uint8)
    second[2:8, 2:11] = 0
    empty = np.zeros((16, 16), dtype=np.uint8)
    masks = np.stack([first, shifted, second, empty])
    source = tmp_path / "source.npz"
    data = tmp_path / "train.npz"
    np.savez(source, binary_mask=masks)
    np.savez(data, binary_mask=np.stack([first, second]), idx_train=np.asarray([0]))
    result = freeze_candidates(source, data, tmp_path / "locked", 2)
    assert result["selected_indices"] == [0, 2]
    assert result["candidates"][1]["duplicate_of"] == 0
    assert not result["candidates"][3]["valid"]
    assert result["candidates"][0]["nearest_training_hamming"] == 0
    with np.load(tmp_path / "locked" / "selected.npz") as selected:
        assert selected["source_index"].tolist() == [0, 2]
        assert selected["binary_mask"].shape == (2, 16, 16)
    saved = json.loads((tmp_path / "locked" / "selection.json").read_text(encoding="utf-8"))
    assert saved["selected_indices"] == [0, 2]


def test_candidate_selection_can_reject_isolated_small_components(tmp_path):
    base = np.ones((16, 16), dtype=np.uint8)
    base[3:10, 3:10] = 0
    defective = base.copy()
    defective[13, 13] = 0
    source, data = tmp_path / "source.npz", tmp_path / "train.npz"
    np.savez(source, binary_mask=np.stack([base, defective]))
    np.savez(data, binary_mask=np.stack([base]), idx_train=np.asarray([0]))
    result = freeze_candidates(source, data, tmp_path / "locked", 2, min_component_pixels=4)
    assert result["selected_indices"] == [0]
    assert not result["candidates"][1]["valid"]

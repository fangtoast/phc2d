"""Unit tests for zero-leakage OOD splits and unified surrogate guidance heads."""
from __future__ import annotations

import numpy as np
import pytest

from phc2d.inverse.generative.surrogate_heads import (
    build_band_conditioned_input,
    build_periodic_convnext_head,
    build_periodic_gap_resnet,
    build_surrogate_head,
    build_unseen_geometry_split,
    build_unseen_task_split,
    classify_winding_family,
    predict_edges_from_center_width,
)


def _make_family_masks() -> tuple[np.ndarray, list[tuple[int, int]]]:
    """Create small periodic masks spanning (2,0), (1,1), and (0,2) winding ranks."""
    side = 16
    masks = []
    # (2, 0): dielectric frame with isolated air hole in center
    for r in range(2, 6):
        m = np.ones((side, side), dtype=np.uint8)
        m[side // 2 - r : side // 2 + r, side // 2 - r : side // 2 + r] = 0
        masks.append(m)
    # (1, 1): vertical stripes
    for w in range(3, 7):
        m = np.zeros((side, side), dtype=np.uint8)
        m[:, :w] = 1
        masks.append(m)
    # (0, 2): isolated dielectric pillar in air
    for r in range(2, 6):
        m = np.zeros((side, side), dtype=np.uint8)
        m[side // 2 - r : side // 2 + r, side // 2 - r : side // 2 + r] = 1
        masks.append(m)
    arr = np.stack(masks, axis=0)
    fams = [classify_winding_family(m) for m in arr]
    return arr, fams


def test_unseen_geometry_split_has_zero_leakage() -> None:
    masks, fams = _make_family_masks()
    assert set(fams) == {(2, 0), (1, 1), (0, 2)}
    split = build_unseen_geometry_split(masks, train_families=((2, 0),), val_fraction=0.25, seed=7)
    train_fams = {fams[i] for i in split["train_idx"]}
    val_fams = {fams[i] for i in split["val_idx"]}
    ood_fams = {fams[i] for i in split["ood_idx"]}
    assert train_fams == {(2, 0)}
    assert val_fams == {(2, 0)}
    assert ood_fams == {(1, 1), (0, 2)}
    assert len(set(split["train_idx"]) & set(split["val_idx"])) == 0
    assert len(set(split["train_idx"]) & set(split["ood_idx"])) == 0
    assert len(set(split["val_idx"]) & set(split["ood_idx"])) == 0
    assert len(split["train_idx"]) + len(split["val_idx"]) + len(split["ood_idx"]) == len(masks)


def test_unseen_task_split_has_zero_leakage() -> None:
    bands = np.array([1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4])
    split = build_unseen_task_split(bands, heldout_bands=(4,), val_fraction=0.25, seed=11)
    assert not np.isin(bands[split["train_idx"]], [4]).any()
    assert not np.isin(bands[split["val_idx"]], [4]).any()
    assert np.isin(bands[split["ood_idx"]], [4]).all()
    assert split["train_bands"] == [1, 2, 3]
    assert split["heldout_bands"] == [4]


def test_surrogate_heads_predict_edges_and_gradients() -> None:
    import torch

    u = torch.rand(2, 64, 64, requires_grad=True)
    y_mean = torch.tensor([0.45, 0.05])
    y_std = torch.tensor([0.05, 0.02])

    resnet = build_periodic_gap_resnet(base_channels=16)
    lo, hi = predict_edges_from_center_width(resnet, u, y_mean, y_std)
    assert lo.shape == (2,) and hi.shape == (2,)
    (lo.sum() + hi.sum()).backward()
    assert u.grad is not None and torch.isfinite(u.grad).all()

    u2 = torch.rand(2, 1, 64, 64, requires_grad=True)
    convnext = build_periodic_convnext_head(
        grid_shape=(64, 64),
        stage_dims=(16, 32, 64),
        stage_depths=(1, 1, 1),
    )
    lo2, hi2 = predict_edges_from_center_width(convnext, u2, y_mean, y_std)
    assert lo2.shape == (2,) and hi2.shape == (2,)
    (lo2.sum() + hi2.sum()).backward()
    assert u2.grad is not None and torch.isfinite(u2.grad).all()

    u3 = torch.rand(2, 1, 64, 64, requires_grad=True)
    vit = build_surrogate_head("vit", grid_shape=(64, 64), in_channels=1)
    lo3, hi3 = predict_edges_from_center_width(vit, u3, y_mean, y_std)
    assert lo3.shape == (2,) and hi3.shape == (2,)
    (lo3.sum() + hi3.sum()).backward()
    assert u3.grad is not None and torch.isfinite(u3.grad).all()


def test_band_conditioned_input_shape_and_values() -> None:
    import torch

    u = torch.full((3, 16, 16), 0.25)
    x = build_band_conditioned_input(u, 4, num_bands=4)
    assert x.shape == (3, 3, 16, 16)
    assert torch.allclose(x[:, 0], torch.full((3, 16, 16), 0.25))
    assert torch.allclose(x[:, 1], torch.ones((3, 16, 16)))
    assert torch.allclose(x[:, 2], torch.full((3, 16, 16), 0.75))


def test_fno_head_optional_dependency_or_contract() -> None:
    try:
        model = build_surrogate_head("fno", grid_shape=(64, 64), in_channels=1)
    except ImportError as exc:
        assert "neuraloperator" in str(exc)
    else:
        import torch

        u = torch.rand(1, 1, 64, 64)
        out = model(u)
        assert out.shape == (1, 2)


def test_resnet_matches_existing_exp897_checkpoint_keys() -> None:
    from pathlib import Path

    ckpt = Path("runs/20261228/EXP-INV-897_202612280033/checkpoints/cnn1.pt")
    if not ckpt.exists():
        pytest.skip("EXP-INV-897 checkpoint not present locally")
    import torch

    payload = torch.load(ckpt, map_location="cpu", weights_only=True)
    model = build_periodic_gap_resnet(base_channels=int(payload["base_channels"]))
    model.load_state_dict(payload["state_dict"], strict=True)

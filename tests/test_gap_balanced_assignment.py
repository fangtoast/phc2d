import pytest

from phc2d.data.gap_balanced_assignment import assign
from phc2d.data.gap_frequency_assignment import assign as canonical_assign


def test_matching_uses_multi_band_cell_once_and_finds_feasible_assignment():
    rows = [
        {"mask_key": "a", "group": "a", "split": "train", "valid_pairs": [1, 2]},
        {"mask_key": "b", "group": "b", "split": "train", "valid_pairs": [1]},
    ]
    result = assign(rows, {"train": 1}, band_pairs=2)
    assert result["complete"]
    assert {(r["mask_key"], r["lower_band"]) for r in result["assignment"]} == {("a", 2), ("b", 1)}


def test_matching_reports_deficit_and_rejects_lineage_leakage():
    rows = [{"mask_key": "a", "group": "mother", "split": "train", "valid_pairs": [1, 2]}]
    result = assign(rows, {"train": 1}, band_pairs=2)
    assert not result["complete"]
    assert sum(result["splits"]["train"]["deficits"]) == 1
    rows.append({"mask_key": "b", "group": "mother", "split": "validation", "valid_pairs": [1]})
    with pytest.raises(ValueError, match="crosses splits"):
        assign(rows, {"train": 1, "validation": 1}, band_pairs=2)


def test_legacy_exports_use_canonical_owners():
    assert assign is canonical_assign

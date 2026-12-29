from hashlib import sha256

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.panel_transfer import checked, groups, validate_rows


def records():
    pool = np.zeros((256, 3, 64, 64), dtype=np.uint8)
    rows = []
    for i, triplet in enumerate(pool):
        triplet[:, 0, :8] = np.unpackbits(np.array([i], dtype=np.uint8))
        triplet[1, 1, 0] = 1
        triplet[2, 1, 1] = 1
        if i == 255:
            triplet[1:] = triplet[0]
        ids = [sha256(x.tobytes()).hexdigest() for x in triplet]
        rows.append(dict(arm=("unet_flow", "unet_ddpm")[i//128], target=i//64%2, noise_offset=i%64,
                         frequency=(.76, .8)[i//64%2], lower_band=8, matched=i!=255, sha256=ids))
    return rows, pool


def test_one_unmatched_preserves_parent_only():
    rows, masks = records()
    children = validate_rows(rows, masks, [.76, .8])
    assert len(children) == 510
    assert rows[255]["sha256"][0] not in children
    assert children[rows[0]["sha256"][1]] == (0, 1)


@pytest.mark.parametrize("field,new", [("noise_offset", 1), ("frequency", .8), ("matched", False)])
def test_mismatched_arm_is_not_reassigned(field, new):
    rows, masks = records()
    rows[0][field] = new
    with pytest.raises(ValueError):
        validate_rows(rows, masks, [.76, .8])


def test_wrong_mask():
    rows, masks = records()
    masks[0, 1, 2, 3] = 1
    with pytest.raises(ValueError):
        validate_rows(rows, masks, [.76, .8])


def test_distinct_freeze_dates():
    x = np.tile(np.arange(64), 4)
    a = groups(x, {"paired": (0, 39), "nominal": (40, 41), "other": (42, 63)})
    b = groups(x, {"earlier": (0, 55), "remaining": (56, 63)})
    assert [m.sum() for m in a.values()] == [160, 8, 88]
    assert [m.sum() for m in b.values()] == [224, 32]


def test_wrong_group_denominator():
    x = np.tile(np.arange(64), 4)
    for end in [38, 40]:
        with pytest.raises(ValueError):
            groups(x, {"first": (0, end), "second": (40, 63)})
    with pytest.raises(ValueError):
        groups(x[:-1], {"all": (0, 63)})


def test_changed_lock(tmp_path):
    f = tmp_path/"inputs"
    f.write_bytes(b"same")
    h = sha256(b"same").hexdigest()
    assert checked(f, h) == f
    f.write_bytes(b"changed")
    with pytest.raises(ValueError):
        checked(f, h)
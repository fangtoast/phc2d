import json
import multiprocessing

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_near_duplicate_audit import audit as legacy_audit
from phc2d.data.gap_near_duplicate_audit import match_mask, reference_index
from phc2d.data.periodic_geometry import (
    aligned_hamming,
    periodic_d4_matches,
    periodic_d4_reference_index,
)
from phc2d.workflows.data.gap_dataset.split_audit import audit


def test_fft_screen_finds_periodic_rotated_near_match_without_false_positive():
    rng = np.random.default_rng(24)
    base = rng.integers(0, 2, (16, 16), dtype=np.uint8)
    near = np.roll(np.rot90(base), 3, axis=0).copy()
    near[0, 0] ^= 1
    far = rng.integers(0, 2, (16, 16), dtype=np.uint8)
    refs = np.stack([base, far])
    counts, transforms = reference_index(refs)
    matches = match_mask(near, counts, transforms, max_pixels=1)
    expected = [i for i, ref in enumerate(refs) if aligned_hamming(near, ref) * near.size <= 1]
    assert [x['reference_index'] for x in matches] == expected == [0]
    assert matches[0]['distance_pixels'] == 1
    assert match_mask(near, counts, transforms, max_pixels=1, exclude_index=0) == []


def test_nonbinary_reference_is_rejected_before_conversion():
    with pytest.raises(ValueError, match='binary'):
        reference_index(np.full((1, 4, 4), .5))


def test_legacy_exports_use_canonical_owners():
    assert legacy_audit is audit
    assert match_mask is periodic_d4_matches
    assert reference_index is periodic_d4_reference_index


@pytest.mark.skipif("fork" not in multiprocessing.get_all_start_methods(), reason="audit uses fork workers")
def test_audit_preserves_frozen_pool_identity_and_excludes_self_match(tmp_path):
    rng = np.random.default_rng(408)
    base = rng.integers(0, 2, (12, 12), dtype=np.uint8)
    matching = np.roll(np.rot90(base), 3, axis=0)
    other = rng.integers(0, 2, (12, 12), dtype=np.uint8)
    prior = tmp_path / "prior.npz"
    np.savez(prior, binary_mask=base[None])
    pool = tmp_path / "pool"
    pool.mkdir()
    np.savez(pool / "candidates.npz", binary_mask=np.stack([matching, other]))
    pool_hash = file_sha256(pool / "candidates.npz")
    (pool / "manifest.json").write_text(json.dumps({"candidate_sha256": pool_hash}), encoding="utf-8")
    output = tmp_path / "audit.json"

    result = audit(prior, pool, output, start=0, stop=2, max_fraction=0, workers=2)

    assert result["pool_sha256"] == pool_hash
    assert json.loads(output.read_text(encoding="utf-8")) == result
    assert result["candidates"] == [
        {"index": 0, "matches": [{"reference_index": 0, "distance_pixels": 0}]},
        {"index": 1, "matches": []},
    ]

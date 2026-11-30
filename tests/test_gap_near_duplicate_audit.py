import numpy as np
import pytest
from phc2d.data.gap_near_duplicate_audit import match_mask, reference_index
from phc2d.data.periodic_geometry import aligned_hamming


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

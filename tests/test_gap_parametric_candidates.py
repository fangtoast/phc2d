import numpy as np
import pytest
from phc2d.data.gap_parametric_candidates import prepare


def test_selection_is_grouped_deterministic_and_excludes_equivalent_masks(tmp_path):
    rng = np.random.default_rng(42)
    masks = rng.integers(0, 2, (8, 16, 16), dtype=np.uint8)
    masks[1] = np.roll(masks[0], 3, axis=0)
    source, exclude = tmp_path / 'source.npz', tmp_path / 'exclude.npz'
    np.savez(source, binary_mask=masks, family_id=['a'] * 4 + ['b'] * 4,
             perturbation=['nominal'] * 8, base_id=[f'base{i}' for i in range(8)],
             sample_id=[f'sample{i}' for i in range(8)], structure_json=['{}'] * 8)
    np.savez(exclude, binary_mask=masks[[0]])
    a = prepare(source, exclude, tmp_path / 'a', families=('a', 'b'), per_family=2, seed=5)
    b = prepare(source, exclude, tmp_path / 'b', families=('a', 'b'), per_family=2, seed=5)
    assert [r['source_row'] for r in a['candidates']] == [r['source_row'] for r in b['candidates']]
    assert {r['source_row'] for r in a['candidates']}.isdisjoint({0, 1})
    assert len({r['group'] for r in a['candidates']}) == 4
    with pytest.raises(ValueError, match='insufficient'):
        prepare(source, exclude, tmp_path / 'c', families=('a',), per_family=3, seed=5)

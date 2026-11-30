import numpy as np

from phc2d.data.gap_frozen_fields import prepare
from phc2d.data.periodic_geometry import independent_periodic_field, periodic_d4_equivalent
from phc2d.workflows.data.gap_replay.frozen_fields import prepare_frozen_fields


def test_seeded_fields_and_frozen_groups_are_reproducible(tmp_path):
    excluded, _ = independent_periodic_field(12, 16)
    np.savez(tmp_path / 'excluded.npz', binary_mask=np.array([excluded], dtype=np.uint8))
    a = prepare(tmp_path / 'excluded.npz', tmp_path / 'a', seed=4, side=16, validation_count=4, test_count=4)
    b = prepare(tmp_path / 'excluded.npz', tmp_path / 'b', seed=4, side=16, validation_count=4, test_count=4)
    assert a['candidates'] == b['candidates']
    assert [r['split'] for r in a['candidates']] == ['validation'] * 4 + ['test'] * 4
    assert len({r['group'] for r in a['candidates']}) == 8
    with np.load(tmp_path / 'a/candidates.npz') as z:
        masks = z['binary_mask']
        assert all(not periodic_d4_equivalent(excluded, m) for m in masks)
        assert all(not periodic_d4_equivalent(masks[i], masks[j]) for i in range(8) for j in range(i))


def test_independent_development_pool_without_heldout(tmp_path):
    np.savez(tmp_path / 'excluded.npz', binary_mask=np.empty((0, 16, 16), dtype=np.uint8))
    r = prepare(tmp_path / 'excluded.npz', tmp_path / 'pool', seed=8, side=16,
                development_count=3, validation_count=0, test_count=0)
    assert len(r['candidates']) == 3
    assert all(row['split'] == 'development' for row in r['candidates'])

def test_legacy_exports_use_canonical_workflow():
    assert prepare is prepare_frozen_fields

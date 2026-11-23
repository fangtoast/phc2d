import pytest

from phc2d.data.gap_frequency_assignment import assign_frequency_balanced


def cell(key, lo, hi, *, band=1, split='validation', group=None):
    return {'mask_key': key, 'group': group or key, 'split': split, 'valid_pairs': [band],
            'lower_band': band, 'lower': lo, 'upper': hi, 'uncertainty': .01}


def test_frequency_slots_are_unique_and_use_contracted_edges():
    records = [cell('both', .1, .5), cell('low', .1, .31), cell('high', .39, .6),
               cell('edge', .29, .6), cell('other', .1, .2, band=2)]
    result = assign_frequency_balanced(records, {'validation': 2},
        {'validation': [(1, .3, 1), (1, .4, 1)]}, band_pairs=2)
    chosen = [x for x in result['assignment'] if x['lower_band'] == 1]
    assert len({x['mask_key'] for x in chosen}) == 2
    assert all(x['mask_key'] != 'edge' or x['reserved_frequency'] != .3 for x in chosen)
    assert all(x['deficit'] == 0 for x in result['splits']['validation']['targets'])
    assert result['splits']['validation']['counts'] == [2, 1]


def test_reports_unavailable_target_and_rejects_cross_split_lineage():
    records = [cell('a', .1, .2), cell('b', .1, .2, split='test', group='a')]
    with pytest.raises(ValueError, match='crosses'):
        assign_frequency_balanced(records, {'validation': 1, 'test': 1}, {}, band_pairs=1)
    result = assign_frequency_balanced(records[:1], {'validation': 1},
        {'validation': [(1, .5, 1)]}, band_pairs=1)
    assert result['splits']['validation']['targets'][0]['deficit'] == 1
    assert result['splits']['validation']['counts'] == [1]
    assert not result['complete']


def test_target_reservations_limit_each_lineage():
    records = [cell(f'a{i}', .1, .5, group='a') for i in range(4)]
    records += [cell(f'b{i}', .1, .5, group='b') for i in range(4)]
    result = assign_frequency_balanced(records, {'validation': 4},
        {'validation': [(1, .3, 4)]}, band_pairs=1, target_group_cap=2)
    reserved = [row for row in result['assignment'] if row['reserved_frequency'] is not None]
    assert result['complete']
    assert sorted(row['group'] for row in reserved) == ['a', 'a', 'b', 'b']
    result = assign_frequency_balanced(records[:4], {'validation': 4},
        {'validation': [(1, .3, 4)]}, band_pairs=1, target_group_cap=2)
    assert result['splits']['validation']['targets'][0]['deficit'] == 2
    assert not result['complete']

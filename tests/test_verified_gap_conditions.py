import pytest

from phc2d.data.verified_gap_conditions import sample


def test_continuous_conditions_stay_in_certified_split_and_interval():
    rows = [{'split': 'train', 'lower_band': 2, 'group': 'mother', 'valid_pairs': [2],
             'lower': .4, 'upper': .5, 'uncertainty': .01, 'mask_key': 'a'},
            {'split': 'test', 'lower_band': 3, 'group': 'heldout', 'valid_pairs': [3],
             'lower': .6, 'upper': .7, 'uncertainty': .01, 'mask_key': 'b'}]
    draws = sample(rows, split='train', count=100, seed=42)
    assert all(x['mask_key'] == 'a' and .418 < x['target_frequency'] < .482 for x in draws)
    assert len({x['target_frequency'] for x in draws}) == 100
    assert draws == sample(rows, split='train', count=100, seed=42)
    withheld = sample(rows, split='train', count=100, seed=42,
                      excluded_intervals={2: [(.44, .46)]})
    assert all(not .44 <= x['target_frequency'] <= .46 for x in withheld)
    with pytest.raises(ValueError, match='no verified'):
        sample(rows, split='train', count=1, seed=42, excluded_intervals={2: [(.4, .5)]})
    with pytest.raises(ValueError, match='no verified'):
        sample(rows, split='val', count=1, seed=1)


def test_groups_are_sampled_before_their_structures():
    base = {'split': 'train', 'lower_band': 2, 'valid_pairs': [2],
            'lower': .4, 'upper': .5, 'uncertainty': .01}
    rows = [dict(base, group='large', mask_key=str(i)) for i in range(10)]
    rows.append(dict(base, group='small', mask_key='small'))
    draws = sample(rows, split='train', count=1000, seed=4)
    assert 400 < sum(x['group'] == 'small' for x in draws) < 600


def test_multiband_condition_uses_the_certified_pair_interval():
    rows=[{'split':'train','lower_band':1,'valid_pairs':[1,2], 'group':'g', 'mask_key':'x',
           'lower':.1,'upper':.3,'uncertainty':.01,
           'pair_labels':{'2':{'lower':.4,'upper':.5,'uncertainty':.01}}}]
    draws=sample(rows,split='train',count=100,seed=3,margin_fraction=0)
    assert {x['lower_band'] for x in draws} == {1,2}
    assert all((.11 < x['target_frequency'] < .29) if x['lower_band']==1
               else (.41 < x['target_frequency'] < .49) for x in draws)

import pytest

from phc2d.query.legacy_physical_gate import assess_f2b_physical_gate


def test_legacy_denominators_and_zero_new_false_opens_are_preserved():
    categories = ['confirmed_open']*4 + ['closed']*27 + ['unknown']*2
    cases = [{'cell': i, 'band': 4, 'category': c} for i, c in enumerate(categories)]
    pred = [{'cell': i, 'band': 4, 'gap': .1 if i < 2 else -.1} for i in range(33)]
    assert assess_f2b_physical_gate(cases, pred)['physical_component_passed']
    pred[4]['gap'] = .1
    assert not assess_f2b_physical_gate(cases, pred)['physical_component_passed']
    with pytest.raises(ValueError, match='denominator'):
        assess_f2b_physical_gate(cases[:-1], pred[:-1])

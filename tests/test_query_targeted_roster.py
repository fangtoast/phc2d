import numpy as np
import pytest

from phc2d.query.targeted_roster import assign_pairs, select_targeted


def test_random_selection_does_not_depend_on_spectra():
    pairs = assign_pairs(24, (4, 7))
    ids = np.arange(24)
    a = select_targeted(ids, pairs, np.zeros(24), target_pairs=(4, 7), random_per_pair=2, near_per_pair=2)
    b = select_targeted(ids, pairs, np.full(24, 0.5), target_pairs=(4, 7), random_per_pair=2, near_per_pair=2)
    assert a['complete'] and not b['complete']
    assert [r['id'] for r in a['rows'] if r['group'] == 'random'] == [r['id'] for r in b['rows'] if r['group'] == 'random']
    assert len({r['id'] for r in a['rows']}) == 8


def test_assignment_does_not_confounded_with_interleaved_strata():
    pairs = assign_pairs(64)
    for pair in (4, 7, 8, 9):
        assert set(np.flatnonzero(pairs == pair) % 4) == {0, 1, 2, 3}


def test_rejects_duplicate_or_invalid_data():
    with pytest.raises(ValueError):
        select_targeted([1, 1], [4, 4], [0., 0.])
    with pytest.raises(ValueError):
        select_targeted([1], [4], [np.nan])

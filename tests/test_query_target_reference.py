import pytest

from phc2d.workflows.physics.query_target_reference import classify_gap


def test_uncertain_reference_is_not_counted_as_closed():
    assert classify_gap(.001, .0001) == 'A'
    assert classify_gap(-.001, .0001) == 'B'
    assert classify_gap(-.0001, .0001) == 'C'
    assert classify_gap(.0002, .0001) == 'C'
    with pytest.raises(ValueError):
        classify_gap(0, -1)

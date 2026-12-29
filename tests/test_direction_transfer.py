import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.direction_transfer import combine, make_cells


def example():
    base = dict(add=np.ones(3, bool), targets=np.tile([.76,.80], (3,1)),
                parent=np.tile([.75,.81], (3,52,1)), original=np.tile([.74,.82], (3,2,8,1)))
    reverse = np.tile([.72,.84], (2,2,8,1))
    return base, reverse


def test_missing_reverse_keeps_original_without_extra_charge():
    base, rev = example()
    a, v, cost, _, _ = combine(base, [0,2], rev)
    for rule in a:
        np.testing.assert_array_equal(a[rule][1], [1,1])
        np.testing.assert_array_equal(v[rule][1],v["original"][1])
    assert cost["all_four"] == {"separate":472, "shared":236}
    assert cost["directed"]["shared"] == 236
    assert cost["shared"]["shared"] == cost["broad"]["shared"] == 204
    assert a["directed"][0].tolist() == [1,3]


@pytest.mark.parametrize("ids", [[1,1], [0,3], [1,0]])
def test_invalid_available_rows(ids):
    base, rev = example()
    with pytest.raises(ValueError):
        combine(base, ids, rev)


def test_original_pair_must_be_reproducible():
    with pytest.raises(ValueError, match="original edits"):
        make_cells(np.zeros((3,64,64),np.uint8),True,8)

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.edit_coverage import allocate, decompose, select


def test_single_eligible_receives_eight_even_if_the_other_is_predicted_better():
    enabled = np.array([[1, 1], [1, 1], [0, 1], [1, 0], [0, 0]], bool)
    scores = np.zeros((3, 5, 2))
    scores[2, 1, 1] = 1
    c = allocate(enabled, scores)
    np.testing.assert_array_equal(c["model16"], [[16, 0], [0, 16], [0, 8], [8, 0], [0, 0]])
    for v in c.values():
        np.testing.assert_array_equal(v.sum(1), [16, 16, 8, 8, 0])
    scores[0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        allocate(enabled, scores)


def test_reads_only_selected_frequencies_and_respects_last_sample():
    points = np.tile(np.arange(16), (4, 1))
    archive = np.full((4, 3, 16, 2), np.nan)
    archive[0, 1, :] = [.125, .875]
    archive[0, 1, 15] = [.25, .75]
    archive[1, 1:, :8] = [.125, .875]
    archive[2, 2, :8] = [.125, .875]
    c = np.array([[16, 0], [8, 8], [0, 8], [0, 0]])
    args = (np.full(4, .25), np.full(4, .5), c, points, lambda i, j, p: archive[i, j, p])
    np.testing.assert_array_equal(select(*args), [0, 1, 2, 0])
    c[2, 1] = 16
    with pytest.raises(ValueError):
        select(*args)
    c[0] = [16, 8]
    with pytest.raises(ValueError):
        select(*args)


def test_omission_and_selection_partition_regret_on_complete_rows():
    ref = dict(converged=np.array([[True]*3, [True]*3, [True, False, True]]),
               margin=np.array([[1, 2, 5], [2, 0, 4], [10, 20, 30]]))
    c = np.array([[16, 0], [0, 16], [0, 0]])
    assert decompose(ref, c, np.array([1, 0, 0])) == dict(omission=1.5, selection=1.)
    with pytest.raises(ValueError):
        decompose(ref, c, np.array([2, 0, 0]))

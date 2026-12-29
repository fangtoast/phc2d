import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.resolve_edits import extract, positions, summarize


def test_measurements_follow_coordinates_and_share_one_archived_point():
    grid = np.array([[.1, -.2], [.2, .3], [.4, -.3]])
    measured = grid[[2, 0]].astype(np.float32)
    v = np.array([[.31, .8], [.22, .6]])
    ids, points, pairs = positions(grid, measured, v, dict(lower_edge_k_index=1, upper_edge_k_index=0))
    assert ids == [2, 0]
    np.testing.assert_array_equal(points, grid[[2, 0, 1]])
    np.testing.assert_array_equal(pairs, [[0, 1], [2, 1]])
    result = {"bands": np.arange(30).reshape(3, 10)}
    np.testing.assert_array_equal(extract(result, pairs), [[7, 18], [27, 18]])


def test_missing_and_ambiguous_grid_positions_rejected():
    for grid in (np.zeros((2, 2)), np.array([[.1, .1], [.1+1e-10, .1]])):
        with pytest.raises(ValueError, match="coordinate"):
            positions(grid, np.array([[.1, .1]]), np.zeros((1, 2)), {})


def test_repeated_grid_points_match_archived_last_entry():
    grid = np.array([[0., 0.], [.1, .1], [0., 0.]])
    ids, _, _ = positions(grid, grid[:2], np.ones((2, 2)), dict(lower_edge_k_index=1, upper_edge_k_index=2))
    assert ids == [2, 1]


def test_stability_does_not_imply_negative_target_margin():
    trace = np.array([[.49, .51], [.4901, .5101], [.4902, .5102]])
    row = summarize(trace, .5, .0005)
    assert row["stable"] and not row["negative"]
    assert summarize(trace, .52, .0005)["negative"]
    assert not summarize(trace, .51022, .0005)["negative"]


def test_either_edge_can_break_a_window():
    trace = np.array([[.5, .55], [.501, .55], [.501, .55]])
    result = summarize(trace, .56, .0005)
    assert not result["stable"] and not result["negative"]
    with pytest.raises(ValueError):
        summarize(trace[:2], .56, .0005)

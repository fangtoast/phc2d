"""Check the boundary of the conditional repair count without running MPB."""

import numpy as np
import pytest

from phc2d.workflows.inverse.bandedit import replay_sites as replay


def test_missing_reference_cannot_be_certified_from_a_positive_sample():
    assert not replay.possible(-replay.TOL, None)
    assert replay.possible(-replay.TOL / 2, None)
    assert replay.possible(0.004, None)
    assert not replay.possible(0.004, (-0.001, 0.0001))
    assert not replay.possible(0.004, (0.0002, 0.0002))
    assert replay.possible(0.004, (0.00021, 0.0002))


def test_nonfinite_or_inconsistent_results_are_errors():
    for value, known in [
        (np.nan, None),
        (0.0, (1e-4, 0.0)),
        (0.1, (0.02, -1e-8)),
        (0.1, (np.inf, 0.1)),
    ]:
        with pytest.raises(ValueError):
            replay.possible(value, known)


def test_refuse_incomplete_and_corrupt_archive(tmp_path):
    root = tmp_path / "measurements"
    root.mkdir()
    target = tmp_path / "archive.zip"
    (root / "STOP.json").touch()
    with pytest.raises(ValueError, match="paused"):
        replay.build(tmp_path, target)
    assert not target.exists()
    with pytest.raises(ValueError, match="changed input"):
        replay.replay({"observations.npz": b"damaged"})

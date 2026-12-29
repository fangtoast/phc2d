import json

import numpy as np
import pytest

from phc2d.replay.sparse_parent import calibrate_parent, measure_parent, parent_grid


def test_parent_grid_matches_anchor_union():
    k = parent_grid(9, boundary=True)
    expected = {(i / 9, j / 9) for i in range(-4, 5) for j in range(-4, 5)}
    expected.update((x, y) for x in (0, -.5) for y in (0, -.5))
    assert set(map(tuple, k)) == expected and len(k) == 84
    np.testing.assert_array_equal(k[:81], parent_grid(9, boundary=False))


def test_fresh_measurement_only(tmp_path):
    def stage(mask, points, output, **kwargs):
        assert kwargs["k_workers"] == 2
        output.mkdir()
        stats = dict(resumed_count=0, failed_count=0, workers_resolved=2)
        (output / "worker_summary.json").write_text(json.dumps(stats))
        vals = np.tile([0., 1., 5.], (len(points), 1))
        vals[-1, 1] = 4.
        vals[0, 2] = 3.
        return vals, {}

    args = dict(mask=np.ones((4, 4)), output=tmp_path / "stage", side=3, boundary=True,
                resolution=16, lower_band=2, workers=2, solve_stage=stage)
    result = measure_parent(**args)
    assert result["center"] == 3.5 and result["points"] == 12
    with pytest.raises(FileExistsError):
        measure_parent(**args)


def test_shared_center_preserves_spectral_shape():
    torch = pytest.importorskip("torch")
    centers = torch.tensor([2., 1.])
    for shift in (0., 5.):
        proxy = torch.tensor([[[1., 3.], [2., 4.]], [[1., 4.], [3., 2.]]]) + shift
        adjusted = calibrate_parent(proxy, centers)
        torch.testing.assert_close((adjusted[..., 0].amax(-1) + adjusted[..., 1].amin(-1)) / 2, centers)
        torch.testing.assert_close(adjusted - proxy, (adjusted - proxy)[:, :1, :1].expand_as(proxy))
        with pytest.raises(ValueError):
            calibrate_parent(proxy, centers[:1])

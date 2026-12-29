import numpy as np
import pytest

from phc2d.query.f_eigen_teacher_audit import wavevector_metrics


def test_slope_uses_two_central_differences_and_masks_degeneracies():
    truth = np.tile(np.arange(1, 12, dtype=float), (9, 1))
    truth[6] += 0.02
    truth[5] -= 0.02
    truth[8] += 0.04
    truth[7] -= 0.04
    truth[4, 3] = truth[4, 2]
    pred = truth[:, :10].copy()
    velocity = np.tile([1.0, 2.0], (9, 10, 1))
    result = wavevector_metrics(truth, pred, velocity, 0.02)
    assert 3 not in result['eligible_bands'] and 4 not in result['eligible_bands']
    np.testing.assert_allclose(result['direction_cosines'], 1.0)
    assert result['boundary_max_abs_diff'] == 0


def test_frozen_weights_load_when_plane_wave_cutoff_changes():
    pytest.importorskip('torch')
    from phc2d.models.registry import build_model

    options = dict(input_shape=(16, 16), output_shape=(81, 4), width=8, depth=1, modes=(2, 2))
    source = build_model('hybrid_bloch_pwe_gl_v1', max_g2=4, **options)
    target = build_model('hybrid_bloch_pwe_gl_v1', max_g2=9, **options)
    target.load_state_dict(source.state_dict(), strict=True)


def test_half_step_inconsistency_masks_derivative_and_checks_time_reversal():
    truth = np.tile(np.arange(1, 12, dtype=float), (14, 1))
    truth[6] += 0.02; truth[5] -= 0.02
    truth[8] += 0.04; truth[7] -= 0.04
    truth[11] += 0.01; truth[10] -= 0.01
    truth[13] += 0.02; truth[12] -= 0.02
    truth[11, 1] += 0.1
    pred = truth[:, :10].copy()
    pred[9] = pred[4]
    velocity = np.tile([1.0, 2.0], (14, 10, 1))
    velocity[9] = -velocity[4]
    result = wavevector_metrics(truth, pred, velocity, 0.02)
    assert 2 not in result['eligible_bands']
    assert result['time_reversal']['frequency_max_abs_diff'] == 0
    assert result['time_reversal']['slope_odd_max_abs_diff'] == 0

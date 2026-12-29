import numpy as np

from phc2d.query.paired_validation import classify_reference, paired_gap_comparison, paired_speed_comparison, screening_noninferiority


def test_unknown_is_never_counted_as_closed():
    masks = classify_reference([[0.004, -0.002, 0.0001]], [[0.0001, 0.0001, 0.0001]])
    assert masks['narrow'].tolist() == [[True, False, False]]
    assert masks['closed'].tolist() == [[False, True, False]]
    assert masks['unknown'].tolist() == [[False, False, True]]
    assert classify_reference([[float('nan')]], [[float('nan')]])['unknown'][0, 0]


def test_paired_rates_use_same_mother_and_guard_small_samples():
    truth = np.array([[0.004, -0.01], [0.003, -0.01]])
    uncertainty = np.full_like(truth, 1e-4)
    baseline = np.array([[[0.003, -0.02], [-0.001, -0.01]]])
    candidate = np.array([[[0.003, -0.02], [0.001, -0.01]]])
    result = paired_gap_comparison(candidate, baseline, truth, uncertainty, resamples=100, seed=4)
    assert result['narrow']['difference'] == 0.5
    assert result['closed']['difference'] == 0
    assert not result['assessable'] and result['noninferiority_passed'] is None
    gate = screening_noninferiority(result, result, min_narrow_mothers=2, min_closed_mothers=2)
    assert gate['assessable'] and gate['noninferiority_passed']


def test_speedup_bootstraps_paired_structures():
    candidate = np.full((3, 5), 0.1)
    baseline = np.full((3, 5), 0.3)
    result = paired_speed_comparison(candidate, baseline, resamples=50)
    assert np.isclose(result['median_speedup'], 3) and result['twofold_target_met']


def test_batched_bootstrap_matches_direct_paired_resampling():
    rng = np.random.default_rng(4)
    truth = np.tile([.003, -.01], (5, 1))
    uncertainty = np.full_like(truth, .0001)
    baseline = rng.normal(size=(3, 5, 2))
    candidate = rng.normal(size=(3, 5, 2))
    result = paired_gap_comparison(candidate, baseline, truth, uncertainty, resamples=50, seed=19)
    rng = np.random.default_rng(19)
    differences = []
    for _ in range(50):
        idx = rng.integers(0, 5, size=5)
        differences.append(((candidate[:, idx, 0] > 0).astype(int)-(baseline[:, idx, 0] > 0).astype(int)).mean())
    assert np.isclose(result['narrow']['one_sided_95_lower'], np.quantile(differences, .05))

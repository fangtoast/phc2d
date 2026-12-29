import numpy as np

from phc2d.query.targeted_metrics import candidate_gap_omission, paired_omission_improvement


def test_gap_omission_uses_independent_same_point_mpb_values():
    bands = np.array([[1., 1.2], [1.05, 1.3]])
    result = candidate_gap_omission(.1, bands, 1)
    assert np.isclose(result['sampled_gap'], .15)
    assert np.isclose(result['omission_overestimate'], .05)
    assert candidate_gap_omission(.2, bands, 1)['sampled_better_than_reference']


def test_paired_bootstrap_preserves_seed_and_mother_pairing():
    baseline = np.full((3, 10), .1)
    candidate = np.full((3, 10), .08)
    result = paired_omission_improvement(baseline, candidate, resamples=50)
    assert result['target_met'] and result['paired_95_interval'][0] > 0
    assert paired_omission_improvement(baseline*0, candidate*0, resamples=10)['target_met'] is None

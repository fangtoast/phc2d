import numpy as np

from phc2d.query.enrichment_power import plan_enrichment


def test_zero_pilot_discordance_does_not_claim_zero_samples_needed():
    result = plan_enrichment(np.ones(100, dtype=bool), np.ones(100, dtype=bool), development_mothers=200)
    assert result['discordant_mothers'] == 0
    assert result['discordance_upper'] > 0 and result['required_events'] > 0
    assert 512 <= result['target_mothers'] <= 768


def test_observed_difference_beyond_margin_is_not_claimed_powered():
    result = plan_enrichment([False]*10, [True]*10, development_mothers=20)
    assert result['required_mothers'] is None and not result['power_target_within_cap']

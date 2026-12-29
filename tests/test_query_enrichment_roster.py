import numpy as np

from phc2d.query.enrichment_roster import select_enrichment


def test_frozen_order_random_exclusion_and_positive_precedence():
    gaps = np.full((8, 9), -.02)
    gaps[:4, 0] = .005
    gaps[2, 1] = -.001  # Positive takes precedence even when near closure also occurs.
    gaps[4:7, 0] = -.001
    reserved = np.array([True, False, False, False, False, False, False, False])
    result = select_enrichment(gaps, reserved, target_size=4, near_fraction=.25)
    assert result['complete'] and result['positive_indices'] == [1, 2, 3]
    assert result['near_indices'] == [4]
    short = select_enrichment(gaps, reserved, target_size=4, max_candidates=2)
    assert not short['complete'] and short['screened'] == 2

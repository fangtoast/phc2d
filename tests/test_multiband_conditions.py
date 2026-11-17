import numpy as np
import pytest
from phc2d.data.target_specs import InverseTargetSpec
from phc2d.inverse.multiband_conditions import encode_bandgap_target, positive_gap_records


def test_optional_conditions_and_adjacent_bands():
    target = InverseTargetSpec(target_id='b4', objective_type='target_frequency_gap',
                               band_indices=(4, 5), target_frequency=.57)
    a = encode_bandgap_target(None, num_bands=10)
    b = encode_bandgap_target(target, num_bands=10)
    assert a.shape == b.shape == (13,) and not a.any()
    assert b[3] == 1 and b[10] == 1 and b[12] == 0
    invalid = InverseTargetSpec(target_id='bad', objective_type='maximize_complete_gap', band_indices=(2, 4))
    with pytest.raises(ValueError):
        encode_bandgap_target(invalid, num_bands=10)


def test_extracts_all_sampled_bz_gaps():
    bands = np.array([[[.1,.3,.4],[.2,.31,.5]], [[.1,.2,.3],[.19,.21,.31]]])
    rows = positive_gap_records(bands, min_width=.02)
    assert [(r['sample_index'],r['lower_band']) for r in rows] == [(0,1),(0,2),(1,2)]
    with pytest.raises(ValueError):
        positive_gap_records(np.array([[[.2,.1]]]))


def test_mixed_unconditional_and_multiband_batch():
    from phc2d.inverse.multiband_conditions import encode_bandgap_targets
    target = InverseTargetSpec(target_id='b2', objective_type='target_frequency_gap',
                               band_indices=(2, 3), target_frequency=.42)
    encoded = encode_bandgap_targets([None, target], num_bands=10)
    assert encoded.shape == (2, 13)
    assert not encoded[0].any()
    assert encoded[1, 1] == 1 and encoded[1, 10] == 1
    assert encode_bandgap_targets([], num_bands=10).shape == (0, 13)

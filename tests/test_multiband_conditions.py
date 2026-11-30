import numpy as np
import pytest
from phc2d.data.target_specs import InverseTargetSpec
from phc2d.inverse.generative.band_conditions import encode_bandgap_target, positive_gap_records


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
    from phc2d.inverse.generative.band_conditions import encode_bandgap_targets
    target = InverseTargetSpec(target_id='b2', objective_type='target_frequency_gap',
                               band_indices=(2, 3), target_frequency=.42)
    encoded = encode_bandgap_targets([None, target], num_bands=10)
    assert encoded.shape == (2, 13)
    assert not encoded[0].any()
    assert encoded[1, 1] == 1 and encoded[1, 10] == 1
    assert encode_bandgap_targets([], num_bands=10).shape == (0, 13)


def test_multiband_sampling_respects_split_and_positive_gap():
    from phc2d.inverse.generative.band_conditions import sample_multiband_conditions
    bands = np.array([[[.1, .3, .4], [.2, .31, .5]],
                      [[.1, .2, .3], [.19, .21, .31]],
                      [[.1, .5, .6], [.2, .51, .7]]])
    indices, conditions = sample_multiband_conditions(
        bands, np.array([0, 1]), count=100, rng=np.random.default_rng(42), min_width=.02)
    assert set(indices) <= {0, 1}
    for index, condition in zip(indices, conditions):
        pair = np.argmax(condition[:2])
        frequency = condition[2]
        assert bands[index, :, pair].max() < frequency < bands[index, :, pair + 1].min()
        assert condition[3] == 1
    assert set(np.argmax(conditions[:, :2], axis=1)) == {0, 1}


def test_multiband_condition_reaches_trainable_model():
    torch = pytest.importorskip('torch')
    from phc2d.inverse.generative.conditional_diffusion import multiband_training_step
    from phc2d.inverse.generative.diffusion import DiffusionModel, NoiseScheduler
    model = DiffusionModel({'model_params': {'input_shape': [1, 8, 8],
                            'condition_dim': 6, 'base_channels': 8, 'depth': 1,
                            'time_embedding_dim': 16, 'use_attention': False}}).to('cpu')
    scheduler = NoiseScheduler(num_train_timesteps=4, torch=torch)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    masks = np.zeros((2, 8, 8), dtype=np.uint8)
    bands = np.array([[[.1, .3, .4], [.2, .31, .5]],
                      [[.1, .2, .3], [.19, .21, .31]]])
    before = [p.detach().clone() for p in model.parameters()]
    loss, indices = multiband_training_step(model, scheduler, optimizer, masks, bands,
        np.array([0]), batch_size=2, rng=np.random.default_rng(7), device='cpu')
    assert np.isfinite(loss) and set(indices) == {0}
    assert any(not torch.equal(a, b) for a, b in zip(before, model.parameters()))


def test_cached_pool_balances_pairs_and_stays_in_split():
    from phc2d.inverse.generative.band_conditions import BalancedGapPool
    bands = np.array([[[.1, .3, .4], [.2, .31, .5]],
                      [[.1, .2, .3], [.19, .21, .31]],
                      [[.1, .5, .6], [.2, .51, .7]]])
    pool = BalancedGapPool(bands, np.array([0, 1]), min_width=.02)
    indices, conditions = pool.sample(1000, np.random.default_rng(17))
    assert set(indices) == {0, 1}
    assert 400 < conditions[:, 0].sum() < 600
    assert np.all(conditions[:, 3] == 1)


def test_cached_pool_balances_seed_neighborhoods():
    from phc2d.inverse.generative.band_conditions import BalancedGapPool
    bands = np.tile(np.array([[[.1, .4], [.2, .41]]]), (100, 1, 1))
    groups = np.array(["a"] * 90 + ["b"] * 10)
    pool = BalancedGapPool(bands, np.arange(100), groups=groups)
    indices, _ = pool.sample(1000, np.random.default_rng(3))
    assert 400 < np.count_nonzero(indices >= 90) < 600


def test_dense_edge_bounds_prevent_sampling_stale_coarse_gaps():
    from phc2d.inverse.generative.band_conditions import BalancedGapPool
    bands = np.tile(np.array([[[.1, .4], [.2, .41]]]), (2, 1, 1))
    lower = np.array([[.2], [.2]])
    upper = np.array([[.4], [.19]])
    pool = BalancedGapPool(bands, np.array([0, 1]), edge_bounds=(lower, upper))
    indices, _ = pool.sample(50, np.random.default_rng(4))
    assert set(indices) == {0}
def test_frozen_target_sampling_respects_split_and_margin():
    from phc2d.inverse.generative.band_conditions import BalancedGapPool
    bands = np.tile(np.array([.1, .3, .5])[None, None, :], (4, 2, 1))
    pool = BalancedGapPool(bands, np.array([0, 1]), groups=np.array(['a', 'b', 'c', 'd']))
    indices, conditions = pool.sample_targets(100, np.random.default_rng(42), [.2, .4], margin=.001)
    assert set(indices) <= {0, 1}
    assert set(np.argmax(conditions[:, :2], axis=1)) == {0, 1}
    np.testing.assert_allclose(conditions[:, 2], np.where(conditions[:, 0] == 1, .2, .4))
    with pytest.raises(ValueError, match='no positive samples'):
        pool.sample_targets(1, np.random.default_rng(2), [.8, .4], margin=.001)

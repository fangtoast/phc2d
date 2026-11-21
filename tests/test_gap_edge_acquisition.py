import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.inverse.gap_active_replay import select_candidates
from phc2d.inverse.gap_edge_acquisition import prepare
from phc2d.models.band_cnn import build_lifted_cnn


def test_acquisition_freezes_shared_predictions_and_rejects_changed_training_data(tmp_path):
    torch = pytest.importorskip('torch')
    pool = tmp_path / 'pool'; pool.mkdir()
    training = tmp_path / 'training'; training.mkdir()
    model_run = tmp_path / 'model'; model_run.mkdir()
    rng = np.random.default_rng(4)
    masks = rng.integers(0, 2, (12, 16, 16), dtype=np.uint8)
    np.savez(pool / 'candidates.npz', binary_mask=masks)
    (pool / 'manifest.json').write_text(json.dumps({'candidate_sha256': file_sha256(pool / 'candidates.npz'),
                                                   'candidates': [{} for _ in masks]}))
    np.savez(training / 'pool.npz', binary_mask=masks, lower=np.zeros((12, 2)), upper=np.ones((12, 2)))
    training_hash = file_sha256(training / 'pool.npz')
    (training / 'manifest.json').write_text(json.dumps({'pool_sha256': training_hash}))
    (model_run / 'results.json').write_text(json.dumps({'pool_sha256': training_hash, 'model_kind': 'lifted_cnn',
                                                       'rounds': 1}))
    for member in range(3):
        torch.manual_seed(member)
        model = build_lifted_cnn(input_shape=(1, 8, 8), output_shape=(2, 2), channels=32)
        torch.save(model.state_dict(), model_run / f'round_01_member_{member}.pt')
    result = prepare(pool, training, model_run, tmp_path / 'out', band=2, frequencies=(.2, .7),
                     seed=8, batch_size=4, device='cpu')
    assert set(result['arms']) == {'random', 'target_0', 'target_1'}
    assert all(len(set(arm)) == 4 for arm in result['arms'].values())
    with np.load(tmp_path / 'out' / 'selected.npz') as selected, \
            np.load(tmp_path / 'out' / 'predictions.npz') as predicted:
        np.testing.assert_array_equal(selected['binary_mask'], masks[selected['pool_index']])
        for i, frequency in enumerate((.2, .7)):
            expected = select_candidates(predicted['predictions'], np.arange(12), strategy='target',
                                         batch_size=4, rng=np.random.default_rng(9), targets=[(2, frequency)])
            np.testing.assert_array_equal(result['arms'][f'target_{i}'], expected)
    np.savez(training / 'pool.npz', binary_mask=masks[:1], lower=np.zeros((1, 2)), upper=np.ones((1, 2)))
    with pytest.raises(ValueError, match='identity'):
        prepare(pool, training, model_run, tmp_path / 'invalid', band=2, frequencies=(.2,),
                seed=8, batch_size=4, device='cpu')
    assert not (tmp_path / 'invalid').exists()

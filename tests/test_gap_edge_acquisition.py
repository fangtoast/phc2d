import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.models.band_cnn import build_lifted_cnn
from phc2d.models.full_cell_convnext import build_convnext_band_v1
from phc2d.workflows.inverse.active_learning.edge_acquisition import prepare
from phc2d.workflows.inverse.active_learning.edge_comparison import run, select_candidates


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


def test_convnext_checkpoint_is_scored_with_its_registered_architecture(tmp_path):
    torch = pytest.importorskip('torch')
    pool = tmp_path / 'pool'; pool.mkdir()
    training = tmp_path / 'training'; training.mkdir()
    model_run = tmp_path / 'model'; model_run.mkdir()
    masks = np.random.default_rng(5).integers(0, 2, (8, 32, 32), dtype=np.uint8)
    np.savez(pool / 'candidates.npz', binary_mask=masks)
    (pool / 'manifest.json').write_text(json.dumps({'candidate_sha256': file_sha256(pool / 'candidates.npz'),
                                                   'candidates': [{} for _ in masks]}))
    np.savez(training / 'pool.npz', binary_mask=masks, lower=np.zeros((8, 2)), upper=np.ones((8, 2)))
    training_hash = file_sha256(training / 'pool.npz')
    (training / 'manifest.json').write_text(json.dumps({'pool_sha256': training_hash}))
    (model_run / 'results.json').write_text(json.dumps({'pool_sha256': training_hash, 'model_kind': 'convnext',
                                                       'rounds': 1}))
    for member in range(3):
        model = build_convnext_band_v1(input_shape=(1, 16, 16), output_shape=(2, 2),
            stage_dims=(24, 48, 96), stage_depths=(1, 1, 2), stem_stride=2, drop_path=0., dropout=0.)
        torch.save(model.state_dict(), model_run / f'round_01_member_{member}.pt')
    result = prepare(pool, training, model_run, tmp_path / 'out', band=1, frequencies=(.3, .5),
                     seed=9, batch_size=4, device='cpu')
    assert result['model_kind'] == 'convnext'
    with np.load(tmp_path / 'out' / 'predictions.npz') as data:
        assert data['predictions'].shape == (3, 8, 2, 2)
        assert np.isfinite(data['predictions']).all()


def test_global_local_training_and_frozen_acquisition_agree(tmp_path):
    pytest.importorskip('torch')
    training = tmp_path / 'training'
    training.mkdir()
    pool = tmp_path / 'pool'
    pool.mkdir()
    rng = np.random.default_rng(14)
    masks = rng.integers(0, 2, (16, 20, 24), dtype=np.uint8)
    lower = rng.uniform(.2, .6, size=(len(masks), 3)).astype(np.float32)
    np.savez(training / 'pool.npz', binary_mask=masks, lower=lower, upper=lower + .01,
             split=['initial'] * 4 + ['pool'] * 8 + ['validation'] * 4,
             source_row=np.arange(len(masks)))
    (training / 'manifest.json').write_text(json.dumps({
        'pool_sha256': file_sha256(training / 'pool.npz'), 'geometry': 'test'}))
    model_run = tmp_path / 'model'
    fitted = run(training, model_run, strategy='target', seed=4, rounds=1, batch_size=4,
                 epochs=1, device='cpu', model_kind='global_local_edge_v1', targets=[(2, .4)])

    np.savez(pool / 'candidates.npz', binary_mask=masks)
    (pool / 'manifest.json').write_text(json.dumps({
        'candidate_sha256': file_sha256(pool / 'candidates.npz'), 'candidates': [{} for _ in masks]}))
    output = tmp_path / 'selection'
    selection = prepare(pool, training, model_run, output, band=2, frequencies=(.4, .45),
                        seed=8, batch_size=4, device='cpu')
    assert fitted['model_kind'] == selection['model_kind'] == 'global_local_edge_v1'
    assert selection['checkpoint_sha256'] == [
        file_sha256(model_run / f'round_01_member_{member}.pt') for member in range(3)]
    with np.load(model_run / 'round_01_predictions.npz') as saved, np.load(output / 'predictions.npz') as replay:
        predicted = replay['predictions']
        assert predicted.shape == (3, len(masks), 3, 2)
        assert np.isfinite(predicted).all()
        np.testing.assert_allclose(predicted, saved['predictions'], rtol=1e-6, atol=1e-7)
    for i, frequency in enumerate((.4, .45)):
        expected = select_candidates(predicted, np.arange(len(masks)), strategy='target', batch_size=4,
                                     rng=np.random.default_rng(9), targets=[(2, frequency)])
        np.testing.assert_array_equal(selection['arms'][f'target_{i}'], expected)

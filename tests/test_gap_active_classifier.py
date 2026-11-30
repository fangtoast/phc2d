import json
import numpy as np
import pytest
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.inverse.active_learning.classifier_comparison import run, select


def test_selection_is_label_free_and_disjoint():
    p = np.random.default_rng(9).random((3, 40)); ids = np.arange(8, 40)
    for strategy in ('random', 'target', 'uncertainty'):
        a = select(p, ids, strategy=strategy, batch_size=8, rng=np.random.default_rng(1))
        b = select(p, ids, strategy=strategy, batch_size=8, rng=np.random.default_rng(1))
        assert len(set(a)) == 8 and set(a).issubset(ids)
        np.testing.assert_array_equal(a, b)


def test_classification_replay_keeps_validation_hidden(tmp_path):
    pytest.importorskip('torch')
    rng = np.random.default_rng(4); masks = rng.integers(0, 2, (16, 16, 16), dtype=np.uint8)
    split = np.array(['initial'] * 4 + ['pool'] * 8 + ['validation'] * 4)
    low = np.full((16, 2), .4); high = np.full((16, 2), .5)
    np.savez(tmp_path / 'pool.npz', binary_mask=masks, lower=low, upper=high, split=split,
             group=np.array([str(i) for i in range(16)]))
    (tmp_path / 'manifest.json').write_text(json.dumps({'pool_sha256': file_sha256(tmp_path / 'pool.npz'), 'geometry': 'test'}))
    result = run(tmp_path, tmp_path / 'result', strategy='target', seed=4, band=1, frequency=.46,
                 rounds=2, batch_size=4, epochs=1, device='cpu', model_kind='lifted_cnn')
    chosen = sum((x['selected_pool_indices'] for x in result['history']), [])
    assert set(chosen) == set(range(4, 12))
    assert result['history'][0]['coarse_hits'] == 4
    with np.load(tmp_path / 'result/round_01_predictions.npz') as z:
        assert z['probabilities'].shape == (3, 16)

    other = run(tmp_path, tmp_path / 'convnext', strategy='random', seed=4, band=1, frequency=.46,
                rounds=1, batch_size=4, epochs=1, device='cpu', model_kind='convnext')
    assert other['model_kind'] == 'convnext'


def test_positive_gap_mode_and_group_isolation(tmp_path):
    pytest.importorskip('torch')
    rng = np.random.default_rng(11)
    masks = rng.integers(0, 2, (12, 16, 16), dtype=np.uint8)
    split = np.array(['initial'] * 4 + ['pool'] * 4 + ['validation'] * 4)
    lower, upper = np.full((12, 1), .6), np.full((12, 1), .7)
    groups = np.array([str(i) for i in range(12)])
    np.savez(tmp_path / 'pool.npz', binary_mask=masks, lower=lower, upper=upper,
             split=split, group=groups)
    manifest = {'pool_sha256': file_sha256(tmp_path / 'pool.npz'), 'geometry': 'test'}
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest))
    result = run(tmp_path, tmp_path / 'gap', strategy='random', seed=5, band=1, frequency=None,
                 rounds=1, batch_size=4, epochs=1, device='cpu', model_kind='lifted_cnn',
                 target_mode='positive_gap')
    assert result['classifier'] == 'positive_gap'
    assert result['history'][0]['coarse_hits'] == 4
    groups[4] = groups[0]
    np.savez(tmp_path / 'pool.npz', binary_mask=masks, lower=lower, upper=upper,
             split=split, group=groups)
    manifest['pool_sha256'] = file_sha256(tmp_path / 'pool.npz')
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='lineage group crosses'):
        run(tmp_path, tmp_path / 'leak', strategy='random', seed=5, band=1, frequency=None,
            rounds=1, batch_size=4, epochs=1, device='cpu', model_kind='lifted_cnn',
            target_mode='positive_gap')

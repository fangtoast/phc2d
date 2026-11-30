import numpy as np
import pytest
from phc2d.workflows.inverse.active_learning.pwe_proposals import optimize


def test_pwe_search_returns_finite_binary_proposals():
    pytest.importorskip('torch')
    masks = np.random.default_rng(3).integers(0, 2, (2, 16, 16), dtype=np.uint8)
    out, metrics = optimize(masks, lower_band=1, target_frequency=.3, target_gap=.01,
        cutoff=1, k_grid_side=3, steps=2, learning_rate=.05, binary_penalty=.05, tv_penalty=.002, device='cpu')
    assert out.shape == masks.shape and np.isin(out, (0, 1)).all()
    assert np.isfinite(metrics['initial_edges']).all() and np.isfinite(metrics['binary_edges']).all()


def test_straight_through_uses_binary_forward_and_updates_logits(monkeypatch):
    torch = pytest.importorskip('torch')
    from phc2d.workflows.inverse.active_learning import pwe_proposals as search

    active = []
    class ToyOperator:
        def __init__(self, *args, **kwargs):
            pass

        def evaluate(self, fraction):
            if torch.is_grad_enabled():
                active.append(fraction.detach().clone())
            mean = fraction.mean(dim=(1, 2))
            return (torch.stack((mean, mean + .1), dim=1),)

    monkeypatch.setattr(search, 'BlochEdgeOperator', ToyOperator)
    masks = np.zeros((1, 8, 8), dtype=np.uint8)
    kwargs = dict(lower_band=1, target_frequency=.9, target_gap=.01, cutoff=1,
                  k_grid_side=3, steps=1, learning_rate=3., binary_penalty=0.,
                  tv_penalty=0., device='cpu')
    out, _ = search.optimize(masks, projection_mode='straight_through', **kwargs)
    assert len(active) == 1 and torch.all((active[0] == 0) | (active[0] == 1))
    assert np.all(out == 1)
    active.clear()
    search.optimize(masks, **kwargs)
    assert torch.all((active[0] > 0) & (active[0] < 1))
    with pytest.raises(ValueError, match='invalid binary masks'):
        search.optimize(masks, projection_mode='unknown', **kwargs)


def test_frozen_parent_split_is_retained_and_not_inferred(tmp_path):
    import json
    import torch
    from phc2d.data.full_cell_hashing import hash_raster_content
    from phc2d.data.full_cell_mixed import file_sha256
    from phc2d.workflows.inverse.active_learning.pwe_proposals import generate
    pool, parents = tmp_path / 'pool', tmp_path / 'parents'; pool.mkdir(); parents.mkdir()
    masks = np.random.default_rng(7).integers(0, 2, (1, 16, 16), dtype=np.uint8)
    np.savez(pool / 'candidates.npz', binary_mask=masks)
    row = {'seed': 17, 'group': 'field_seed:17', 'split': 'test',
           'mask_key': hash_raster_content(masks[0], material_kind='binary')}
    (pool / 'manifest.json').write_text(json.dumps({'schema': 'phc2d.frozen_field_candidates.v1',
        'candidate_sha256': file_sha256(pool / 'candidates.npz'), 'candidates': [row]}))
    np.savez(parents / 'parents.npz', binary_mask=masks, pool_index=[0])
    (parents / 'selection.json').write_text(json.dumps({'pool_sha256': file_sha256(pool / 'candidates.npz'),
        'parents_sha256': file_sha256(parents / 'parents.npz'), 'pool_indices': [0],
        'pool_manifest_sha256': file_sha256(pool / 'manifest.json')}))
    r = generate(pool, parents, tmp_path / 'out', lower_band=1, target_frequency=.3,
        target_gap=.01, cutoff=1, k_grid_side=3, steps=1, learning_rate=.05,
        binary_penalty=.05, tv_penalty=.002, device='cpu', preserve_frozen_split=True)
    assert r['candidates'][0]['split'] == 'test'
    assert r['candidates'][0]['group'] == 'field_seed:17'
    assert r['parent_manifest_sha256'] == file_sha256(pool / 'manifest.json')

    (pool / 'manifest.json').write_text((pool / 'manifest.json').read_text() + ' ')
    with pytest.raises(ValueError, match='frozen source manifest identity'):
        generate(pool, parents, tmp_path / 'bad', lower_band=1, target_frequency=.3,
            target_gap=.01, cutoff=1, k_grid_side=3, steps=1, learning_rate=.05,
            binary_penalty=.05, tv_penalty=.002, device='cpu', preserve_frozen_split=True)


def test_archived_parent_lineage_is_retained_and_test_split_is_rejected(tmp_path, monkeypatch):
    import json
    from phc2d.data.full_cell_hashing import hash_raster_content
    from phc2d.data.full_cell_mixed import file_sha256
    from phc2d.workflows.inverse.active_learning import pwe_proposals as search

    pool, parents = tmp_path / 'pool', tmp_path / 'parents'
    pool.mkdir(); parents.mkdir()
    masks = np.random.default_rng(9).integers(0, 2, (1, 8, 8), dtype=np.uint8)
    np.savez(pool / 'candidates.npz', binary_mask=masks)
    parent = {'source': 'F50', 'source_row': 42, 'split': 'development',
              'mask_key': hash_raster_content(masks[0], material_kind='binary')}
    manifest = {'candidate_sha256': file_sha256(pool / 'candidates.npz'), 'candidates': [parent]}
    (pool / 'manifest.json').write_text(json.dumps(manifest))
    np.savez(parents / 'parents.npz', binary_mask=masks, pool_index=[0])
    (parents / 'selection.json').write_text(json.dumps({'pool_sha256': manifest['candidate_sha256'],
        'parents_sha256': file_sha256(parents / 'parents.npz'), 'pool_indices': [0]}))
    monkeypatch.setattr(search, 'optimize', lambda masks, **kwargs: (masks, {}))
    kwargs = dict(lower_band=5, target_frequency=.64, target_gap=.01, cutoff=1,
                  k_grid_side=3, steps=1, learning_rate=.05, binary_penalty=.05,
                  tv_penalty=.002, device='cpu')
    result = search.generate(pool, parents, tmp_path / 'out', projection_mode='straight_through', **kwargs)
    row = result['candidates'][0]
    assert result['settings']['projection_mode'] == 'straight_through'
    assert (row['source'], row['source_row'], row['group'], row['split']) == ('F50', 42, 'F50:42', 'development')
    parent['split'] = 'test'
    (pool / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='development parents'):
        search.generate(pool, parents, tmp_path / 'bad', **kwargs)

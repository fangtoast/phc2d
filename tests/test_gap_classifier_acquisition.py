import json
import numpy as np
import pytest
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.inverse.active_learning.classifier_acquisition import prepare
from phc2d.models.full_cell_convnext import build_convnext_band_v1


def test_frozen_acquisition_uses_only_pool_and_checkpoint_identity(tmp_path):
    torch = pytest.importorskip('torch')
    pool = tmp_path / 'pool'; pool.mkdir()
    masks = np.random.default_rng(4).integers(0, 2, (12, 16, 16), dtype=np.uint8)
    np.savez(pool / 'candidates.npz', binary_mask=masks)
    (pool / 'manifest.json').write_text(json.dumps({'candidate_sha256': file_sha256(pool / 'candidates.npz'),
                                                   'candidates': [{} for _ in masks]}))
    model = build_convnext_band_v1(input_shape=(1, 8, 8), output_shape=(1, 1), stage_dims=(24, 48, 96),
                                   stage_depths=(1, 1, 2), stem_stride=2, drop_path=0., dropout=0.)
    checkpoint = tmp_path / 'model.pt'; torch.save(model.state_dict(), checkpoint)
    result = prepare(pool, (checkpoint,), tmp_path / 'out', seed=8, batch_size=4, device='cpu')
    assert len(result['random']) == len(result['target']) == 4
    assert len(set(result['union_pool_indices'])) == len(result['union_pool_indices'])
    with np.load(tmp_path / 'out/selected.npz') as z:
        np.testing.assert_array_equal(z['binary_mask'], masks[z['pool_index']])

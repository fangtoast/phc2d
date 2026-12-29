import hashlib
import numpy as np
import pytest

torch = pytest.importorskip('torch')
from phc2d.models.band.factorized_operator import build_global_local_band_operator_v1
from phc2d.query.derivative_supervision import load_supervision, masked_regression_loss, query_frequency_slopes


def test_batched_query_and_pointwise_derivatives():
    torch.manual_seed(2)
    model = build_global_local_band_operator_v1(input_shape=(8, 8), output_shape=(3, 3), width=4,
                                                depth=1, modes=(2, 2), norm_groups=2,
                                                head_kind='k_conditioned', drop_path=0, dropout=0).double().eval()
    for module in model.modules():
        if hasattr(module, 'core'):
            module.core.data = module.core.data.to(torch.cdouble)
    images = torch.rand((2, 8, 8), dtype=torch.double)
    points = torch.tensor([[[0.1, 0.2], [0.22, -0.1]], [[-0.2, 0.13], [0.31, 0.21]]], dtype=torch.double)
    batched = model(images, k_points=points)
    torch.testing.assert_close(batched, model.head(model.encode_structure(images), points))
    separate = torch.cat([model(images[i:i+1], k_points=points[i]) for i in range(2)])
    torch.testing.assert_close(batched, separate)
    scale = torch.tensor([0.3, 0.5, 0.7], dtype=torch.double)
    slopes = query_frequency_slopes(model, images, points, scale, create_graph=True)
    assert slopes.shape == (2, 2, 3, 2)
    h = 1e-5
    for axis in range(2):
        delta = torch.zeros_like(points); delta[..., axis] = h
        finite = (model(images, k_points=points + delta) - model(images, k_points=points - delta)) * scale / (2 * h)
        torch.testing.assert_close(slopes[..., axis], finite, rtol=1e-5, atol=1e-6)
    slopes.square().mean().backward()
    assert any(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters())


def test_masked_loss_excludes_nan_and_scales_each_band():
    pred = torch.tensor([[[1.0, 3.0], [5.0, 7.0]]], requires_grad=True)
    truth = torch.tensor([[[0.0, float('nan')], [3.0, 1.0]]])
    valid = torch.tensor([[[True, True], [True, False]]])
    loss = masked_regression_loss(pred, truth, valid, torch.tensor([1.0, 2.0]))
    torch.testing.assert_close(loss, torch.tensor(2.5))
    loss.backward()
    assert torch.isfinite(pred.grad).all() and pred.grad[0, 0, 1] == 0 and pred.grad[0, 1, 1] == 0


def test_supervision_alignment_rejects_nontraining_geometry(tmp_path):
    path = tmp_path / 'labels.npz'
    np.savez(path, cell_ids=np.array([7, 3]), k_points=np.zeros((2, 2, 2)),
             frequency=np.ones((2, 2, 3)), frequency_mask=np.ones((2, 2, 3), dtype=bool),
             slopes=np.zeros((2, 2, 3, 2)), slope_mask=np.ones((2, 2, 3, 2), dtype=bool),
             dataset_sha256=np.array('dataset-id'))
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    aligned = load_supervision(path, [3, 5, 7], 'dataset-id', sha)
    np.testing.assert_array_equal(aligned['present'], [True, False, True])
    assert np.isnan(aligned['frequency'][1]).all()
    with pytest.raises(ValueError, match='training'):
        load_supervision(path, [3, 5], 'dataset-id', sha)

"""Create a cached per-geometry predictor with query accounting."""
from __future__ import annotations

import numpy as np

from phc2d.query.cached_oracles import ContinuousBandOracle
from phc2d.query.comparison import PeriodicInterpolator
from phc2d.query.targeted_pipeline import CountingPredictor
from phc2d.workflows.physics.query_coarse import coarse_grid


def make_query_predictor(frozen, image):
    """Create fixed-cubic or continuous physical-frequency predictor."""
    import torch

    model, mean, std, kind = (frozen[key] for key in ('model', 'mean', 'std', 'kind'))
    if kind == 'dense':
        x = torch.as_tensor(np.asarray(image)[None], dtype=torch.float32, device='cuda')
        with torch.no_grad():
            grid = (model(x)*torch.as_tensor(std, device='cuda')+torch.as_tensor(mean, device='cuda'))[0].cpu().numpy()
        predict = PeriodicInterpolator(coarse_grid(), grid, kind='cubic')

        def gradient(point, band):
            q, h = np.asarray(point, dtype=float), 1e-4
            offsets = np.asarray([[h, 0], [-h, 0], [0, h], [0, -h]])
            f = predict(np.vstack((q, q+offsets)))[:, band-1]
            return float(f[0]), np.asarray([(f[1]-f[2])/(2*h), (f[3]-f[4])/(2*h)])

        def batch_gradient(points, bands):
            q, h = np.asarray(points, dtype=float), 1e-4
            offsets = np.asarray([[h, 0], [-h, 0], [0, h], [0, -h]])
            base = predict(q)
            shifted = predict((q[:, None, :]+offsets[None, :, :]).reshape(-1, 2)).reshape(len(q), 4, 10)
            idx = np.asarray(bands, dtype=int)-1
            picked = shifted[np.arange(len(q))[:, None], np.arange(4)[None, :], idx[:, None]]
            return base[np.arange(len(q)), idx], np.stack(((picked[:, 0]-picked[:, 1])/(2*h),
                                                           (picked[:, 2]-picked[:, 3])/(2*h)), axis=1)
    elif kind == 'k_conditioned':
        oracle = ContinuousBandOracle(model, image, mean, std)
        predict, gradient, batch_gradient = oracle.frequencies, oracle.frequency_and_gradient, oracle.frequencies_and_gradients
    else:
        raise ValueError('unsupported query head')
    return CountingPredictor(predict, gradient, gradient_frequency_points=5 if kind == 'dense' else 1,
                             batch_gradient=batch_gradient)

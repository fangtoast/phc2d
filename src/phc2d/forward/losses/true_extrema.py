"""Supervise sampled frequencies at MPB's actual upper and lower band extrema."""

def true_extremum_loss(predicted, truth, *, lower_band, tolerance, frequency_scale):
    """Average Smooth L1 per tied wavevector, then weight each structure and side equally."""
    import torch
    import torch.nn.functional as functional

    if predicted.shape != truth.shape or truth.ndim != 3 or not 1 <= lower_band < truth.shape[-1]:
        raise ValueError("expected matching [cell,k,band] spectra and an adjacent one-based band")
    if tolerance < 0 or frequency_scale <= 0:
        raise ValueError("invalid extremum tolerance or frequency scale")
    pair = slice(lower_band - 1, lower_band + 1)
    labels = truth[..., pair]
    extrema = torch.stack((labels[:, :, 0].amax(1), labels[:, :, 1].amin(1)), dim=-1)
    sites = (labels - extrema[:, None]).abs() <= tolerance
    residual = (predicted[..., pair] - labels) / frequency_scale
    values = functional.smooth_l1_loss(residual, torch.zeros_like(residual), reduction="none")
    return ((values * sites).sum(dim=1) / sites.sum(dim=1)).mean()

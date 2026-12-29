"""Sampled adjacent-band extrema and their supervision in full-spectrum training."""

from __future__ import annotations

import math
from typing import Any, Mapping


MATRIX_MSE = "normalized_full_matrix_mse"
TARGET_EDGE_LOSS = "target_pair_edge_huber_v1"
JOINT_EXTREMA_LOSS = "joint_extrema_v1"
RELATIVE_EXTREMA_LOSS = "relative_extrema_v1"
SIGNED_GAP_LOSS = "signed_gap_huber_v1"
SAMPLED_PAIR_EDGE_LOSS = "sampled_pair_edge_huber_v1"
SAMPLED_OPEN_GAP_LOSS = "sampled_open_bce_v1"
GAP_CELL_WEIGHTED_MSE = "gap_cell_weighted_mse_v1"
GAP_BAND_WEIGHTED_MSE = "gap_band_weighted_mse_v1"


def sampled_pair_edges(
    values: Any, lower_min: int, lower_max: int, *, valid_mask: Any = None
) -> tuple[Any, Any]:
    """Reduce physical frequencies [sample,k,band] over k for one-based pairs."""
    if not 1 <= lower_min <= lower_max < values.shape[-1]:
        raise ValueError("adjacent pair range is invalid or exceeds the spectrum")
    lower = values[..., lower_min - 1 : lower_max]
    upper = values[..., lower_min : lower_max + 1]
    if valid_mask is not None:
        lower = lower.masked_fill(~valid_mask[..., lower_min - 1 : lower_max], -math.inf)
        upper = upper.masked_fill(~valid_mask[..., lower_min : lower_max + 1], math.inf)
    return lower.amax(dim=1), upper.amin(dim=1)


def _validate_site_count(top_k: int) -> None:
    if type(top_k) is not int or top_k < 1:
        raise ValueError("predicted_top_k must be a positive integer")


def sampled_pair_sites(
    values: Any, tolerance: float, *, torch: Any, valid_mask: Any = None, top_k: int = 1
) -> Any:
    """Return [cell,k,pair,side] masks including ties at the physical rank cutoff."""
    _validate_site_count(top_k)
    values = values.detach()
    if top_k == 1:
        edges = sampled_pair_edges(values, 1, values.shape[-1] - 1, valid_mask=valid_mask)
        sites = (values.unfold(-1, 2, 1) - torch.stack(edges, dim=-1)[:, None]).abs() <= tolerance
    elif top_k >= values.shape[1]:
        sites = torch.ones_like(values.unfold(-1, 2, 1), dtype=torch.bool)
    else:
        # Higher scores identify lower-band peaks and upper-band troughs alike.
        scores = torch.stack((values[..., :-1], -values[..., 1:]), dim=-1)
        if valid_mask is not None:
            scores.masked_fill_(~valid_mask.unfold(-1, 2, 1), -math.inf)
        # A side with fewer than top_k labels gets a -inf cutoff and keeps every label.
        cutoff = scores.topk(top_k, dim=1).values[:, -1:]
        sites = cutoff - scores <= tolerance
    if valid_mask is not None:
        sites &= valid_mask.unfold(-1, 2, 1)
    return sites


def _matched_random_sites(sites: Any, valid_mask: Any, generator: Any, torch: Any) -> Any:
    """Draw without replacement, matching each predicted side's selected count."""
    keys = torch.rand(sites.shape, device=sites.device, generator=generator)
    if valid_mask is not None:
        keys.masked_fill_(~valid_mask.unfold(-1, 2, 1), math.inf)
    order = keys.argsort(dim=1)
    positions = torch.arange(sites.shape[1], device=sites.device)[None, :, None, None]
    take = positions < sites.sum(dim=1, keepdim=True)
    return torch.zeros_like(sites).scatter_(1, order, take)


def _pair_mean(penalties: Any, pairs: Any) -> Any:
    """Average observed pairs within each cell, then average cells with observations."""
    cells = (penalties * pairs).sum(dim=-1) / pairs.sum(dim=-1).clamp_min(1)
    return cells.sum() / pairs.any(dim=-1).sum().clamp_min(1)


def _site_mean(penalties: Any, sites: Any, *, masked: bool) -> Any:
    """Weight plateau points, sides, band pairs and cells in that order."""
    counts = sites.sum(dim=1)
    sides = (penalties * sites).sum(dim=1) / counts.clamp_min(1)
    if not masked:
        return sides.mean()
    # Require both sides of the pair, then omit cells with no observed pair.
    return _pair_mean(sides.mean(dim=-1), (counts > 0).all(dim=-1))


def _pair_scales(mean: Any, std: Any, torch: Any) -> Any:
    """Average the training standard deviations over k and both bands of each pair."""
    if mean.shape != std.shape or std.ndim not in (1, 2) or std.shape[-1] < 2:
        raise ValueError("expected matching [k,band] or [band] normalizers with adjacent bands")
    if not (torch.isfinite(mean).all() and torch.isfinite(std).all() and (std > 0).all()):
        raise ValueError("expected finite normalizers and positive scales")
    return std.reshape(-1, std.shape[-1]).unfold(-1, 2, 1).mean(dim=(0, 2))


def _spectrum_mse(
    prediction: Any, target: Any, std: Any, valid_mask: Any, torch: Any
) -> tuple[Any, Any, Any]:
    """Return normalized MSE and spectra with explicitly unobserved values zeroed."""
    if (prediction.shape != target.shape or target.ndim != 3
            or target.shape[-std.ndim :] != std.shape):
        raise ValueError("expected matching [cell,k,band] spectra and normalizer axes")
    if valid_mask is None:
        return torch.nn.functional.mse_loss(prediction, target), prediction, target
    if valid_mask.shape != target.shape or valid_mask.dtype != torch.bool:
        raise ValueError("valid_mask must be boolean with the same shape as the spectrum")
    prediction = prediction.masked_fill(~valid_mask, 0)
    target = target.masked_fill(~valid_mask, 0)
    counts = valid_mask.sum(dim=(1, 2))
    cells = (prediction - target).square().sum(dim=(1, 2)) / counts.clamp_min(1)
    loss = cells.sum() / (counts > 0).sum().clamp_min(1)
    return loss, prediction, target


def _physical_edges(normalized: Any, mean: Any, std: Any) -> tuple[Any, Any]:
    physical = normalized * std + mean
    return sampled_pair_edges(physical, 1, physical.shape[-1] - 1)


def _signed_gaps(normalized: Any, mean: Any, std: Any) -> Any:
    lower, upper = _physical_edges(normalized, mean, std)
    return upper - lower


def _complete_pairs(valid_mask: Any) -> Any:
    # Missing even one k may conceal an extremum. Exclude that entire pair.
    complete = valid_mask.all(dim=1)
    return complete[:, :-1] & complete[:, 1:]


def _complete_pair_mean(penalties: Any, valid_mask: Any) -> Any:
    if valid_mask is None:
        return penalties.mean()
    return _pair_mean(penalties, _complete_pairs(valid_mask))


def _weighted_shape_mean(penalties: Any, opened: Any, factor: float, valid_mask: Any) -> Any:
    """Normalize cells inside each band pair before averaging observed pairs."""
    weights = 1 + (factor - 1) * opened.to(penalties.dtype)
    if valid_mask is not None:
        weights = weights * _complete_pairs(valid_mask)
    totals = weights.sum(dim=0)
    per_pair = (penalties * weights).sum(dim=0) / totals.clamp_min(1)
    return per_pair.sum() / (totals > 0).sum().clamp_min(1)


def _make_pair_huber_loss(raw: Mapping[str, Any], mean: Any, std: Any, torch: Any) -> Any:
    """Compare independent extrema or their signed difference for each complete pair."""
    edges = raw["name"] == SAMPLED_PAIR_EDGE_LOSS
    key = "edge_weight" if edges else "gap_weight"
    if set(raw) != {"name", key}:
        raise ValueError(f"{raw['name']} requires {key}")
    weight = raw[key]
    if type(weight) not in (int, float) or not math.isfinite(weight) or weight < 0:
        raise ValueError(f"{key} must be finite and non-negative")
    if edges and std.ndim == 2 and std.shape[0] == 0:
        raise ValueError("edge supervision requires at least one k point")
    scales = _pair_scales(mean, std, torch)

    def loss(prediction: Any, target: Any, *, valid_mask: Any = None) -> Any:
        if edges and target.ndim == 3 and target.shape[1] == 0:
            raise ValueError("edge supervision requires at least one k point")
        if edges and prediction.numel() == 0 and valid_mask is None:
            valid_mask = torch.zeros_like(target, dtype=torch.bool)
        mse, prediction, target = _spectrum_mse(prediction, target, std, valid_mask, torch)
        if weight == 0 or (edges and prediction.numel() == 0):
            return mse
        if edges:
            predicted = torch.stack(_physical_edges(prediction, mean, std), dim=-1)
            truth = torch.stack(_physical_edges(target, mean, std), dim=-1)
            residual = (predicted - truth) / scales[:, None]
        else:
            residual = (_signed_gaps(prediction, mean, std) - _signed_gaps(target, mean, std)) / scales
        penalties = torch.nn.functional.smooth_l1_loss(
            residual, torch.zeros_like(residual), reduction="none"
        )
        if edges:
            penalties = penalties.mean(dim=-1)
        return mse + weight * _complete_pair_mean(penalties, valid_mask)

    return loss


def _make_sampled_open_loss(raw: Mapping[str, Any], mean: Any, std: Any, torch: Any) -> Any:
    """Supervise the strict sign of each physical gap directly from the predicted bands."""
    keys = {"name", "open_weight", "temperature", "positive_weight"}
    if set(raw) != keys:
        raise ValueError(f"{SAMPLED_OPEN_GAP_LOSS} requires {sorted(keys)}")
    for key in ("open_weight", "temperature", "positive_weight"):
        value = raw[key]
        allow_zero = key == "open_weight"
        if (type(value) not in (int, float) or not math.isfinite(value)
                or value < 0 or (value == 0 and not allow_zero)):
            limit = "non-negative" if allow_zero else "positive"
            raise ValueError(f"{key} must be finite and {limit}")
    scales = _pair_scales(mean, std, torch)
    temperature = raw["temperature"]
    weight = raw["open_weight"]
    positive_weight = scales.new_tensor(raw["positive_weight"])
    pair_weights = weight * (temperature / scales).square()
    if (not torch.isfinite(positive_weight) or positive_weight <= 0
            or not torch.isfinite(pair_weights).all()
            or (weight and not (pair_weights > 0).all())):
        raise ValueError("sampled open loss coefficients cannot be represented at this precision")

    def loss(prediction: Any, target: Any, *, valid_mask: Any = None) -> Any:
        if prediction.numel() == 0 and valid_mask is None:
            # Use the explicit empty-mask reduction instead of a mean over zero elements.
            valid_mask = torch.zeros_like(target, dtype=torch.bool)
        mse, prediction, target = _spectrum_mse(prediction, target, std, valid_mask, torch)
        if weight == 0 or prediction.numel() == 0:
            return mse
        logits = _signed_gaps(prediction, mean, std) / temperature
        labels = (_signed_gaps(target, mean, std) > 0).to(dtype=logits.dtype)
        penalties = torch.nn.functional.binary_cross_entropy_with_logits(
            logits, labels, pos_weight=positive_weight, reduction="none"
        )
        return mse + _complete_pair_mean(pair_weights * penalties, valid_mask)

    return loss


class JointExtremaLoss:
    """Supervise true and predicted (or matched random) sites in the same spectrum."""

    def __init__(self, raw: Mapping[str, Any], *, mean: Any, std: Any, torch: Any) -> None:
        keys = {"name", "alpha", "beta", "selection", "tolerance"}
        if "predicted_top_k" in raw:
            keys.add("predicted_top_k")
        self.relative = raw.get("name") == RELATIVE_EXTREMA_LOSS
        self.shape_open_weight = None
        self.component = raw.get("component")
        if self.relative and "component" in raw:
            keys.update(("component", "component_weight"))
            if self.component not in ("spacing", "shape"):
                raise ValueError("component must be spacing or shape")
            w = raw.get("component_weight")
            if type(w) not in (int, float) or not math.isfinite(w) or w <= 0:
                raise ValueError("component_weight must be finite and positive")
            self.component_weight = w
            if self.component == "shape" and "shape_open_weight" in raw:
                keys.add("shape_open_weight")
                factor = raw["shape_open_weight"]
                if type(factor) not in (int, float) or not math.isfinite(factor) or factor < 1:
                    raise ValueError("shape_open_weight must be finite and at least one")
                self.shape_open_weight = factor
        if self.relative and raw.get("selection") != "predicted":
            raise ValueError("relative extrema require predicted sites")
        self.predicted_top_k = raw.get("predicted_top_k", 1)
        _validate_site_count(self.predicted_top_k)
        if raw.get("selection") == "random":
            keys.add("random_seed")
        if set(raw) != keys or raw["selection"] not in ("predicted", "random"):
            raise ValueError(f"{JOINT_EXTREMA_LOSS} requires {sorted(keys)} and a valid selection")
        for key in ("alpha", "beta", "tolerance"):
            value = raw[key]
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{key} must be finite and non-negative")
        self.scale = _pair_scales(mean, std, torch)[:, None]
        self.generator = None
        if raw["selection"] == "random":
            seed = raw["random_seed"]
            if type(seed) is not int or not 0 <= seed < 2**63:
                raise ValueError("random_seed must be a non-negative signed 64-bit integer")
            self.generator = torch.Generator(device=std.device).manual_seed(seed)
        self.alpha = raw["alpha"]
        self.beta = raw["beta"]
        self.tolerance = raw["tolerance"]
        self.mean = mean
        self.std = std
        self.torch = torch

    def _component_loss(self, predicted: Any, truth: Any, valid_mask: Any) -> Any:
        """Split physical gap residual into mean spacing and centered excursions."""
        delta = (predicted - truth).mean(dim=1)
        error = delta[:, 1:] - delta[:, :-1]
        if self.component == "shape":
            last = predicted.shape[-1] - 1
            lo, hi = sampled_pair_edges(predicted, 1, last)
            ref_lo, ref_hi = sampled_pair_edges(truth, 1, last)
            error = (hi - lo) - (ref_hi - ref_lo) - error
        penalties = self.torch.nn.functional.smooth_l1_loss(
            error / self.scale[:, 0], self.torch.zeros_like(error), reduction="none"
        )
        if self.shape_open_weight is not None:
            return _weighted_shape_mean(
                penalties, ref_hi > ref_lo, self.shape_open_weight, valid_mask
            )
        return _complete_pair_mean(penalties, valid_mask)

    def __call__(self, prediction: Any, target: Any, *, valid_mask: Any = None) -> Any:
        """Use normalized [cell,k,band] tensors, optionally with a same-shape label mask."""
        torch = self.torch
        loss, prediction, target = _spectrum_mse(prediction, target, self.std, valid_mask, torch)
        if not (self.alpha or self.beta or self.component):
            return loss
        predicted = prediction * self.std + self.mean
        truth = target * self.std + self.mean
        if self.component:
            loss = loss + self.component_weight * self._component_loss(predicted, truth, valid_mask)
        residual = (predicted - truth).unfold(-1, 2, 1) / self.scale
        penalties = torch.nn.functional.smooth_l1_loss(
            residual, torch.zeros_like(residual), reduction="none"
        )
        # Independent means intentionally count a shared true/predicted site in both terms.
        if self.alpha or self.relative:
            anchors = sampled_pair_sites(truth, self.tolerance, torch=torch, valid_mask=valid_mask)
            if self.alpha:
                loss = loss + self.alpha * _site_mean(penalties, anchors, masked=valid_mask is not None)
            if self.relative and self.beta:
                # Subtract the mean residual across tied true extrema on each side.
                # Only selection is detached. Both endpoints receive gradients.
                counts = anchors.sum(dim=1, keepdim=True).clamp_min(1)
                reference = (residual * anchors).sum(dim=1, keepdim=True) / counts
                penalties = torch.nn.functional.smooth_l1_loss(
                    residual - reference, torch.zeros_like(residual), reduction="none"
                )
        if self.beta:
            sites = sampled_pair_sites(
                predicted, self.tolerance, torch=torch, valid_mask=valid_mask,
                top_k=self.predicted_top_k,
            )
            if self.generator is not None:
                sites = _matched_random_sites(sites, valid_mask, self.generator, torch)
            loss = loss + self.beta * _site_mean(penalties, sites, masked=valid_mask is not None)
        return loss


def _make_gap_cell_weighted_mse(raw: Mapping[str, Any], mean: Any, std: Any, torch: Any) -> Any:
    """Weight whole-cell spectrum errors using only complete true adjacent bands."""
    if set(raw) != {"name", "selection", "positive_weight", "narrow_max"}:
        raise ValueError("gap cell weighted MSE requires selection, weight and narrow_max")
    selection, weight, narrow_max = raw["selection"], raw["positive_weight"], raw["narrow_max"]
    if selection not in ("open", "narrow"):
        raise ValueError("selection must be open or narrow")
    if (type(weight) not in (int, float) or not math.isfinite(weight) or weight < 1
            or type(narrow_max) not in (int, float) or not math.isfinite(narrow_max)
            or narrow_max <= 0):
        raise ValueError("positive weight must be at least one and narrow_max positive")
    _pair_scales(mean, std, torch)

    def loss(prediction: Any, target: Any, *, valid_mask: Any = None) -> Any:
        _, prediction, target = _spectrum_mse(prediction, target, std, valid_mask, torch)
        with torch.no_grad():
            physical = target * std + mean
            lower, upper = sampled_pair_edges(
                physical, 1, physical.shape[-1] - 1, valid_mask=valid_mask
            )
            gap = upper - lower
            positives = gap > 0
            if selection == "narrow":
                positives &= gap <= narrow_max
            if valid_mask is not None:
                complete = valid_mask.all(dim=1)
                positives &= complete[:, :-1] & complete[:, 1:]
            has_gap = positives.any(dim=1)
        if valid_mask is None:
            cells = (prediction - target).square().mean(dim=(1, 2))
            valid = torch.ones_like(has_gap)
        else:
            counts = valid_mask.sum(dim=(1, 2))
            cells = (prediction - target).square().sum(dim=(1, 2)) / counts.clamp_min(1)
            valid = counts > 0
        weights = (1 + has_gap.to(dtype=prediction.dtype) * (weight - 1)) * valid
        return (cells * weights).sum() / weights.sum().clamp_min(1)

    return loss


def _make_gap_band_weighted_mse(raw: Mapping[str, Any], mean: Any, std: Any, torch: Any) -> Any:
    """Weight bands adjacent to complete, positive training gaps within each cell."""
    if set(raw) != {"name", "selection", "positive_weight", "narrow_max"}:
        raise ValueError("gap band weighted MSE requires selection, weight and narrow_max")
    selection, weight, narrow_max = raw["selection"], raw["positive_weight"], raw["narrow_max"]
    if selection not in ("open", "narrow"):
        raise ValueError("selection must be open or narrow")
    if (type(weight) not in (int, float) or not math.isfinite(weight) or weight < 1
            or type(narrow_max) not in (int, float) or not math.isfinite(narrow_max)
            or narrow_max <= 0):
        raise ValueError("positive weight must be at least one and narrow_max positive")
    _pair_scales(mean, std, torch)

    def loss(prediction: Any, target: Any, *, valid_mask: Any = None) -> Any:
        _, prediction, target = _spectrum_mse(prediction, target, std, valid_mask, torch)
        with torch.no_grad():
            physical = target * std + mean
            lower, upper = sampled_pair_edges(
                physical, 1, physical.shape[-1] - 1, valid_mask=valid_mask
            )
            gap = upper - lower
            selected = gap > 0
            if selection == "narrow":
                selected &= gap <= narrow_max
            if valid_mask is not None:
                complete = valid_mask.all(dim=1)
                selected &= complete[:, :-1] & complete[:, 1:]
            # An interior band bordering two selected pairs receives the weight once.
            bands = torch.nn.functional.pad(selected, (0, 1)) | torch.nn.functional.pad(
                selected, (1, 0)
            )
            weights = 1 + bands[:, None, :].to(dtype=prediction.dtype) * (weight - 1)
            weights = weights.expand_as(prediction)
            if valid_mask is not None:
                weights = weights * valid_mask
        counts = weights.sum(dim=(1, 2))
        cells = ((prediction - target).square() * weights).sum(dim=(1, 2)) / counts.clamp_min(1)
        return cells.sum() / (counts > 0).sum().clamp_min(1)

    return loss


def make_full_cell_loss(raw: Any, *, mean: Any, std: Any, torch: Any) -> Any:
    """Build the single-domain objective using the train subset's normalizers."""
    if raw is None or raw == MATRIX_MSE:
        return torch.nn.MSELoss()
    if isinstance(raw, Mapping) and raw.get("name") in (JOINT_EXTREMA_LOSS, RELATIVE_EXTREMA_LOSS):
        return JointExtremaLoss(raw, mean=mean, std=std, torch=torch)
    if isinstance(raw, Mapping) and raw.get("name") in (SIGNED_GAP_LOSS, SAMPLED_PAIR_EDGE_LOSS):
        return _make_pair_huber_loss(raw, mean, std, torch)
    if isinstance(raw, Mapping) and raw.get("name") == SAMPLED_OPEN_GAP_LOSS:
        return _make_sampled_open_loss(raw, mean, std, torch)
    if isinstance(raw, Mapping) and raw.get("name") == GAP_CELL_WEIGHTED_MSE:
        return _make_gap_cell_weighted_mse(raw, mean, std, torch)
    if isinstance(raw, Mapping) and raw.get("name") == GAP_BAND_WEIGHTED_MSE:
        return _make_gap_band_weighted_mse(raw, mean, std, torch)
    if not isinstance(raw, Mapping) or raw.get("name") != TARGET_EDGE_LOSS:
        raise ValueError(f"unsupported single-domain training.loss: {raw!r}")
    if set(raw) != {"name", "lower_band", "edge_weight"}:
        raise ValueError(f"{TARGET_EDGE_LOSS} requires lower_band and edge_weight")
    band = raw["lower_band"]
    if type(band) is not int or not 1 <= band < mean.shape[-1]:
        raise ValueError("lower_band must identify a one-based adjacent band pair")
    weight = raw["edge_weight"]
    if type(weight) not in (int, float) or not math.isfinite(weight) or weight <= 0:
        raise ValueError("edge_weight must be finite and positive")
    pair = slice(band - 1, band + 1)
    pair_mean, pair_std = mean[..., pair], std[..., pair]
    scale = pair_std.mean().clamp_min(1.0e-8)
    functional = torch.nn.functional

    def edges(normalized: Any) -> Any:
        physical = normalized[..., pair] * pair_std + pair_mean
        lower, upper = sampled_pair_edges(physical, 1, 1)
        return torch.cat((lower, upper), dim=-1)

    def loss(prediction: Any, target: Any) -> Any:
        residual = (edges(prediction) - edges(target)) / scale
        edge_term = functional.smooth_l1_loss(residual, torch.zeros_like(residual))
        return functional.mse_loss(prediction, target) + weight * edge_term

    return loss

"""Surrogate ranking and top-M selection for inverse candidates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from time import perf_counter
from typing import Any, Sequence

import numpy as np

from phc2d.inverse.candidates import CandidateBatch, candidate_batch_metrics, diversity_hamming
from phc2d.inverse.morphology import binary_morphology_metrics, candidate_morphology_metrics, morphology_score
from phc2d.inverse.parameterizations.fourier_edits import update_fourier_binary
from phc2d.inverse.search.screen import screen_fourier_candidate, screen_fourier_geometry
from phc2d.surrogates import SurrogatePredictor, predict_bands_torch


@dataclass(frozen=True)
class SurrogateRankingResult:
    """Ranked candidate indices and scalar metrics from surrogate-side screening."""

    ranked_indices: np.ndarray
    selected_indices: np.ndarray
    surrogate_errors: np.ndarray
    morphology_scores: np.ndarray
    ranking_scores: np.ndarray
    metrics: dict[str, float]


def mean_relative_error(prediction: Any, target: Any, *, epsilon: float = 1.0e-8) -> np.ndarray:
    """Candidate-wise mean relative error with target broadcasting."""

    pred = np.asarray(prediction, dtype=np.float32)
    tgt = np.asarray(target, dtype=np.float32)
    if pred.ndim == 0:
        raise ValueError("prediction must include a candidate axis")
    try:
        tgt_broadcast = np.broadcast_to(tgt, pred.shape)
    except ValueError as exc:
        raise ValueError(f"target shape {tgt.shape} cannot broadcast to prediction shape {pred.shape}") from exc
    denom = np.maximum(np.abs(tgt_broadcast), float(epsilon))
    flat = np.abs(pred - tgt_broadcast) / denom
    return flat.reshape(pred.shape[0], -1).mean(axis=1)


def select_separated_binary_candidates(
    candidates: np.ndarray,
    *,
    threshold: float,
    minimum_hamming: float,
) -> tuple[np.ndarray, dict[str, float]]:
    """Threshold valid [0, 1] rows and greedily retain Hamming-separated unique masks."""
    raw = np.asarray(candidates, dtype=np.float32).reshape(int(candidates.shape[0]), -1)
    valid_mask = np.isfinite(raw).all(axis=1) & (raw >= 0.0).all(axis=1) & (raw <= 1.0).all(axis=1)
    valid = raw[valid_mask]
    binary = (valid >= float(threshold)).astype(np.float32)
    unique: list[np.ndarray] = []
    seen: set[bytes] = set()
    for row in binary:
        key = np.ascontiguousarray(row, dtype=np.uint8).tobytes()
        if key in seen:
            continue
        seen.add(key)
        if unique and min(float(np.mean(row != old)) for old in unique) < float(minimum_hamming):
            continue
        unique.append(row)
    selected = np.stack(unique, axis=0) if unique else np.empty((0, raw.shape[1]), dtype=np.float32)
    pairwise: list[float] = []
    for left in range(len(unique)):
        for right in range(left + 1, len(unique)):
            pairwise.append(float(np.mean(unique[left] != unique[right])))
    return selected, {
        "raw_k": int(raw.shape[0]),
        "valid_k": int(valid.shape[0]),
        "effective_unique_k": int(selected.shape[0]),
        "validity_rate": float(valid.shape[0] / max(raw.shape[0], 1)),
        "unique_rate": float(selected.shape[0] / max(valid.shape[0], 1)),
        "hamming_mean": float(np.mean(pairwise)) if pairwise else 0.0,
        "hamming_min": float(np.min(pairwise)) if pairwise else 0.0,
    }


def continuous_candidate_diagnostics(
    candidates: np.ndarray,
    *,
    threshold: float,
    mode_count: int,
) -> dict[str, float]:
    """Measure candidate spread, threshold proximity and cyclic mode-center separation."""
    flat = np.asarray(candidates, dtype=np.float32).reshape(int(candidates.shape[0]), -1)
    resolved_modes = max(1, int(mode_count))
    mode_separation = 0.0
    if resolved_modes > 1:
        centers = [
            np.mean(flat[np.arange(len(flat)) % resolved_modes == mode], axis=0)
            for mode in range(resolved_modes)
        ]
        pairwise = [
            float(np.mean(np.abs(centers[left] - centers[right])))
            for left in range(resolved_modes)
            for right in range(left + 1, resolved_modes)
        ]
        mode_separation = float(np.mean(pairwise)) if pairwise else 0.0
    return {
        "continuous_candidate_std": float(np.std(flat, axis=0).mean()),
        "threshold_margin_fraction": float(np.mean(np.abs(flat - float(threshold)) < 0.05)),
        "mode_center_separation": mode_separation,
    }


def a2_candidate_band_mre(prediction: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Return A2 relative error per candidate, omitting band one for multiband targets."""
    pred = np.asarray(prediction, dtype=np.float64).reshape(int(prediction.shape[0]), *target.shape)
    tgt = np.asarray(target, dtype=np.float64)
    band_start = 1 if int(tgt.shape[-1]) >= 2 else 0
    delta = np.abs(pred[:, :, band_start:] - tgt[None, :, band_start:])
    denom = np.maximum(np.abs(tgt[None, :, band_start:]), 1.0e-8)
    return np.mean(delta / denom, axis=(1, 2))


def _predict_surrogate(surrogate: SurrogatePredictor | Any, candidates: np.ndarray) -> np.ndarray:
    if hasattr(surrogate, "predict"):
        return np.asarray(surrogate.predict(candidates), dtype=np.float32)
    if callable(surrogate):
        return np.asarray(surrogate(candidates), dtype=np.float32)
    raise TypeError("surrogate must define predict(candidates) or be callable")


def _candidate_hamming(a: np.ndarray, b: np.ndarray, *, threshold: float) -> float:
    af = np.asarray(a).reshape(-1) >= float(threshold)
    bf = np.asarray(b).reshape(-1) >= float(threshold)
    if af.shape != bf.shape:
        raise ValueError("candidate shapes must match for diversity-aware selection")
    return float(np.mean(af != bf))


def _select_top_m(
    candidates: np.ndarray,
    ranking_scores: np.ndarray,
    *,
    top_m: int,
    threshold: float,
    diversity_weight: float,
) -> np.ndarray:
    if top_m <= 0:
        raise ValueError("top_m must be positive")
    n = int(candidates.shape[0])
    if n == 0:
        return np.asarray([], dtype=np.int64)
    target_m = min(int(top_m), n)
    selected: list[int] = []
    remaining = set(range(n))
    while len(selected) < target_m:
        best_index: int | None = None
        best_score: float | None = None
        for idx in sorted(remaining):
            diversity_bonus = 0.0
            if selected and diversity_weight:
                diversity_bonus = min(
                    _candidate_hamming(candidates[idx], candidates[j], threshold=threshold) for j in selected
                )
            adjusted = float(ranking_scores[idx]) - float(diversity_weight) * diversity_bonus
            if best_score is None or adjusted < best_score:
                best_index = idx
                best_score = adjusted
        if best_index is None:
            break
        selected.append(best_index)
        remaining.remove(best_index)
    return np.asarray(selected, dtype=np.int64)


def rank_candidates(
    batch: CandidateBatch,
    surrogate: SurrogatePredictor | Any,
    target: Any,
    *,
    top_m: int,
    threshold: float = 0.5,
    morphology_weight: float = 0.0,
    diversity_weight: float = 0.0,
) -> SurrogateRankingResult:
    """Rank candidates by surrogate error, optional morphology, and diversity-aware top-M."""

    start = perf_counter()
    candidates = batch.candidates
    predictions = _predict_surrogate(surrogate, candidates)
    errors = mean_relative_error(predictions, target)
    morph_scores = np.asarray(
        [morphology_score(binary_morphology_metrics(item, threshold=threshold)) for item in candidates],
        dtype=np.float32,
    )
    ranking_scores = errors - float(morphology_weight) * morph_scores
    ranked = np.argsort(ranking_scores, kind="stable").astype(np.int64)
    selected = _select_top_m(
        candidates,
        ranking_scores,
        top_m=top_m,
        threshold=threshold,
        diversity_weight=diversity_weight,
    )
    elapsed = perf_counter() - start
    best = float(errors[ranked[0]]) if ranked.size else 0.0
    metrics = {
        **candidate_batch_metrics(batch, threshold=threshold),
        **candidate_morphology_metrics(candidates, threshold=threshold),
        "best_of_k_surrogate_mre": best,
        "surrogate_ranking_time_s": float(elapsed),
        "inference_time_per_sample_ms": float((elapsed / max(batch.n_candidates, 1)) * 1000.0),
        "selected_count": float(selected.shape[0]),
        "selected_diversity_hamming": diversity_hamming(candidates[selected], threshold=threshold)
        if selected.shape[0] > 1
        else 0.0,
    }
    return SurrogateRankingResult(
        ranked_indices=ranked,
        selected_indices=selected,
        surrogate_errors=errors.astype(np.float32),
        morphology_scores=morph_scores,
        ranking_scores=ranking_scores.astype(np.float32),
        metrics=metrics,
    )


def rank_hard_trajectory(source: Any, predictor: Any, history: Sequence[dict[str, Any]], *,
                         coefficient_keys: Sequence[tuple[int, str]], max_mode_radius: float,
                         raster_method: str, source_resolution: int, input_resolution: int,
                         material_fraction_bounds: tuple[float, float], lower_band: int,
                         target_frequency: float) -> dict[str, Any]:
    """Rank each eligible hard design by the exact sampled surrogate margin.

    Every trajectory record is retained. Duplicates are identified by the
    hard master raster, not the potentially lossy model input raster.
    """
    import hashlib
    keys = tuple(coefficient_keys)
    rows = []
    seen: dict[str, int] = {}
    best = None
    for index, entry in enumerate(history):
        values = entry['fourier_parameters']
        if len(values) != len(keys) + 1:
            raise ValueError('trajectory parameter count mismatch')
        structure = update_fourier_binary(source, sample_id=f'{source.sample_id}-candidate-{index}',
            coefficients={key: float(values[i]) for i, key in enumerate(keys)},
            threshold=float(values[-1]), max_mode_radius=max_mode_radius)
        geometry = screen_fourier_geometry(structure, raster_method=raster_method,
            source_resolution=source_resolution, input_resolution=input_resolution,
            material_fraction_bounds=material_fraction_bounds)
        raster = np.ascontiguousarray(geometry.raster, dtype=np.float32)
        digest = hashlib.sha256(raster.tobytes()).hexdigest()
        master = np.ascontiguousarray(structure.rasterize((source_resolution, source_resolution)), dtype=np.uint8)
        master_digest = hashlib.sha256(master.tobytes()).hexdigest()
        row = {'index': index, 'structure': structure.to_mapping(), 'parameter_hash': structure.parameter_hash,
               'input_sha256': digest,
               'master_grid_sha256': master_digest,
               'material_fraction': geometry.material_fraction, 'status': geometry.status}
        if geometry.status == 'eligible' and master_digest in seen:
            previous = seen[master_digest]
            previous_status = rows[previous]['status']
            row.update(status='duplicate_geometry' if previous_status == 'surrogate_only'
                       else 'duplicate_geometry_rejected', duplicate_of=previous,
                       duplicate_of_status=previous_status)
        elif geometry.status == 'eligible':
            seen[master_digest] = index
            class Capture:
                bands = None
                def predict_torch(self, inputs: Any, *, standardized: bool = False, no_grad: bool = False) -> Any:
                    self.bands = predict_bands_torch(predictor, inputs, standardized=standardized, no_grad=no_grad)
                    return self.bands
            capture = Capture()
            result = screen_fourier_candidate(structure, capture, raster_method=raster_method,
                source_resolution=source_resolution, input_resolution=input_resolution,
                material_fraction_bounds=material_fraction_bounds, lower_band=lower_band,
                target_frequency=target_frequency)
            row.update(asdict(result))
            if result.status == 'surrogate_only':
                bands = capture.bands.detach().cpu().numpy()
                row['bands'] = bands[0].tolist()
                margin = float(result.predicted_gap['target_margin'])
                if best is None or margin > best[0]:
                    best = (margin, index)
        rows.append(row)
    return {'status': 'selected' if best else 'no_valid_candidates',
            'selected_index': None if best is None else best[1], 'candidates': rows}


def rank_robust_trajectory(source: Any, predictor: Any, history: Sequence[dict[str, Any]], *,
                           offsets: Sequence[float], score_reduction: str = 'worst', **settings: Any) -> dict[str, Any]:
    """Select by the exact sampled common or mean target margin of hard scenarios."""
    from phc2d.data.full_cell_spec import FullCellStructureSpec
    from phc2d.inverse.perturbation_screen import periodic_perturbation_grids, predict_perturbed_gap

    values = tuple(float(value) for value in offsets)
    if (not values or 0.0 not in values or len(values) != len(set(values))
            or not np.isfinite(values).all() or score_reduction not in ('worst', 'mean')):
        raise ValueError('finite unique offsets including nominal zero required')
    result = rank_hard_trajectory(source, predictor, history, **settings)
    best = None
    for row in result['candidates']:
        row['nominal_status'] = row['status']
        if row['status'] != 'surrogate_only':
            continue
        structure = FullCellStructureSpec.from_mapping(row['structure'])
        grids = periodic_perturbation_grids(structure, resolution=settings['source_resolution'], offsets=values)
        prediction = predict_perturbed_gap(grids, predictor, input_resolution=settings['input_resolution'],
            lower_band=settings['lower_band'], target_frequency=settings['target_frequency'])
        row['robust_prediction'] = prediction
        if prediction['status'] != 'surrogate_only':
            row['status'] = prediction['status']
            continue
        bands = np.asarray(prediction['bands'], dtype=np.float64)
        lower_band, target = settings['lower_band'], settings['target_frequency']
        margins = 2 * np.minimum(target - bands[:, :, lower_band - 1].max(axis=1),
                                  bands[:, :, lower_band].min(axis=1) - target) / target
        prediction['scenario_target_margins'] = margins.tolist()
        score = float(prediction['gap']['target_margin'] if score_reduction == 'worst' else margins.mean())
        prediction['selection_score'] = score
        if best is None or score > best[0]:
            best = (score, row['index'])
    for row in result['candidates']:
        if row['status'] == 'duplicate_geometry':
            previous = result['candidates'][row['duplicate_of']]
            if previous['status'] != 'surrogate_only':
                row.update(status='duplicate_geometry_rejected', duplicate_of_status=previous['status'])
    result.update(status='selected' if best is not None else 'no_valid_candidates',
                  selected_index=None if best is None else best[1], offsets=list(values),
                  score='hard_common_target_margin' if score_reduction == 'worst' else 'hard_mean_target_margin',
                  accounting='nominal_screen_plus_one_batched_scenario_prediction_per_unique_eligible_grid')
    return result


__all__ = [
    "rank_hard_trajectory",
    "rank_robust_trajectory",
    "SurrogatePredictor",
    "SurrogateRankingResult",
    "mean_relative_error",
    "select_separated_binary_candidates",
    "continuous_candidate_diagnostics",
    "a2_candidate_band_mre",
    "rank_candidates",
]

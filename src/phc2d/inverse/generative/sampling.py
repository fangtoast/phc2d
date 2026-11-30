"""Generate and filter candidate pools for a registered set of inverse targets.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import os
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.inverse.candidates import candidate_batch_metrics
from phc2d.inverse.config import (
    GenerativeInverseConfig,
    load_inverse_run_config,
)
from phc2d.inverse.generative.condition_ids import (
    condition_seed,
    target_to_condition_dict,
)
from phc2d.inverse.generative.condition_ids import (
    target_id as _target_id,
)
from phc2d.inverse.generative.filtering import filter_candidate_tensor
from phc2d.inverse.generative.generator_loading import (
    build_generator,
    prepare_sample_config,
)
from phc2d.inverse.generative.run_artifacts import (
    finalize_run_meta,
    write_candidate_artifacts,
    write_history,
)
from phc2d.inverse.generative.surrogate_ranking import (
    build_objective_secondary_surrogate,
    dataset_band_count,
    rank_candidates_on_device,
)
from phc2d.inverse.generative.targets import load_targets
from phc2d.inverse.generative.training_config import (
    device_metadata_with_peak,
    resolve_runtime_device,
)
from phc2d.inverse.generator_runtime import MockConditionalGenerator
from phc2d.inverse.morphology import candidate_morphology_metrics
from phc2d.inverse.objectives.generator_losses import (
    cross_surrogate_consistency_loss,
    gap_descriptor_loss,
)
from phc2d.inverse.runtime_support import (
    _as_mapping,
    _to_jsonable,
    require_torch,
)
from phc2d.inverse.surrogate_runtime import build_surrogate
from phc2d.plot import plot_metric_report
from phc2d.runs import (
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_metrics,
    write_resolved_config,
    write_results,
)
from phc2d.surrogates import predict_bands_torch
from phc2d.training import (
    ResolvedDeviceInfo,
    collect_device_metadata,
    reset_peak_gpu_memory,
    synchronize_device,
)


def run_one_target(
    cfg: GenerativeInverseConfig,
    target_index: int,
    target: np.ndarray,
    local_pos: int,
    candidate_dim: int,
    torch: Any,
    device_info: ResolvedDeviceInfo,
    metadata: Mapping[str, Any] | None = None,
    generator_obj: Any | None = None,
    surrogate_obj: Any | None = None,
    secondary_surrogate_obj: Any | None = None,
) -> tuple[dict[str, Any], dict[str, float]]:
    target_id = _target_id(cfg, target_index, local_pos)
    condition = target_to_condition_dict(cfg, target_id, target)
    sample_metadata = metadata or {}
    gen_seed = condition_seed(cfg, target_id, int(target_index))
    device = device_info.torch_device
    target_tensor = torch.as_tensor(np.asarray(target, dtype=np.float32).reshape(-1), dtype=torch.float32, device=device)
    generator = generator_obj or build_generator(cfg, candidate_dim=candidate_dim, torch=torch, device=device)
    if isinstance(generator, MockConditionalGenerator):
        generator = MockConditionalGenerator(
            cfg=cfg,
            dim=candidate_dim,
            target_seed_anchor=float(np.mean(target)),
            seed=gen_seed,
            torch=torch,
            device=device,
        )

    synchronize_device(device, torch_module=torch)
    sample_start = time.perf_counter()
    raw_tensor = generator.sample_tensor(target_tensor, target_id=target_id, target_index=int(target_index))
    synchronize_device(device, torch_module=torch)
    candidate_sampling_time_s = float(time.perf_counter() - sample_start)

    filtered_tensor, filter_metrics, filtered_indices = filter_candidate_tensor(raw_tensor, cfg, torch)
    raw_batch = generator.to_candidate_batch(raw_tensor, target=target, target_id=target_id, target_index=int(target_index))
    filtered_batch = generator.to_candidate_batch(
        filtered_tensor,
        target=target,
        target_id=target_id,
        target_index=int(target_index),
        metadata_indices=filtered_indices,
    )

    surrogate = surrogate_obj or build_surrogate(
        cfg,
        input_dim=int(filtered_tensor.reshape(int(filtered_tensor.shape[0]), -1).shape[1]),
        target_shape=tuple(target.shape),
        torch=torch,
        device=device,
    )

    rank_payload, rank_metrics = rank_candidates_on_device(
        candidates=filtered_tensor,
        surrogate=surrogate,
        target=target_tensor,
        cfg=cfg,
        torch=torch,
        device_info=device_info,
    )
    preflight_metrics: dict[str, float] = {}
    if secondary_surrogate_obj is not None:
        with torch.no_grad():
            primary_predictions = predict_bands_torch(surrogate, filtered_tensor)
            secondary_predictions = predict_bands_torch(secondary_surrogate_obj, filtered_tensor)
            preflight_metrics["cross_surrogate_disagreement_bands_2_10"] = float(
                cross_surrogate_consistency_loss(
                    primary_predictions,
                    secondary_predictions,
                    torch=torch,
                    n_bands=dataset_band_count(str(cfg.dataset_path)),
                    band_start_one_based=2,
                )
                .detach()
                .cpu()
                .item()
            )
            preflight_metrics["gap_descriptor_error"] = float(
                gap_descriptor_loss(
                    primary_predictions,
                    target_tensor,
                    torch=torch,
                    n_bands=dataset_band_count(str(cfg.dataset_path)),
                    band_start_one_based=2,
                    temperature=float(
                        _as_mapping(cfg.ranking.get("objective")).get("gap_temperature", 0.05)
                    ),
                )
                .detach()
                .cpu()
                .item()
            )

    selected_indices = rank_payload["selected_indices"]
    ranked_indices = rank_payload["ranked_indices"]
    selected = filtered_batch.candidates[selected_indices]
    selected_predictions = rank_payload["selected_predictions"]
    selected_errors = rank_payload["selected_errors"]
    selected_morphology = candidate_morphology_metrics(selected, threshold=cfg.threshold)
    filtered_protocol_metrics = candidate_batch_metrics(filtered_batch, threshold=cfg.threshold)
    metrics = {
        "candidate_sampling_time_s": candidate_sampling_time_s,
        "surrogate_ranking_time_s": float(rank_metrics.get("surrogate_ranking_time_s", 0.0)),
        "inference_time_per_sample_ms": float(rank_metrics.get("inference_time_per_sample_ms", 0.0)),
        "best_of_k_surrogate_mre": float(selected_errors.min()) if selected_errors.size else 0.0,
        "morphology_score": float(selected_morphology.get("mean_morphology_score", 0.0)),
    }
    record = {
        "target_id": target_id,
        "target_index": int(target_index),
        "local_pos": int(local_pos),
        "condition": condition,
        "sample_id": str(sample_metadata.get("sample_id", target_id)),
        "sample_id_source": str(sample_metadata.get("sample_id_source", "missing")),
        "split": str(sample_metadata.get("split", "unassigned")),
        "dataset_id": str(sample_metadata.get("dataset_id", Path(cfg.dataset_path).stem)),
        "candidate_sampling_time_s": candidate_sampling_time_s,
        "raw_candidates": _to_jsonable(raw_batch.candidates),
        "candidates": _to_jsonable(filtered_batch.candidates),
        "metadata": _to_jsonable(filtered_batch.metadata),
        "candidate_seed": int(gen_seed),
        "raw_metrics": candidate_batch_metrics(
            raw_batch,
            threshold=cfg.threshold,
            min_value=cfg.candidate_value_range[0],
            max_value=cfg.candidate_value_range[1],
        ),
        "filtered_metrics": candidate_batch_metrics(
            filtered_batch,
            threshold=cfg.threshold,
            min_value=cfg.candidate_value_range[0],
            max_value=cfg.candidate_value_range[1],
        ),
        "filter_metrics": filter_metrics,
        "surrogate_metrics": {
            **filtered_protocol_metrics,
            **candidate_morphology_metrics(filtered_batch.candidates, threshold=cfg.threshold),
            **rank_metrics,
            **preflight_metrics,
            "binary_diversity_hamming": float(filtered_protocol_metrics.get("diversity_hamming", 0.0)),
            "surrogate_ranking_time_s": float(rank_metrics.get("surrogate_ranking_time_s", 0.0)),
            "best_of_k_surrogate_mre": float(selected_errors.min()) if selected_errors.size else 0.0,
            "selected_morphology": _to_jsonable(selected_morphology),
            "selected_indices": [int(x) for x in selected_indices.tolist()],
            "ranked_indices": [int(x) for x in ranked_indices.tolist()],
            "selected_reconstruction_errors": _to_jsonable(selected_errors),
            "candidate_seed": int(gen_seed),
        },
        "selected_surrogate_predictions": _to_jsonable(selected_predictions),
        "best_surrogate_prediction": _to_jsonable(rank_payload["best_prediction"]),
        "best_per_band_mre_pct": _to_jsonable(rank_payload["best_per_band_mre_pct"]),
        "best_per_band_mae": _to_jsonable(rank_payload["best_per_band_mae"]),
        "best_per_band_rmse": _to_jsonable(rank_payload["best_per_band_rmse"]),
        "selected_indices": [int(x) for x in selected_indices.tolist()],
        "ranked_indices": [int(x) for x in ranked_indices.tolist()],
    }
    return record, metrics


def run_sample(
    cfg: GenerativeInverseConfig,
    run_dir: Path,
    *,
    torch: Any,
    device_info: ResolvedDeviceInfo,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if len(cfg.seeds) > 1 and int(cfg.seed) == int(cfg.seeds[0]):
        all_records: list[dict[str, Any]] = []
        seed_metrics: list[dict[str, Any]] = []
        for seed in cfg.seeds:
            seed_cfg = replace(cfg, seed=int(seed), seeds=(int(seed),))
            records, metrics = run_sample(seed_cfg, run_dir, torch=torch, device_info=device_info)
            all_records.extend(records)
            seed_metrics.append({"seed": int(seed), **metrics})
        numeric_keys = {
            key
            for row in seed_metrics
            for key, value in row.items()
            if key not in {"seed", "targets"} and isinstance(value, (int, float))
        }
        aggregate = {
            "targets": int(seed_metrics[0].get("targets", 0)) if seed_metrics else 0,
            "target_seed_evaluations": int(sum(int(row.get("targets", 0)) for row in seed_metrics)),
            "seeds": [int(row["seed"]) for row in seed_metrics],
            "n_seeds": int(len(seed_metrics)),
        }
        for key in sorted(numeric_keys):
            values = [float(row[key]) for row in seed_metrics if key in row]
            if values:
                aggregate[key] = float(np.mean(values))
        write_candidate_artifacts(run_dir, all_records)
        return all_records, aggregate

    indices, target_pool, candidate_dim, target_metadata = load_targets(cfg)
    reset_peak_gpu_memory(device_info.torch_device, torch_module=torch)
    wall_start = time.perf_counter()
    target_records: list[dict[str, Any]] = []
    first_target = np.asarray(target_pool[int(indices[0])], dtype=np.float32).reshape(-1)
    generator_obj = build_generator(
        cfg,
        candidate_dim=candidate_dim,
        torch=torch,
        device=device_info.torch_device,
    )
    surrogate_obj = build_surrogate(
        cfg,
        input_dim=candidate_dim,
        target_shape=tuple(first_target.shape),
        torch=torch,
        device=device_info.torch_device,
    )
    objective_cfg = _as_mapping(cfg.ranking.get("objective"))
    secondary_surrogate_obj = build_objective_secondary_surrogate(
        cfg,
        objective_cfg,
        input_dim=candidate_dim,
        target_shape=tuple(first_target.shape),
        torch=torch,
        device=device_info.torch_device,
    )

    for local_pos, target_index in enumerate(indices):
        target = np.asarray(target_pool[int(target_index)], dtype=np.float32).reshape(-1)
        item, metrics = run_one_target(
            cfg,
            int(target_index),
            target,
            int(local_pos),
            candidate_dim=candidate_dim,
            torch=torch,
            device_info=device_info,
            metadata=target_metadata[int(local_pos)] if int(local_pos) < len(target_metadata) else None,
            generator_obj=generator_obj,
            surrogate_obj=surrogate_obj,
            secondary_surrogate_obj=secondary_surrogate_obj,
        )
        target_records.append(item)
        del metrics

    write_candidate_artifacts(run_dir, target_records)

    if target_records:
        validity = [float(item["filtered_metrics"].get("validity_rate", 0.0)) for item in target_records]
        unique = [float(item["filtered_metrics"].get("unique_rate", 0.0)) for item in target_records]
        diversity = [float(item["filtered_metrics"].get("diversity_hamming", 0.0)) for item in target_records]
        nn_min = [float(item["filtered_metrics"].get("nearest_neighbor_hamming_min", 0.0)) for item in target_records]
        nn_p10 = [float(item["filtered_metrics"].get("nearest_neighbor_hamming_p10", 0.0)) for item in target_records]
        nn_mean = [
            float(item["filtered_metrics"].get("nearest_neighbor_hamming_mean", 0.0)) for item in target_records
        ]
        duplicate_clusters = [
            float(item["filtered_metrics"].get("duplicate_cluster_count", 0.0)) for item in target_records
        ]
        largest_duplicate_clusters = [
            float(item["filtered_metrics"].get("largest_duplicate_cluster_fraction", 0.0))
            for item in target_records
        ]
        per_target_duplicate_diagnostics = [
            {
                "target_id": str(item["target_id"]),
                "target_index": int(item["target_index"]),
                "unique_rate": float(item["filtered_metrics"].get("unique_rate", 0.0)),
                "diversity_hamming": float(item["filtered_metrics"].get("diversity_hamming", 0.0)),
                "nearest_neighbor_hamming_min": float(
                    item["filtered_metrics"].get("nearest_neighbor_hamming_min", 0.0)
                ),
                "nearest_neighbor_hamming_p10": float(
                    item["filtered_metrics"].get("nearest_neighbor_hamming_p10", 0.0)
                ),
                "nearest_neighbor_hamming_mean": float(
                    item["filtered_metrics"].get("nearest_neighbor_hamming_mean", 0.0)
                ),
                "duplicate_cluster_count": float(item["filtered_metrics"].get("duplicate_cluster_count", 0.0)),
                "largest_duplicate_cluster_fraction": float(
                    item["filtered_metrics"].get("largest_duplicate_cluster_fraction", 0.0)
                ),
            }
            for item in target_records
        ]
        binary_diversity = [
            float(item["surrogate_metrics"].get("binary_diversity_hamming", 0.0)) for item in target_records
        ]
        morphology = [float(item["surrogate_metrics"].get("selected_morphology", {}).get("mean_morphology_score", 0.0)) for item in target_records]
        best = [float(item["surrogate_metrics"].get("best_of_k_surrogate_mre", 0.0)) for item in target_records]
        best_bands = [
            float(item["surrogate_metrics"].get("best_of_k_surrogate_mre_bands_2_10", 0.0))
            for item in target_records
            if item["surrogate_metrics"].get("best_of_k_surrogate_mre_bands_2_10") is not None
        ]
        best_full = [
            float(item["surrogate_metrics"].get("best_of_k_surrogate_mre_full", 0.0))
            for item in target_records
            if item["surrogate_metrics"].get("best_of_k_surrogate_mre_full") is not None
        ]
        candidate_time = [float(item["candidate_sampling_time_s"]) for item in target_records]
        rank_time = [float(item["surrogate_metrics"].get("surrogate_ranking_time_s", 0.0)) for item in target_records]
        infer_time = [float(item["surrogate_metrics"].get("inference_time_per_sample_ms", 0.0)) for item in target_records]
        filter_ratio = [float(item["filter_metrics"].get("filter_pass_ratio", 0.0)) for item in target_records]
        cross_disagreement = [
            float(item["surrogate_metrics"].get("cross_surrogate_disagreement_bands_2_10", 0.0))
            for item in target_records
            if item["surrogate_metrics"].get("cross_surrogate_disagreement_bands_2_10") is not None
        ]
        gap_descriptor = [
            float(item["surrogate_metrics"].get("gap_descriptor_error", 0.0))
            for item in target_records
            if item["surrogate_metrics"].get("gap_descriptor_error") is not None
        ]
    else:
        validity = unique = diversity = nn_min = nn_p10 = nn_mean = duplicate_clusters = largest_duplicate_clusters = []
        binary_diversity = morphology = best = best_bands = best_full = candidate_time = rank_time = infer_time = []
        filter_ratio = cross_disagreement = gap_descriptor = []
        per_target_duplicate_diagnostics = []

    metrics = {
        "targets": int(len(target_records)),
        "candidate_dim": int(candidate_dim),
        "candidate_sampling_time_s": float(sum(candidate_time)),
        "surrogate_ranking_time_s": float(sum(rank_time)),
        "inference_time_per_sample_ms": float(np.mean(infer_time) if infer_time else 0.0),
        "candidate_sampling_time_per_target_ms": float(1000.0 * np.mean(candidate_time) if candidate_time else 0.0),
        "validity_rate": float(np.mean(validity) if validity else 0.0),
        "unique_rate": float(np.mean(unique) if unique else 0.0),
        "diversity_hamming": float(np.mean(diversity) if diversity else 0.0),
        "nearest_neighbor_hamming_min": float(np.min(nn_min) if nn_min else 0.0),
        "nearest_neighbor_hamming_p10": float(np.mean(nn_p10) if nn_p10 else 0.0),
        "nearest_neighbor_hamming_mean": float(np.mean(nn_mean) if nn_mean else 0.0),
        "duplicate_cluster_count": float(np.mean(duplicate_clusters) if duplicate_clusters else 0.0),
        "largest_duplicate_cluster_fraction": float(
            np.mean(largest_duplicate_clusters) if largest_duplicate_clusters else 0.0
        ),
        "binary_diversity_hamming": float(np.mean(binary_diversity) if binary_diversity else 0.0),
        "morphology_score": float(np.mean(morphology) if morphology else 0.0),
        "best_of_k_surrogate_mre": float(np.mean(best) if best else 0.0),
        "best_of_k_surrogate_mre_bands_2_10": float(np.mean(best_bands) if best_bands else 0.0),
        "best_of_k_surrogate_mre_full": float(np.mean(best_full) if best_full else 0.0),
        "cross_surrogate_disagreement_bands_2_10": float(np.mean(cross_disagreement) if cross_disagreement else 0.0),
        "gap_descriptor_error": float(np.mean(gap_descriptor) if gap_descriptor else 0.0),
        "filter_pass_ratio": float(np.mean(filter_ratio) if filter_ratio else 0.0),
        "wall_time_total_s": float(time.perf_counter() - wall_start),
        "batch_size": int(cfg.n_candidates),
        "effective_batch_size": int(cfg.n_candidates),
        "hard_duplicate_diagnostics": {
            "global_mean": {
                "unique_rate": float(np.mean(unique) if unique else 0.0),
                "diversity_hamming": float(np.mean(diversity) if diversity else 0.0),
                "nearest_neighbor_hamming_min": float(np.min(nn_min) if nn_min else 0.0),
                "nearest_neighbor_hamming_p10": float(np.mean(nn_p10) if nn_p10 else 0.0),
                "nearest_neighbor_hamming_mean": float(np.mean(nn_mean) if nn_mean else 0.0),
                "duplicate_cluster_count": float(np.mean(duplicate_clusters) if duplicate_clusters else 0.0),
                "largest_duplicate_cluster_fraction": float(
                    np.mean(largest_duplicate_clusters) if largest_duplicate_clusters else 0.0
                ),
            },
            "per_target": per_target_duplicate_diagnostics,
        },
        **device_metadata_with_peak(device_info, torch),
    }
    return target_records, metrics


def run_inverse_sample(config_path: str | Path) -> Path:
    cfg = prepare_sample_config(load_inverse_run_config(config_path))
    torch = require_torch()
    device_info = resolve_runtime_device(cfg, torch)
    run_dir = make_run_dir(cfg.experiment_id, runs_dir=cfg.runs_dir, run_dir=cfg.run_dir)
    run_start = datetime.now().astimezone()
    run_meta = {
        "script": "phc2d inverse sample",
        "config_path": str(cfg.source_path),
        "dataset_path": str(cfg.dataset_path),
        "experiment_id": cfg.experiment_id,
        "validation_boundary": "inverse_surrogate_side_no_mpb_meep"
        if not cfg.allow_mock_surrogate
        else "inverse_chain_smoke",
        "pid": os.getpid(),
        "start_timestamp": run_start.isoformat(),
        **collect_device_metadata(device_info, cfg.runtime),
    }
    logger = setup_logging(
        log_file=run_dir / "run.log",
        run_meta=run_meta,
    )
    write_resolved_config(run_dir, cfg.to_resolved_yaml())
    ensure_figures_dir(run_dir)

    wall_start = time.perf_counter()
    target_records, metrics = run_sample(cfg, run_dir, torch=torch, device_info=device_info)
    write_history(
        run_dir / "history.csv",
        [
            {
                "stage": "sample",
                "target_id": item["target_id"],
                "target_index": int(item["target_index"]),
                "candidate_count_raw": float(
                    len(item.get("raw_candidates", [])) if isinstance(item.get("raw_candidates"), list) else 0
                ),
                "candidate_count_filtered": float(
                    len(item.get("candidates", [])) if isinstance(item.get("candidates"), list) else 0
                ),
                "best_of_k_surrogate_mre": float(item.get("surrogate_metrics", {}).get("best_of_k_surrogate_mre", 0.0)),
            }
            for item in target_records
        ],
    )
    write_metrics(run_dir, metrics)
    write_results(
        run_dir,
        {
            "action": "inverse sample",
            "stage": cfg.stage,
            "run_dir": str(run_dir),
            "experiment_id": cfg.experiment_id,
            "dataset_path": str(cfg.dataset_path),
        },
    )
    try:
        plot_metric_report(metrics, run_dir / "figures" / "metrics.png", title="inverse sample metrics")
    except Exception:
        logger.warning("Could not write inverse sample metric figure.")
    logger.info("Inverse sample finished: %s", run_dir)
    run_meta.update(metrics)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    return run_dir

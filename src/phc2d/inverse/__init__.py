"""Inverse-design contracts and adapters.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

import numpy as np

from phc2d.inverse.config import DispersionInverseConfig, GenerativeInverseConfig
from phc2d.inverse.generative.full_cell.codec import (
    FULL_CELL_ANALYTIC_CODEC_VERSION,
    FULL_CELL_ANALYTIC_OUTPUT_REPR,
    FULL_CELL_VARIANTS,
    FullCellAnalyticCodec,
    fit_full_cell_analytic_codecs,
    fit_full_cell_analytic_codecs_from_hdf5,
    full_cell_variant_id,
    load_full_cell_analytic_codecs,
    save_full_cell_analytic_codecs,
)
from phc2d.inverse.generative.full_cell.config import (
    load_full_cell_stage_a_preflight_config,
    load_full_cell_stage_a_train_config,
)
from phc2d.inverse.generative.full_cell.datasets import (
    FullCellInverseVariantDataset,
    load_full_cell_inverse_variant_datasets,
)
from phc2d.inverse.generative.full_cell.preflight import run_full_cell_stage_a_preflight
from phc2d.inverse.generative.full_cell.training import run_full_cell_stage_a_train
from phc2d.models.generative.analytic_stage_a import FULL_CELL_STAGE_A_METHODS
from phc2d.inverse.candidates import (
    CandidateBatch,
    GenerativeInverseAdapter,
    candidate_batch_metrics,
    diversity_hamming,
    fill_fraction,
    nearest_neighbor_hamming,
    nearest_neighbor_hamming_p10,
    nearest_neighbor_hamming_stats,
    separated_candidate_indices,
    unique_rate,
    validity_rate,
)
from phc2d.inverse.morphology import (
    binary_morphology_metrics,
    candidate_morphology_metrics,
    morphology_score,
)
from phc2d.inverse.selection import (
    SurrogatePredictor,
    SurrogateRankingResult,
    mean_relative_error,
    rank_candidates,
)
from phc2d.inverse.diagnostics import run_inverse_design_diagnostic, run_inverse_diagnose
from phc2d.inverse.target_manifest import TargetManifest
from phc2d.inverse.generative.diffusion import (
    ConditionSpec,
    ConditionVectorizer,
    DiffusionModel,
    DiffusionModelConfig,
    DiffusionSampler,
    NoiseScheduler,
    classifier_free_guidance,
    diffusion_loss,
    flow_nll,
    mdn_negative_log_likelihood,
    parameter_count,
    vae_loss,
)
from phc2d.inverse.generative.flow_matching import euler_sample, flow_matching_loss, linear_probability_path


def run_inverse_train(config_path: str | Path) -> Path:
    """Train an inverse generator using the configured frozen surrogate."""
    from phc2d.inverse.generative.training import run_inverse_train as train

    return train(config_path)


def run_inverse_objective_train(config_path: str | Path) -> Path:
    """Fine-tune an inverse generator with the configured surrogate objective."""
    from phc2d.inverse.generative.objective_training import run_inverse_objective_train as train

    return train(config_path)


def run_inverse_sample(config_path: str | Path) -> Path:
    """Sample inverse-design candidates and return the run directory."""
    from phc2d.inverse.generative.sampling import run_inverse_sample as sample

    return sample(config_path)


def run_inverse_rerank(config_path: str | Path) -> Path:
    """Rerank existing candidates with the configured surrogate."""
    from phc2d.inverse.generative.reranking import run_inverse_rerank as rerank

    return rerank(config_path)


def run_inverse_eval(config_path: str | Path, *, selected_only: bool = True) -> Path:
    """Evaluate inverse candidates using the configured replay protocol."""
    from phc2d.inverse.generative.evaluation import run_inverse_eval as evaluate

    return evaluate(config_path, selected_only=selected_only)


def run_a2_benchmark(
    config_path: str | Path,
    *,
    stage: str,
    run_dir: str | Path | None = None,
    solver_fn: Callable[..., tuple[np.ndarray, dict[str, Any]]] | None = None,
) -> Path:
    """Run a single resumable A2 benchmark stage."""
    from phc2d.workflows.inverse.generator_comparison.run import run_a2_benchmark as run

    return run(config_path, stage=stage, run_dir=run_dir, solver_fn=solver_fn)


__all__ = [
    "CandidateBatch",
    "DispersionInverseConfig",
    "GenerativeInverseAdapter",
    "GenerativeInverseConfig",
    "FULL_CELL_ANALYTIC_CODEC_VERSION",
    "FULL_CELL_ANALYTIC_OUTPUT_REPR",
    "FULL_CELL_VARIANTS",
    "FULL_CELL_STAGE_A_METHODS",
    "FullCellAnalyticCodec",
    "FullCellInverseVariantDataset",
    "SurrogatePredictor",
    "SurrogateRankingResult",
    "binary_morphology_metrics",
    "candidate_batch_metrics",
    "candidate_morphology_metrics",
    "diversity_hamming",
    "fill_fraction",
    "fit_full_cell_analytic_codecs",
    "fit_full_cell_analytic_codecs_from_hdf5",
    "full_cell_variant_id",
    "mean_relative_error",
    "morphology_score",
    "nearest_neighbor_hamming",
    "nearest_neighbor_hamming_p10",
    "nearest_neighbor_hamming_stats",
    "separated_candidate_indices",
    "rank_candidates",
    "load_full_cell_analytic_codecs",
    "load_full_cell_inverse_variant_datasets",
    "load_full_cell_stage_a_preflight_config",
    "load_full_cell_stage_a_train_config",
    "save_full_cell_analytic_codecs",
    "unique_rate",
    "validity_rate",
    "run_inverse_eval",
    "run_inverse_design_diagnostic",
    "run_inverse_diagnose",
    "run_inverse_objective_train",
    "run_inverse_rerank",
    "run_inverse_sample",
    "run_inverse_train",
    "run_full_cell_stage_a_preflight",
    "run_full_cell_stage_a_train",
    "run_a2_benchmark",
    "TargetManifest",
    "ConditionSpec",
    "ConditionVectorizer",
    "DiffusionModel",
    "DiffusionModelConfig",
    "DiffusionSampler",
    "NoiseScheduler",
    "classifier_free_guidance",
    "diffusion_loss",
    "flow_nll",
    "mdn_negative_log_likelihood",
    "parameter_count",
    "vae_loss",
    "euler_sample",
    "flow_matching_loss",
    "linear_probability_path",
]

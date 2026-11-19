"""Inverse-design contracts and adapters.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.inverse.config import DispersionInverseConfig, GenerativeInverseConfig
from phc2d.inverse.full_cell_codec import (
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
from phc2d.inverse.full_cell_training import (
    FULL_CELL_STAGE_A_METHODS,
    FullCellInverseVariantDataset,
    load_full_cell_stage_a_preflight_config,
    load_full_cell_stage_a_train_config,
    load_full_cell_inverse_variant_datasets,
    run_full_cell_stage_a_preflight,
    run_full_cell_stage_a_train,
)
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
import os

if os.environ.get("PHC2D_LIGHT_IMPORT") != "1":
    from phc2d.inverse.runner import (
        run_inverse_eval,
        run_inverse_objective_train,
        run_inverse_rerank,
        run_inverse_sample,
        run_inverse_train,
    )
else:
    run_inverse_eval = None
    run_inverse_objective_train = None
    run_inverse_rerank = None
    run_inverse_sample = None
    run_inverse_train = None
from phc2d.inverse.diagnostics import run_inverse_design_diagnostic, run_inverse_diagnose
from phc2d.inverse.benchmark import run_a2_benchmark
from phc2d.inverse.target_manifest import TargetManifest
from phc2d.inverse.diffusion import (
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
from phc2d.inverse.flow_matching import euler_sample, flow_matching_loss, linear_probability_path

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

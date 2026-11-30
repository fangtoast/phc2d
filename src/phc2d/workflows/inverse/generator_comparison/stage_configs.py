"""Derive per-stage A2 inverse configs from the frozen benchmark protocol.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from phc2d.data import load_forward_dataset
from phc2d.inverse.config import config_mapping
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config,
    protocol_config,
    read_config,
    surrogate_variants,
)


def surrogate_config(variant: Mapping[str, Any]) -> dict[str, Any]:
    """Select the runtime settings carried by a frozen surrogate variant."""
    keys = ("kind", "model_name", "input_repr", "protocol", "seed")
    result = {
        key: variant[key]
        for key in keys
        if key in variant and variant[key] is not None
    }
    result["checkpoint_path"] = str(variant["checkpoint_path"])
    return result


def method_train_config(
    cfg: Mapping[str, Any],
    method: str,
    *,
    run_dir: Path,
) -> dict[str, Any]:
    """Build the training config for one A2 generator and method."""
    training = config_mapping(cfg.get("training"), name="training")
    method_cfg = config_mapping(config_mapping(cfg.get("methods"), name="methods")[method], name=f"methods.{method}")
    checkpoint = config_mapping(cfg.get("checkpoints"), name="checkpoints")["ranking_forward"]
    return {
        "experiment": {
            "experiment_id": f"{protocol_config(cfg)['id']}_{method}_train",
            "family": "research",
            "stage": "a2_single_seed_validation_selection",
        },
        "dataset": {
            "path": str(dataset_config(cfg)["path"]),
            "condition_target": "Wh",
            "output_repr": "rho_wedge",
            "target_split": "val",
        },
        "model": {
            "name": method_cfg["model_name"],
            "seed": 0,
            "seeds": [0],
            "mode_count": int(method_cfg.get("mode_count", 1)),
            "latent_dim": int(method_cfg.get("latent_dim", 32)),
            "hidden_dim": int(method_cfg.get("hidden_dim", 256)),
            "depth": int(method_cfg.get("depth", 4)),
        },
        "surrogate": {
            "kind": "forward",
            "checkpoint_path": str(checkpoint["path"]),
            "model_name": str(checkpoint["model_name"]),
            "input_repr": str(checkpoint.get("input_repr", "epsilon_grid")),
        },
        "runtime": dict(config_mapping(cfg.get("runtime"), name="runtime")),
        "inverse": {
            "train_epochs": int(training["epochs"]),
            "checkpoint_epochs": [int(item) for item in training["checkpoint_epochs"]],
            "train_batch_size": int(training["batch_size"]),
            "learning_rates": [float(item) for item in training["learning_rates"]],
            "learning_rate": float(training["learning_rates"][0]),
            "optimizer": str(training.get("optimizer", "adamw")),
            "weight_decay": float(training.get("weight_decay", 1.0e-5)),
            "n_candidates": int(protocol_config(cfg)["requested_k"]),
            "surrogate_top_m": int(protocol_config(cfg)["replay_top_m"]),
            "threshold": float(protocol_config(cfg)["threshold"]),
            "candidate_separation": {
                "enabled": True,
                "deduplicate_binary": True,
                "min_hamming": str(protocol_config(cfg)["minimum_normalized_hamming"]),
            },
            "allow_mock_generator": False,
            "allow_mock_surrogate": False,
        },
        "replay": {"enabled": False},
        "output": {"runs_dir": "runs", "run_dir": str(run_dir)},
    }


def method_objective_bridge_config(
    cfg: Mapping[str, Any],
    method: str,
    *,
    run_dir: Path,
) -> dict[str, Any]:
    """Bind a warm start and diagnostic query surrogate to objective training."""
    training = config_mapping(cfg.get("training"), name="training")
    objective = dict(config_mapping(training.get("objective"), name="training.objective"))
    diagnostic = config_mapping(config_mapping(cfg.get("checkpoints"), name="checkpoints")["diagnostic_query"])
    objective["secondary_surrogate"] = {
        "kind": "query",
        "checkpoint_path": str(diagnostic["path"]),
        "model_name": str(diagnostic["model_name"]),
        "input_repr": str(diagnostic.get("input_repr", "epsilon_grid")),
        "protocol": str(diagnostic.get("protocol", "unseen_structure_all_k")),
    }
    stage_cfg = method_train_config(cfg, method, run_dir=run_dir)
    inverse = config_mapping(stage_cfg["inverse"], name="inverse")
    warm_start = config_mapping(
        config_mapping(training.get("warm_start"), name="training.warm_start")[method],
        name=f"training.warm_start.{method}",
    )
    learning_rate = float(training["learning_rate"])
    inverse.update(
        {
            "train_epochs": int(training["epochs"]),
            "checkpoint_epochs": [int(item) for item in training["checkpoint_epochs"]],
            "learning_rate": learning_rate,
            "learning_rates": [learning_rate],
            "generator_checkpoint_path": str(warm_start["path"]),
            "ranking": {
                "error_metric": "bands_2_10_mre",
                "objective": objective,
            },
        }
    )
    stage_cfg["experiment"]["stage"] = "a2_single_seed_objective_bridge"
    stage_cfg["inverse"] = inverse
    return stage_cfg


def surrogate_ablation_sample_config(
    cfg: Mapping[str, Any],
    *,
    run_dir: Path,
) -> dict[str, Any]:
    """Configure one generator pool shared by the frozen surrogate rankers."""
    protocol = protocol_config(cfg)
    dataset = dataset_config(cfg)
    candidate_generation = config_mapping(
        cfg.get("candidate_generation"),
        name="candidate_generation",
    )
    generator = config_mapping(
        candidate_generation.get("generator_checkpoint"),
        name="candidate_generation.generator_checkpoint",
    )
    generator_model = config_mapping(
        candidate_generation.get("model"),
        name="candidate_generation.model",
    )
    variants = {str(item["id"]): item for item in surrogate_variants(cfg)}
    reference_id = str(config_mapping(cfg["surrogate_matrix"], name="surrogate_matrix")["reference_id"])
    reference = variants[reference_id]
    return {
        "experiment": {
            "experiment_id": f"{protocol['id']}_frozen_candidate_pool",
            "family": "research",
            "stage": "a2_surrogate_ablation_frozen_candidate_sampling",
        },
        "dataset": {
            "path": str(dataset["path"]),
            "condition_target": "Wh",
            "output_repr": "rho_wedge",
            "target_split": "val",
            "target_manifest_path": str(dataset["target_manifest_path"]),
        },
        "model": {
            "name": str(generator_model.get("name", "mixture_conditional_generator")),
            "seed": int(generator.get("seed", 0)),
            "seeds": [int(generator.get("seed", 0))],
            "mode_count": int(generator_model.get("mode_count", 4)),
            "latent_dim": int(generator_model.get("latent_dim", 32)),
            "hidden_dim": int(generator_model.get("hidden_dim", 256)),
            "depth": int(generator_model.get("depth", 4)),
        },
        "surrogate": surrogate_config(reference),
        "runtime": dict(config_mapping(cfg.get("runtime"), name="runtime")),
        "inverse": {
            "generator_checkpoint_path": str(generator["path"]),
            "n_candidates": int(candidate_generation["n_candidates"]),
            "surrogate_top_m": int(protocol["replay_top_m"]),
            "threshold": float(protocol["threshold"]),
            "candidate_separation": {
                "enabled": True,
                "deduplicate_binary": True,
                "min_hamming": str(protocol["minimum_normalized_hamming"]),
            },
            "allow_mock_generator": False,
            "allow_mock_surrogate": False,
            "ranking": {"error_metric": "bands_2_10_mre"},
        },
        "replay": {"enabled": False},
        "output": {"runs_dir": "runs", "run_dir": str(run_dir)},
    }


def surrogate_ablation_rerank_config(
    cfg: Mapping[str, Any],
    *,
    candidates_path: Path,
    run_dir: Path,
) -> dict[str, Any]:
    """Configure the rankers to evaluate the same saved candidate pool."""
    protocol = protocol_config(cfg)
    variants = surrogate_variants(cfg)
    reference_id = str(config_mapping(cfg["surrogate_matrix"], name="surrogate_matrix")["reference_id"])
    strategies = [
        {"id": str(variant["id"]), **surrogate_config(variant)}
        for variant in variants
    ]
    return {
        "experiment": {
            "experiment_id": f"{protocol['id']}_seven_surrogate_rerank",
            "family": "research",
            "stage": "inverse_surrogate_rerank_no_mpb_meep",
        },
        "dataset": {
            "path": str(dataset_config(cfg)["path"]),
            "condition_target": "Wh",
            "output_repr": "rho_wedge",
            "target_split": "val",
            "target_manifest_path": str(dataset_config(cfg)["target_manifest_path"]),
        },
        "model": {"name": "mixture_conditional_generator", "seed": 0, "seeds": [0]},
        "surrogate": surrogate_config(
            next(item for item in variants if str(item["id"]) == reference_id)
        ),
        "runtime": dict(config_mapping(cfg.get("runtime"), name="runtime")),
        "inverse": {
            "n_candidates": int(protocol["requested_k"]),
            "surrogate_top_m": int(protocol["replay_top_m"]),
            "threshold": float(protocol["threshold"]),
            "allow_mock_generator": False,
            "allow_mock_surrogate": False,
            "ranking": {"error_metric": "bands_2_10_mre"},
        },
        "rerank": {
            "candidates_path": str(candidates_path),
            "top_m": int(protocol["replay_top_m"]),
            "primary_strategy": reference_id,
            "strategies": strategies,
        },
        "replay": {"enabled": False},
        "metrics": {
            "include": [
                "best_of_k_surrogate_mre_bands_2_10_pct",
                "selection_overlap_with_primary",
                "surrogate_ranking_time_s",
                "inference_time_per_sample_ms",
                "wall_time_total_s",
                "peak_gpu_memory_mb",
            ]
        },
        "output": {"runs_dir": "runs", "run_dir": str(run_dir)},
    }


def surrogate_pilot_replay_config(
    cfg: Mapping[str, Any],
    *,
    strategy_candidates_path: Path,
    target_indices_path: Path,
    run_dir: Path,
) -> dict[str, Any]:
    """Bind selected candidates and validation targets to the MPB pilot protocol."""
    protocol = protocol_config(cfg)
    pilot = config_mapping(cfg.get("pilot"), name="pilot")
    bundle = load_forward_dataset(dataset_config(cfg)["path"])
    first_primary_band = 2 if int(bundle.nb) >= 2 else 1
    return {
        "experiment": {
            "experiment_id": f"{protocol['id']}_pilot_replay",
            "family": "research",
            "stage": "inverse_strategy_candidate_mpb_pilot",
        },
        "dataset": {
            "path": str(dataset_config(cfg)["path"]),
            "condition_target": "Wh",
            "output_repr": "rho_wedge",
            "target_split": "val",
        },
        "model": {"name": "mixture_conditional_generator", "seed": 0, "seeds": [0]},
        "inverse": {
            "n_candidates": int(protocol["requested_k"]),
            "surrogate_top_m": int(protocol["replay_top_m"]),
            "threshold": float(protocol["threshold"]),
        },
        "replay": {
            "enabled": True,
            "backend": str(pilot.get("backend", "real_mpb")),
            "require_real_mpb": True,
            "environment": "WSL Ubuntu + conda meep_env",
            "candidates_path": str(strategy_candidates_path),
            "target_indices_path": str(target_indices_path),
            "n_targets": len(pilot["target_positions"]),
            "selection_unit": "target_index",
            "replay_top_m": int(protocol["replay_top_m"]),
            "primary_band_range": [first_primary_band, int(bundle.nb)],
            "timeout_seconds": float(pilot.get("timeout_seconds", 900.0)),
        },
        "solver": dict(config_mapping(cfg.get("solver"), name="solver")),
        "metrics": {
            "band_ranges": {
                "bands_1_10": [1, int(bundle.nb)],
                "bands_2_10": [first_primary_band, int(bundle.nb)],
            }
        },
        "output": {"runs_dir": "runs", "run_dir": str(run_dir)},
    }


def postrepair_checkpoint_eval_config(
    cfg: Mapping[str, Any],
    *,
    variant: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    run_dir: Path,
) -> dict[str, Any]:
    """Build one private validation config without changing the public CLI."""

    training_path = Path(str(variant["training_config_path"]))
    resolved = read_config(training_path)
    protocol = protocol_config(cfg)
    dataset = dict(config_mapping(resolved.get("dataset"), name="training.dataset"))
    dataset.update(
        {
            "path": str(dataset_config(cfg)["path"]),
            "target_split": "val",
            "target_limit": None,
            "target_selection_seed": None,
            "target_manifest_path": str(dataset_config(cfg)["target_manifest_path"]),
        }
    )
    inverse = dict(config_mapping(resolved.get("inverse"), name="training.inverse"))
    inverse.update(
        {
            "generator_checkpoint_path": str(checkpoint["path"]),
            "n_candidates": int(protocol["requested_k"]),
            "surrogate_top_m": int(protocol["replay_top_m"]),
            "seed": int(protocol["seed"]),
            "seeds": [int(protocol["seed"])],
            "candidate_seed_offset": 0,
            "surrogate_seed_offset": 0,
            "replay_seed_offset": 0,
            "allow_mock_generator": False,
            "allow_mock_surrogate": False,
        }
    )
    primary = {
        key: value
        for key, value in config_mapping(
            variant["primary_ranker"],
            name=f"{variant['id']}.primary_ranker",
        ).items()
        if key not in {"sha256", "k_path_sha256", "read_only", "id"}
    }
    return {
        **resolved,
        "experiment": {
            "experiment_id": f"{protocol['id']}_{variant['id']}_epoch{int(checkpoint['epoch'])}_validation",
            "family": "research",
            "stage": "postrepair_validation_checkpoint_selection",
        },
        "dataset": dataset,
        "inverse": inverse,
        "surrogate": primary,
        "runtime": dict(config_mapping(cfg.get("runtime"), name="runtime")),
        "replay": {"enabled": False},
        "output": {"runs_dir": "runs", "run_dir": str(run_dir)},
    }


def postrepair_replay_config(
    cfg: Mapping[str, Any],
    *,
    candidates_path: Path,
    target_manifest_path: Path,
    run_dir: Path,
    top_m: int,
    n_targets: int,
    stage: str,
) -> dict[str, Any]:
    """Build the replay config for a frozen post-repair candidate and target manifest."""
    bundle = load_forward_dataset(str(dataset_config(cfg)["path"]))
    first_primary_band = 2 if int(bundle.nb) >= 2 else 1
    return {
        "experiment": {
            "experiment_id": f"{protocol_config(cfg)['id']}_{stage}",
            "family": "research",
            "stage": stage,
        },
        "dataset": {
            "path": str(dataset_config(cfg)["path"]),
            "condition_target": "Wh",
            "output_repr": "rho_wedge",
            "target_split": "val",
        },
        "model": {"name": "mixture_conditional_generator", "seed": 0, "seeds": [0]},
        "inverse": {
            "n_candidates": int(protocol_config(cfg)["requested_k"]),
            "surrogate_top_m": int(top_m),
            "threshold": float(protocol_config(cfg)["threshold"]),
        },
        "replay": {
            "enabled": True,
            "backend": "real_mpb",
            "require_real_mpb": True,
            "environment": "WSL Ubuntu + conda meep_env",
            "strategy_candidates_path": str(candidates_path),
            "target_indices_path": str(target_manifest_path),
            "n_targets": int(n_targets),
            "selection_unit": "target_index",
            "replay_top_m": int(top_m),
            "primary_band_range": [first_primary_band, int(bundle.nb)],
            "timeout_seconds": float(
                config_mapping(cfg.get("pilot"), name="pilot").get("timeout_seconds", 900.0)
            ),
        },
        "solver": dict(config_mapping(cfg.get("solver"), name="solver")),
        "metrics": {
            "band_ranges": {
                "bands_1_10": [1, int(bundle.nb)],
                "bands_2_10": [first_primary_band, int(bundle.nb)],
            }
        },
        "output": {"runs_dir": "runs", "run_dir": str(run_dir)},
    }


def surrogate_objective_arm_config(
    cfg: Mapping[str, Any],
    *,
    variant: Mapping[str, Any],
    run_dir: Path,
) -> dict[str, Any]:
    """Configure primary-surrogate objective training for one selected variant."""
    training = config_mapping(cfg.get("training"), name="training")
    objective = dict(config_mapping(training.get("objective"), name="training.objective"))
    objective["cross_surrogate_weight"] = 0.0
    objective.pop("secondary_surrogate", None)
    warm_start = config_mapping(training.get("warm_start"), name="training.warm_start")
    model = config_mapping(training.get("model"), name="training.model")
    dataset = dataset_config(cfg)
    return {
        "experiment": {
            "experiment_id": f"{protocol_config(cfg)['id']}_{variant['id']}_seed0",
            "family": "research",
            "stage": "a2_surrogate_primary_only_objective_bridge",
        },
        "dataset": {
            "path": str(dataset["path"]),
            "condition_target": "Wh",
            "output_repr": "rho_wedge",
            "target_split": "val",
            "target_manifest_path": str(dataset["target_manifest_path"]),
        },
        "model": {
            "name": str(model.get("name", "mixture_conditional_generator")),
            "seed": 0,
            "seeds": [0],
            "mode_count": int(model.get("mode_count", 4)),
            "latent_dim": int(model.get("latent_dim", 32)),
            "hidden_dim": int(model.get("hidden_dim", 256)),
            "depth": int(model.get("depth", 4)),
        },
        "surrogate": surrogate_config(variant),
        "runtime": dict(config_mapping(cfg.get("runtime"), name="runtime")),
        "inverse": {
            "train_epochs": int(training["epochs"]),
            "checkpoint_epochs": [int(item) for item in training["checkpoint_epochs"]],
            "train_batch_size": int(training["batch_size"]),
            "learning_rate": float(training["learning_rate"]),
            "learning_rates": [float(training["learning_rate"])],
            "optimizer": str(training.get("optimizer", "adamw")),
            "weight_decay": float(training.get("weight_decay", 1.0e-5)),
            "generator_checkpoint_path": str(warm_start["path"]),
            "n_candidates": int(protocol_config(cfg)["requested_k"]),
            "surrogate_top_m": int(protocol_config(cfg)["replay_top_m"]),
            "threshold": float(protocol_config(cfg)["threshold"]),
            "candidate_separation": {
                "enabled": True,
                "deduplicate_binary": True,
                "min_hamming": str(protocol_config(cfg)["minimum_normalized_hamming"]),
            },
            "allow_mock_generator": False,
            "allow_mock_surrogate": False,
            "ranking": {
                "error_metric": "bands_2_10_mre",
                "objective": objective,
            },
        },
        "evaluation": {
            "selection_split": "val",
            "target_manifest_path": str(dataset["target_manifest_path"]),
            "other_surrogates_role": "read_only_diagnostic_no_backpropagation",
        },
        "replay": {"enabled": False},
        "output": {"runs_dir": "runs", "run_dir": str(run_dir)},
    }

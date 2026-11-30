"""Compare generator samples using the preregistered surrogate variants."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.inverse.config import config_mapping as _mapping
from phc2d.solvers.mpb_parallel import hash_array
from phc2d.workflows.inverse.generator_comparison import stage_configs
from phc2d.workflows.inverse.generator_comparison.artifacts import read_csv as _read_csv
from phc2d.workflows.inverse.generator_comparison.artifacts import (
    sha256_json as _sha256_json,
)
from phc2d.workflows.inverse.generator_comparison.artifacts import (
    write_csv as _write_csv,
)
from phc2d.workflows.inverse.generator_comparison.artifacts import (
    write_json as _atomic_json,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    dataset_config as _dataset_cfg,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    protocol_config as _protocol,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    read_config as _read_yaml,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    require_file_hash as _require_hash,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    sha256_file as _sha256_file,
)
from phc2d.workflows.inverse.generator_comparison.inputs import (
    target_indices as _target_indices,
)
from phc2d.workflows.inverse.generator_comparison.statistics import _spearman_permutation


def run_a2_surrogate_sample(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Freeze one reconstruction-generator candidate pool for all seven rankers."""

    from phc2d.inverse.candidates import candidate_pool_from_record as _candidate_pool_from_record
    from phc2d.inverse.generative.sampling import run_inverse_sample

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    decision_path = run / "preflight_decision.json"
    if not decision_path.is_file():
        raise FileNotFoundError("preflight_decision.json is required before surrogate sampling")
    decision = json.loads(decision_path.read_text(encoding="utf-8"))
    if str(decision.get("status")) != "pass" or not bool(decision.get("sampling_authorized")):
        raise RuntimeError("surrogate sampling is not authorized by preflight_decision.json")

    candidate_dir = run / "candidates"
    derived_config = stage_configs.surrogate_ablation_sample_config(cfg, run_dir=candidate_dir)
    config_out = run / "candidate_generation.yaml"
    config_out.write_text(
        yaml.safe_dump(derived_config, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    if not (candidate_dir / "candidates.json").is_file():
        run_inverse_sample(config_out)

    candidate_path = candidate_dir / "candidates.json"
    payload = json.loads(candidate_path.read_text(encoding="utf-8"))
    targets = payload.get("targets")
    if not isinstance(targets, list) or not targets:
        raise ValueError("frozen candidate pool contains no targets")
    expected_indices = _target_indices(cfg)
    actual_indices = [int(item["target_index"]) for item in targets]
    if actual_indices != expected_indices:
        raise ValueError("frozen candidate pool target order does not match the validation manifest")
    identity_rows: list[dict[str, Any]] = []
    health_rows: list[dict[str, Any]] = []
    for target in targets:
        pool = _candidate_pool_from_record(target)
        raw_metrics = _mapping(target.get("raw_metrics"), name="target.raw_metrics")
        filtered_metrics = _mapping(
            target.get("filtered_metrics"),
            name="target.filtered_metrics",
        )
        identity_rows.append(
            {
                "target_id": str(target.get("target_id", "")),
                "target_index": int(target["target_index"]),
                "requested_k": int(_protocol(cfg)["requested_k"]),
                "raw_k": int(raw_metrics.get("n_candidates", len(target.get("raw_candidates", ())))),
                "candidate_count": int(pool.shape[0]),
                "candidate_sha256": hash_array(np.asarray(pool, dtype=np.float32)),
            }
        )
        health_rows.append(
            {
                "target_id": str(target.get("target_id", "")),
                "target_index": int(target["target_index"]),
                "raw_k": int(raw_metrics.get("n_candidates", len(target.get("raw_candidates", ())))),
                "effective_k": int(pool.shape[0]),
                "validity_rate": float(filtered_metrics.get("validity_rate", 0.0)),
                "unique_rate": float(filtered_metrics.get("unique_rate", 0.0)),
                "hamming_diversity": float(filtered_metrics.get("diversity_hamming", 0.0)),
                "nearest_neighbor_hamming_p10": float(
                    filtered_metrics.get("nearest_neighbor_hamming_p10", 0.0)
                ),
                "fill_fraction": float(filtered_metrics.get("fill_fraction", 0.0)),
            }
        )
    candidate_generation = _mapping(
        cfg.get("candidate_generation"),
        name="candidate_generation",
    )
    generator = _mapping(
        candidate_generation.get("generator_checkpoint"),
        name="candidate_generation.generator_checkpoint",
    )
    manifest = {
        "version": 1,
        "status": "frozen",
        "validation_boundary": "validation_candidate_pool_no_mpb",
        "candidates_path": str(candidate_path),
        "candidates_sha256": _sha256_file(candidate_path),
        "generator_checkpoint_path": str(generator["path"]),
        "generator_checkpoint_sha256": str(generator["sha256"]),
        "generator_training_mode": str(candidate_generation["source_training_mode"]),
        "dataset_sha256": str(_dataset_cfg(cfg)["expected_sha256"]),
        "target_manifest_path": str(_dataset_cfg(cfg)["target_manifest_path"]),
        "target_manifest_sha256": str(_dataset_cfg(cfg)["target_manifest_sha256"]),
        "target_count": len(targets),
        "target_indices_sha256": _sha256_json(actual_indices),
        "candidate_identity_sha256": _sha256_json(identity_rows),
        "candidate_health": {
            "validity_rate_mean": float(
                np.mean([row["validity_rate"] for row in health_rows])
            ),
            "unique_rate_mean": float(np.mean([row["unique_rate"] for row in health_rows])),
            "effective_k_mean": float(np.mean([row["effective_k"] for row in health_rows])),
            "effective_k_p10": float(
                np.percentile([row["effective_k"] for row in health_rows], 10.0)
            ),
            "effective_k_min": int(min(row["effective_k"] for row in health_rows)),
            "hamming_diversity_mean": float(
                np.mean([row["hamming_diversity"] for row in health_rows])
            ),
            "nearest_neighbor_hamming_p10_mean": float(
                np.mean([row["nearest_neighbor_hamming_p10"] for row in health_rows])
            ),
        },
        "targets": identity_rows,
    }
    _write_csv(run / "candidate_health.csv", health_rows)
    _atomic_json(run / "candidate_pool_manifest.json", manifest)
    return candidate_dir


def _summarize_surrogate_screen(screen_dir: Path, *, reference_id: str) -> None:
    per_target = _read_csv(screen_dir / "per_target_strategy_metrics.csv")
    primary_by_target: dict[int, list[int]] = {}
    for row in per_target:
        if str(row["strategy_id"]) == reference_id:
            primary_by_target[int(row["target_index"])] = [
                int(item) for item in json.loads(str(row["ranked_indices"]))
            ]
    correlation_by_strategy: dict[str, list[float]] = {}
    overlap_by_strategy: dict[str, list[float]] = {}
    for row in per_target:
        strategy_id = str(row["strategy_id"])
        target_index = int(row["target_index"])
        primary = primary_by_target.get(target_index)
        if primary is None:
            raise ValueError(f"missing primary ranking for target {target_index}")
        current = [int(item) for item in json.loads(str(row["ranked_indices"]))]
        correlation_by_strategy.setdefault(strategy_id, []).append(
            _spearman_permutation(primary, current)
        )
        overlap_by_strategy.setdefault(strategy_id, []).append(
            float(row["selection_overlap_with_primary"])
        )
    leaderboard = _read_csv(screen_dir / "per_strategy_metrics.csv")
    candidate_manifest_path = screen_dir.parent / "candidate_pool_manifest.json"
    candidate_manifest = json.loads(candidate_manifest_path.read_text(encoding="utf-8"))
    candidate_health = _mapping(
        candidate_manifest.get("candidate_health"),
        name="candidate_pool_manifest.candidate_health",
    )
    enriched: list[dict[str, Any]] = []
    comparison_rows: list[dict[str, Any]] = []
    for row in leaderboard:
        strategy_id = str(row["strategy_id"])
        correlations = correlation_by_strategy.get(strategy_id, [])
        overlaps = overlap_by_strategy.get(strategy_id, [])
        mean_correlation = float(np.mean(correlations)) if correlations else float("nan")
        mean_overlap = float(np.mean(overlaps)) if overlaps else float("nan")
        enriched.append(
            {
                **row,
                "rank_spearman_with_primary": mean_correlation,
                "selection_overlap_with_primary": mean_overlap,
                **{
                    f"candidate_{key}": value
                    for key, value in candidate_health.items()
                },
            }
        )
        comparison_rows.append(
            {
                "strategy_id": strategy_id,
                "primary_strategy_id": reference_id,
                "target_count": len(correlations),
                "rank_spearman_with_primary": mean_correlation,
                "selection_overlap_with_primary": mean_overlap,
            }
        )
    _write_csv(screen_dir / "strategy_metrics.csv", enriched)
    _write_csv(screen_dir / "selection_overlap.csv", comparison_rows)


def run_a2_surrogate_screen(config_path: str | Path, *, run_dir: str | Path) -> Path:
    """Rerank one frozen validation candidate pool with all seven surrogates."""

    from phc2d.inverse.generative.reranking import run_inverse_rerank

    cfg = _read_yaml(config_path)
    run = Path(run_dir)
    candidate_manifest_path = run / "candidate_pool_manifest.json"
    if not candidate_manifest_path.is_file():
        raise FileNotFoundError("candidate_pool_manifest.json is required before surrogate screening")
    candidate_manifest = json.loads(candidate_manifest_path.read_text(encoding="utf-8"))
    candidates_path = Path(str(candidate_manifest["candidates_path"]))
    _require_hash(
        candidates_path,
        str(candidate_manifest["candidates_sha256"]),
        label="frozen candidate pool",
    )
    screen_dir = run / "screen"
    derived_config = stage_configs.surrogate_ablation_rerank_config(
        cfg,
        candidates_path=candidates_path,
        run_dir=screen_dir,
    )
    config_out = run / "surrogate_screen.yaml"
    config_out.write_text(
        yaml.safe_dump(derived_config, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    if not (screen_dir / "strategy_candidates.json").is_file():
        run_inverse_rerank(config_out)
    reference_id = str(_mapping(cfg["surrogate_matrix"], name="surrogate_matrix")["reference_id"])
    _summarize_surrogate_screen(screen_dir, reference_id=reference_id)
    return screen_dir

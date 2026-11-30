"""Orchestrate a native benchmark over frozen models, representations and seeds.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import time
from collections import Counter
from datetime import datetime
from pathlib import Path

from phc2d.data import (
    infer_dataset_schema,
    load_forward_dataset,
)
from phc2d.forward.config import load_forward_run_config
from phc2d.forward.training.run_context import (
    device_metadata_with_peak,
    finalize_run_meta,
    prepare_run,
    require_torch,
    resolve_runtime_device,
    write_history,
)
from phc2d.models import get_model_spec
from phc2d.plot.forward_metrics import save_metric_figure
from phc2d.runs import (
    write_metrics,
    write_resolved_config,
    write_results,
)
from phc2d.training import reset_peak_gpu_memory
from phc2d.workflows.forward.benchmark.evidence import (
    collect_case_meta,
    safe_load_json,
    write_benchmark_report,
    write_case_json,
    write_rows_csv,
)
from phc2d.workflows.forward.benchmark.fair_selection import (
    run_forward_fair_selection,
)
from phc2d.workflows.forward.benchmark.matrix import (
    BenchmarkDataset,
    execute_matrix,
)
from phc2d.workflows.forward.benchmark.protocol import (
    as_mapping,
    canonical_json,
    parse_benchmark_cases,
    sample_id_signature,
    sha256,
)
from phc2d.workflows.forward.benchmark.protocol import (
    dataset_hash as _dataset_hash,
)
from phc2d.workflows.forward.benchmark.protocol import (
    split_signature as _split_signature,
)


def run_forward_benchmark(config_path: str | Path) -> Path:
    """Run a small representation-and-model benchmark matrix."""
    from phc2d.forward.field_prediction.dense_k import (
        is_field_eigen_b4_dense_config,
        run_field_eigen_b4_dense_gate,
    )
    if is_field_eigen_b4_dense_config(config_path):
        return run_field_eigen_b4_dense_gate(config_path)
    from phc2d.forward.field_prediction.active_components import (
        is_field_eigen_v2_config,
        run_field_eigen_v2_benchmark,
    )
    if is_field_eigen_v2_config(config_path):
        return run_field_eigen_v2_benchmark(config_path)
    from phc2d.forward.field_prediction.supervised import (
        is_field_eigen_config,
        run_field_eigen_benchmark,
    )
    if is_field_eigen_config(config_path):
        return run_field_eigen_benchmark(config_path)
    wall_start = time.perf_counter()
    config = load_forward_run_config(config_path)
    raw = as_mapping(config.raw, name="config")
    fair_selection = as_mapping(raw.get("fair_selection"), name="fair_selection")
    if bool(fair_selection.get("enabled", False)):
        return run_forward_fair_selection(config, raw)
    experiment = as_mapping(raw.get("experiment"), name="experiment")
    stage = str(experiment.get("stage", "")).lower()
    if config.representation.output_target == "band_query" or "query" in stage:
        from phc2d.query import run_query_benchmark

        return run_query_benchmark(config_path)
    torch, _, _ = require_torch()
    benchmark_cases = parse_benchmark_cases(config, raw)
    if not benchmark_cases:
        raise ValueError("Benchmark config has no valid cases; add entries under model.cases/benchmark/matrix.")
    alias_cases = []
    for case in benchmark_cases:
        spec = get_model_spec(str(case["model"]))
        if spec.alias_of is not None:
            alias_cases.append(f"{spec.name}->alias_of:{spec.alias_of}")
    if alias_cases:
        joined = ", ".join(alias_cases)
        raise ValueError(
            "Benchmark matrices cannot include alias models as independent leaderboard cases. "
            f"Use the canonical model instead: {joined}"
        )

    prior_benchmark_runs = sorted(
        [p for p in config.runs_dir.glob(f"*/{config.experiment_id}_*") if p.is_dir()],
        key=lambda path: str(path),
    )
    device_info = resolve_runtime_device(config, torch)
    eval_device = device_info.torch_device
    reset_peak_gpu_memory(eval_device, torch_module=torch)
    run_dir, logger, run_meta = prepare_run(
        config,
        action="forward benchmark",
        run_dir_override=config.run_dir,
        device_info=device_info,
    )
    logger.info("Starting local forward benchmark; this is not MPB/Meep validation.")
    write_resolved_config(run_dir, config.to_resolved_yaml())

    schema = infer_dataset_schema(config.dataset_path)
    seeds = tuple(int(seed) for seed in getattr(config, "seeds", (config.seed,)))
    if not seeds:
        seeds = (int(config.seed),)
    learning_rates = tuple(float(lr) for lr in getattr(config, "learning_rates", ()))
    if not learning_rates:
        learning_rates = (float(config.learning_rate),)
    bundle = load_forward_dataset(config.dataset_path)
    split_signature = _split_signature(bundle)
    split_hash = sha256(canonical_json(split_signature))
    sample_signature = sample_id_signature(bundle)
    dataset_hash = _dataset_hash(config.dataset_path)
    expected_seed_set = set(seeds)
    expected_case_rows = len(benchmark_cases) * len(seeds) * len(learning_rates)
    reference_transform_signature = {
        "normalization": dict(config.representation.normalization),
        "input_repr": str(config.representation.input_repr),
        "output_target": str(config.representation.output_target),
        "relative_error_floor": float(config.relative_error_floor),
        "split": str(config.eval_split),
    }
    dataset = BenchmarkDataset(bundle, schema, dataset_hash, split_hash, sample_signature,
                               split_signature, reference_transform_signature)
    rows = execute_matrix(config, benchmark_cases, dataset=dataset, seeds=seeds, learning_rates=learning_rates,
                          run_dir=run_dir, device_info=device_info, torch=torch)
    case_rows, per_band_rows = rows.cases, rows.per_band
    model_identity_rows, case_output_rows, failed_cases = rows.identities, rows.completed, rows.failures

    leaderboard_path = run_dir / "leaderboard.csv"
    write_rows_csv(leaderboard_path, case_rows)
    write_history(run_dir / "history.csv", case_rows)
    write_rows_csv(run_dir / "per_band_metrics.csv", per_band_rows)
    write_case_json(
        run_dir / "model_identity_summary.json",
        {
            "config_path": str(config.source_path),
            "dataset_path": str(config.dataset_path),
            "identity_rows": model_identity_rows,
            "unique_architecture_fingerprints": sorted(
                {
                    str(row["architecture_fingerprint"])
                    for row in model_identity_rows
                    if row.get("architecture_fingerprint")
                }
            ),
            "alias_cases": [],
        },
    )

    case_run_meta = [collect_case_meta(row) for row in case_output_rows]
    case_ids = [row["case_id"] for row in case_rows]
    base_case_id_counts = Counter(row["base_case_id"] for row in case_rows)
    seed_coverage = {base_case_id: sorted({int(row["seed"]) for row in case_rows if row.get("base_case_id") == base_case_id}) for base_case_id in base_case_id_counts}
    train_case_dirs = [row["train_run"] for row in case_rows if row.get("train_run")]
    eval_case_dirs = [row["eval_run"] for row in case_rows if row.get("eval_run")]
    checkpoint_paths = [row.get("checkpoint_path") for row in case_rows if row.get("checkpoint_path")]
    baseline_transform = reference_transform_signature
    transform_checks = {
        "normalization": all(
            row.get("config_metric_domain", {}).get("normalization") == baseline_transform["normalization"]
            for row in case_rows
        ),
        "relative_error_floor": all(
            row.get("config_metric_domain", {}).get("relative_error_floor") == baseline_transform["relative_error_floor"]
            for row in case_rows
        ),
        "input_repr": all(
            row.get("config_metric_domain", {}).get("input_repr") == baseline_transform["input_repr"]
            for row in case_rows
        ),
        "output_target": all(
            row.get("config_metric_domain", {}).get("output_target") == baseline_transform["output_target"]
            for row in case_rows
        ),
        "split_signature": all(
            row.get("split_signature") == split_signature for row in case_rows
        ),
        "sample_signature": all(
            row.get("sample_id_signature") == sample_signature for row in case_rows
        ),
    }

    latest_runs = sorted([p for p in config.runs_dir.glob(f"*/{config.experiment_id}_*") if p.is_dir()], key=lambda path: str(path))
    run_meta_payload = safe_load_json(run_dir / "run.meta.json")
    run_case_pid_map = [row.get("train_run_pid") for row in case_run_meta] + [row.get("eval_run_pid") for row in case_run_meta]
    run_case_pid_map = [pid for pid in run_case_pid_map if pid is not None]
    process_audit = {
        "run_dir": str(run_dir),
        "run_meta_pid_present": "pid" in run_meta_payload,
        "run_meta_start_timestamp_present": "start_timestamp" in run_meta_payload,
        "run_meta_end_timestamp_present": "end_timestamp" in run_meta_payload,
        "run_meta_pid": run_meta_payload.get("pid"),
        "run_meta_start_timestamp": run_meta_payload.get("start_timestamp"),
        "run_meta_end_timestamp": run_meta_payload.get("end_timestamp"),
        "case_runs_with_pid": len(run_case_pid_map),
        "case_run_unique_pids": len(set(run_case_pid_map)),
        "case_run_pid_values": sorted({int(pid) for pid in run_case_pid_map}) if run_case_pid_map else [],
        "has_train_eval_pid_mismatch": any(
            (row.get("train_run_pid") is not None and row.get("eval_run_pid") is not None and row["train_run_pid"] != row["eval_run_pid"])
            for row in case_run_meta
        ),
        "multiple_benchmark_dirs_detected": len(latest_runs) > 1,
        "all_benchmark_dirs": [str(item) for item in latest_runs],
        "prior_benchmark_dirs": [str(item) for item in prior_benchmark_runs if item != run_dir],
    }

    integrity_payload = {
        "run_dir": str(run_dir),
        "run_name": f"{config.experiment_id}_{run_meta.get('start_timestamp', '')}",
        "config_path": str(config.source_path),
        "dataset_path": str(config.dataset_path),
        "dataset_hash": dataset_hash,
        "split_signature": split_signature,
        "sample_signature": sample_signature,
        "benchmark_wall_time_total_s": float(time.perf_counter() - wall_start),
        "expected_case_rows": expected_case_rows,
        "actual_case_rows": len(case_rows),
        "learning_rates": [float(item) for item in learning_rates],
        "n_failures": int(failed_cases),
        "leaderboard_rows": len(case_rows),
        "base_case_count": len(base_case_id_counts),
        "seed_coverage": {key: value for key, value in seed_coverage.items()},
        "cases_with_incomplete_seeds": {
            key: sorted(value)
            for key, value in seed_coverage.items()
            if set(value) != expected_seed_set
        },
        "duplicate_case_ids": [entry for entry, count in Counter(case_ids).items() if count > 1],
        "train_case_dir_collision": len(set(train_case_dirs)) < len(train_case_dirs),
        "eval_case_dir_collision": len(set(eval_case_dirs)) < len(eval_case_dirs),
        "checkpoint_collision": len(set(checkpoint_paths)) < len(checkpoint_paths),
        "case_run_meta": case_run_meta,
        "case_run_meta_presence_checks": {
            "train_eval_metas_present": len(case_run_meta),
            "all_cases_have_case_logs": all(
                row.get("train_case_log_exists") and row.get("eval_case_log_exists") for row in case_run_meta
            ),
            "all_case_metas_have_pid": all(
                row.get("train_run_has_pid") and row.get("eval_run_has_pid") for row in case_run_meta
            ),
            "all_case_metas_have_start_timestamp": all(
                row.get("train_run_has_start_timestamp") and row.get("eval_run_has_start_timestamp")
                for row in case_run_meta
            ),
            "all_case_metas_have_end_timestamp": all(
                row.get("train_run_has_end_timestamp") and row.get("eval_run_has_end_timestamp")
                for row in case_run_meta
            ),
        },
        "transform_consistency": transform_checks,
        "integrity_checks": {
            "benchmark_case_row_count_matches_expected": len(case_rows) == expected_case_rows,
            "base_case_count_matches_config": len(base_case_id_counts) == len(benchmark_cases),
            "all_base_cases_have_expected_seeds": all(
                set(values) == expected_seed_set for values in seed_coverage.values()
            ),
            "no_output_dir_collision": len(set(train_case_dirs)) == len(train_case_dirs)
            and len(set(eval_case_dirs)) == len(eval_case_dirs),
            "no_checkpoint_collision": len(set(checkpoint_paths)) == len(checkpoint_paths),
            "all_case_metas_have_pid": all(
                row.get("train_run_has_pid") and row.get("eval_run_has_pid")
                for row in case_run_meta
            )
            if case_run_meta
            else False,
            "all_case_metas_have_timestamps": all(
                row.get("train_run_has_start_timestamp")
                and row.get("train_run_has_end_timestamp")
                and row.get("eval_run_has_start_timestamp")
                and row.get("eval_run_has_end_timestamp")
                for row in case_run_meta
            )
            if case_run_meta
            else False,
            "all_cases_consistent_split": all(row.get("split_signature") == split_signature for row in case_rows),
            "all_cases_consistent_samples": all(
                row.get("sample_id_signature") == sample_signature for row in case_rows
            ),
            "all_cases_consistent_metric_domain": all(
                row.get("config_metric_domain") == reference_transform_signature for row in case_rows
            ),
        },
        "process_audit": process_audit,
    }
    write_case_json(run_dir / "integrity_audit.json", integrity_payload)
    write_case_json(run_dir / "integrity_summary.json", integrity_payload)

    benchmark_metrics = {
        "experiment_id": config.experiment_id,
        "wall_time_total_s": float(time.perf_counter() - wall_start),
        "cases": len(case_rows),
        "results_dir": str(run_dir),
        "dataset_path": str(config.dataset_path),
        "n_failures": int(failed_cases),
        **device_metadata_with_peak(device_info, torch),
    }
    write_metrics(run_dir, benchmark_metrics)
    write_results(
        run_dir,
        {
            "status": "ok",
            "stage": "forward_benchmark",
            "run_dir": str(run_dir),
            "metric_rows": len(case_rows),
            "case_rows": [row["case_id"] for row in case_rows],
            "smoke_only_no_mpb_meep": True,
        },
    )
    report_path = write_benchmark_report(config, case_rows, per_band_rows, completed_at=datetime.now())
    logger.info("Benchmark finished: %s; report=%s", run_dir, report_path)
    save_metric_figure(run_dir, benchmark_metrics)
    run_meta.update(benchmark_metrics)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    finalized_meta = safe_load_json(run_dir / "run.meta.json")
    process_audit["run_meta_end_timestamp_present"] = "end_timestamp" in finalized_meta
    process_audit["run_meta_end_timestamp"] = finalized_meta.get("end_timestamp")
    integrity_payload["process_audit"] = process_audit
    write_case_json(run_dir / "integrity_audit.json", integrity_payload)
    write_case_json(run_dir / "integrity_summary.json", integrity_payload)
    return run_dir

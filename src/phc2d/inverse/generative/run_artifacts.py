"""Run metadata, training histories and saved candidate pools.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import csv
import json
import os
from datetime import datetime
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

from phc2d.runs import write_run_meta


def finalize_run_meta(run_dir: Path, run_meta: Mapping[str, Any], *, wall_time_s: float | None = None) -> None:
    payload = dict(run_meta)
    payload["end_timestamp"] = datetime.now().astimezone().isoformat()
    if wall_time_s is not None:
        payload["wall_time_total_s"] = float(wall_time_s)
    write_run_meta(run_dir, payload)


def write_history(path: Path, rows: list[Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    columns: list[str] = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def torch_save_atomic(payload: Mapping[str, Any], path: Path, *, torch: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    torch.save(dict(payload), temporary)
    os.replace(temporary, path)


def write_candidate_artifacts(run_dir: Path, target_records: list[dict[str, Any]]) -> None:
    (run_dir / "candidates.json").write_text(
        json.dumps({"version": 1, "targets": target_records}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    write_history(
        run_dir / "ranked_candidates.csv",
        [
            {
                "target_id": item["target_id"],
                "target_index": int(item["target_index"]),
                "sample_id": item.get("sample_id", ""),
                "candidate_count_filtered": float(item.get("filtered_metrics", {}).get("n_candidates", 0.0)),
                "unique_rate": float(item.get("filtered_metrics", {}).get("unique_rate", 0.0)),
                "diversity_hamming": float(item.get("filtered_metrics", {}).get("diversity_hamming", 0.0)),
                "selected_indices": json.dumps(item.get("selected_indices", []), ensure_ascii=False),
                "ranked_indices": json.dumps(item.get("ranked_indices", []), ensure_ascii=False),
                "best_of_k_surrogate_mre": float(
                    item.get("surrogate_metrics", {}).get("best_of_k_surrogate_mre", 0.0)
                ),
                "best_of_k_surrogate_mre_bands_2_10": float(
                    item.get("surrogate_metrics", {}).get("best_of_k_surrogate_mre_bands_2_10", 0.0)
                ),
                "best_of_k_surrogate_mre_full": float(
                    item.get("surrogate_metrics", {}).get("best_of_k_surrogate_mre_full", 0.0)
                ),
                "nearest_neighbor_hamming_min": float(
                    item.get("filtered_metrics", {}).get("nearest_neighbor_hamming_min", 0.0)
                ),
                "nearest_neighbor_hamming_p10": float(
                    item.get("filtered_metrics", {}).get("nearest_neighbor_hamming_p10", 0.0)
                ),
                "nearest_neighbor_hamming_mean": float(
                    item.get("filtered_metrics", {}).get("nearest_neighbor_hamming_mean", 0.0)
                ),
                "duplicate_cluster_count": float(item.get("filtered_metrics", {}).get("duplicate_cluster_count", 0.0)),
                "largest_duplicate_cluster_fraction": float(
                    item.get("filtered_metrics", {}).get("largest_duplicate_cluster_fraction", 0.0)
                ),
                "cross_surrogate_disagreement_bands_2_10": float(
                    item.get("surrogate_metrics", {}).get("cross_surrogate_disagreement_bands_2_10", 0.0)
                ),
                "binary_diversity_hamming": float(
                    item.get("surrogate_metrics", {}).get("binary_diversity_hamming", 0.0)
                ),
                "gap_descriptor_error": float(
                    item.get("surrogate_metrics", {}).get("gap_descriptor_error", 0.0)
                ),
                "surrogate_ranking_time_s": float(
                    item.get("surrogate_metrics", {}).get("surrogate_ranking_time_s", 0.0)
                ),
            }
            for item in target_records
        ],
    )

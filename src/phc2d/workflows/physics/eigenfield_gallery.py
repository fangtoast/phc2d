"""Traceable full-cell structure, band, and real-MPB eigenfield galleries.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import csv
import hashlib
import json
import logging
import os
import platform
import time
from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.data.full_cell import FullCellStructureSpec
from phc2d.forward.evaluation.band_metrics import GapEdgeSelection, select_largest_gap_edge
from phc2d.plot.eigenfield_plates import (
    normalized_electric_energy_density,
    render_eigenfield_gallery,
    sampled_gxm_path,
)
from phc2d.runs import (
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    write_json,
    write_metrics,
    write_resolved_config,
    write_results,
    write_run_meta,
)
from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig
from phc2d.solvers.mpb import MpbEigenfieldResult

ROOT = Path(__file__).resolve().parents[4]
EigenfieldSolverFn = Callable[..., MpbEigenfieldResult]


@dataclass(frozen=True)
class GalleryDataset:
    """The minimum full-cell arrays needed by the gallery runner."""

    path: Path
    lane: str
    status: str
    structures: tuple[FullCellStructureSpec, ...]
    Wh: np.ndarray
    k_points: np.ndarray
    k_grid_index: np.ndarray
    idx_test: np.ndarray
    epsilon_128: np.ndarray
    metadata: dict[str, Any]


def _decode(value: Any) -> str:
    return value.decode("utf-8") if isinstance(value, bytes) else str(value)


def _jsonable(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.integer, np.floating, np.bool_)):
        return value.item()
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return value


def _repo_path(value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def _relative(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
    except ValueError:
        return str(path)


def _file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def infer_full_cell_stratum(structure: FullCellStructureSpec, lane: str) -> str:
    """Return the frozen generator stratum for one full-cell structure."""

    if lane == "graded_medium":
        if structure.generator_family != "graded_rbf_fourier":
            raise ValueError(f"graded_medium requires graded_rbf_fourier, got {structure.generator_family}")
        count = int(structure.metadata.get("core_count", len(structure.parameters.get("blobs", []))))
        if count not in {1, 2}:
            raise ValueError(f"graded structure must contain one or two cores, got {count}")
        return f"graded_core_{count}"
    if lane == "binary_air_holes":
        if structure.generator_family == "binary_spectral_threshold":
            return "spectral_threshold"
        if structure.generator_family == "binary_polar_holes":
            count = int(structure.parameters.get("hole_count", len(structure.parameters.get("holes", []))))
            if count not in {1, 2}:
                raise ValueError(f"binary polar structure must contain one or two holes, got {count}")
            return f"polar_hole_{count}"
        raise ValueError(f"unsupported binary generator family: {structure.generator_family}")
    raise ValueError(f"unsupported gallery lane: {lane}")


def select_stratified_test_indices(
    structures: Sequence[FullCellStructureSpec],
    idx_test: Sequence[int],
    *,
    lane: str,
    quotas: Mapping[str, int],
    seed: int,
) -> list[int]:
    """Select a reproducible, quota-balanced sample from the test split only."""

    grouped: dict[str, list[int]] = defaultdict(list)
    for raw_index in np.asarray(idx_test, dtype=np.int64).reshape(-1):
        index = int(raw_index)
        grouped[infer_full_cell_stratum(structures[index], lane)].append(index)
    if set(grouped) != set(quotas):
        raise ValueError(f"{lane} test strata mismatch: expected {sorted(quotas)}, got {sorted(grouped)}")
    rng = np.random.default_rng(int(seed))
    selected: list[int] = []
    for stratum in quotas:
        count = int(quotas[stratum])
        candidates = np.asarray(sorted(grouped[stratum]), dtype=np.int64)
        if count <= 0 or count > len(candidates):
            raise ValueError(f"invalid quota {count} for {stratum} with {len(candidates)} test samples")
        chosen = rng.choice(candidates, size=count, replace=False)
        selected.extend(int(value) for value in np.sort(chosen))
    return selected


def _load_gallery_dataset(path: Path, *, lane: str, status: str) -> GalleryDataset:
    try:
        import h5py
    except ImportError as exc:  # pragma: no cover - optional dependency boundary
        raise ImportError("h5py is required for full-cell gallery generation") from exc

    with h5py.File(path, "r") as handle:
        structures = tuple(
            FullCellStructureSpec.from_mapping(json.loads(_decode(value))) for value in handle["structure_json"][:]
        )
        metadata = json.loads(_decode(handle.attrs.get("metadata_json", "{}")))
        return GalleryDataset(
            path=path,
            lane=lane,
            status=status,
            structures=structures,
            Wh=np.asarray(handle["Wh"], dtype=np.float32),
            k_points=np.asarray(handle["k_points"], dtype=np.float64),
            k_grid_index=np.asarray(handle["k_grid_index"], dtype=np.int64),
            idx_test=np.asarray(handle["idx_test"], dtype=np.int64),
            epsilon_128=np.empty((0, 128, 128), dtype=np.float32),
            metadata=metadata,
        )


def _read_selected_epsilon(path: Path, indices: Sequence[int]) -> np.ndarray:
    import h5py

    with h5py.File(path, "r") as handle:
        if "epsilon_grid_128" not in handle:
            raise ValueError(f"dataset lacks epsilon_grid_128: {path}")
        return np.stack([np.asarray(handle["epsilon_grid_128"][int(index)], dtype=np.float32) for index in indices])


def _validate_python_runtime() -> None:
    try:
        import h5py  # noqa: F401
        import matplotlib  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(f"Python gallery dependency is unavailable: {exc}") from exc


def _validate_wsl_mpb_boundary() -> None:
    is_wsl = "microsoft" in platform.release().lower() or bool(os.environ.get("WSL_DISTRO_NAME"))
    if not is_wsl or os.environ.get("CONDA_DEFAULT_ENV") != "meep_env":
        raise RuntimeError("Real-MPB gallery generation requires WSL Ubuntu with conda environment meep_env")


def _load_config(path: Path) -> dict[str, Any]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, Mapping):
        raise TypeError(f"gallery config must be a mapping: {path}")
    return dict(raw)


def _validate_config(raw: Mapping[str, Any]) -> None:
    datasets = list(raw.get("datasets") or [])
    if len(datasets) != 2:
        raise ValueError("gallery config must define exactly two datasets")
    sampling = dict(raw.get("sampling") or {})
    sample_count = int(sampling.get("sample_count_per_dataset", 0))
    if sampling.get("split") != "test" or sample_count <= 0:
        raise ValueError("gallery sampling contract requires a positive sample count from the test split")
    for dataset in datasets:
        quota_total = sum(int(value) for value in dict(dataset.get("quotas") or {}).values())
        if quota_total != sample_count:
            raise ValueError(f"dataset quotas must sum to sample_count_per_dataset={sample_count}, got {quota_total}")
    band_cfg = dict(raw.get("bands") or {})
    gap_range = tuple(int(value) for value in band_cfg.get("gap_lower_bands_one_based", ()))
    if len(gap_range) != 2 or gap_range[0] < 1 or gap_range[1] < gap_range[0]:
        raise ValueError("bands.gap_lower_bands_one_based must contain an inclusive positive range")
    field = dict(raw.get("field") or {})
    if field.get("quantity") != "epsilon_abs_e_squared" or field.get("normalization") != "per_sample_max":
        raise ValueError("gallery field contract requires per-sample-normalized epsilon_abs_e_squared")
    output = dict(raw.get("output") or {})
    formats = tuple(str(item) for item in output.get("formats", ()))
    if formats != ("png", "svg", "pdf"):
        raise ValueError("gallery output formats must be [png, svg, pdf]")


def _solver_config(raw: Mapping[str, Any]) -> FullCellMpbBandSolverConfig:
    solver = dict(raw.get("solver") or {})
    return FullCellMpbBandSolverConfig(
        epsilon_air=float(solver["epsilon_air"]),
        epsilon_material=float(solver["epsilon_material"]),
        resolution=int(solver["resolution"]),
        polarization=str(solver["polarization"]),
        num_bands=int(solver["num_bands"]),
        band_guard_count=int(solver["band_guard_count"]),
        band_order_policy=str(solver["band_order_policy"]),
        eigensolver_tolerance=float(solver["eigensolver_tolerance"]),
        mesh_size=int(solver["mesh_size"]),
    )


def _write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"cannot write empty CSV: {path}")
    fieldnames: list[str] = []
    for row in rows:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _write_near_field_hdf5(path: Path, records: Sequence[Mapping[str, Any]], metadata: Mapping[str, Any]) -> None:
    import h5py

    if not records:
        raise ValueError("near-field record list is empty")
    string_dtype = h5py.string_dtype(encoding="utf-8")
    with h5py.File(path, "w") as handle:
        handle.attrs["schema_version"] = "phc2d.full_cell_gallery_field.v1"
        handle.attrs["metadata_json"] = json.dumps(_jsonable(metadata), ensure_ascii=False, sort_keys=True)
        handle.create_dataset("lane", data=np.asarray([row["lane"] for row in records], dtype=object), dtype=string_dtype)
        handle.create_dataset("sample_label", data=np.asarray([row["sample_label"] for row in records], dtype=object), dtype=string_dtype)
        handle.create_dataset("sample_id", data=np.asarray([row["sample_id"] for row in records], dtype=object), dtype=string_dtype)
        handle.create_dataset("dataset_index", data=np.asarray([row["dataset_index"] for row in records], dtype=np.int64))
        handle.create_dataset("k_points", data=np.stack([row["k_point"] for row in records]).astype(np.float64))
        handle.create_dataset("band_index", data=np.asarray([row["band_index"] for row in records], dtype=np.int32))
        handle.create_dataset("dataset_frequency", data=np.asarray([row["dataset_frequency"] for row in records], dtype=np.float64))
        handle.create_dataset("replay_frequency", data=np.asarray([row["replay_frequency"] for row in records], dtype=np.float64))
        handle.create_dataset("frequency_mre", data=np.asarray([row["frequency_mre"] for row in records], dtype=np.float64))
        handle.create_dataset("epsilon_128", data=np.stack([row["epsilon_128"] for row in records]).astype(np.float32), compression="gzip")
        handle.create_dataset("efield_complex", data=np.stack([row["efield"] for row in records]).astype(np.complex64), compression="gzip")
        handle.create_dataset("hfield_complex", data=np.stack([row["hfield"] for row in records]).astype(np.complex64), compression="gzip")
        handle.create_dataset("electric_energy_density_normalized", data=np.stack([row["energy"] for row in records]).astype(np.float32), compression="gzip")
        handle.create_dataset(
            "normalization_json",
            data=np.asarray([json.dumps(_jsonable(row["normalization"]), ensure_ascii=False, sort_keys=True) for row in records], dtype=object),
            dtype=string_dtype,
        )
        handle.create_dataset(
            "solver_provenance_json",
            data=np.asarray([json.dumps(_jsonable(row["solver_metadata"]), ensure_ascii=False, sort_keys=True) for row in records], dtype=object),
            dtype=string_dtype,
        )


@dataclass(frozen=True)
class GalleryInputs:
    """The verified datasets and sampled GXM path shared by both lanes."""

    datasets: list[GalleryDataset]
    dataset_hashes: dict[str, str]
    path_indices: np.ndarray
    path_ticks: tuple[int, ...]
    path_labels: tuple[str, ...]


def _load_gallery_inputs(dataset_configs: Sequence[Mapping[str, Any]]) -> GalleryInputs:
    datasets: list[GalleryDataset] = []
    dataset_hashes: dict[str, str] = {}
    path_indices: np.ndarray | None = None
    path_ticks: tuple[int, ...] | None = None
    path_labels: tuple[str, ...] | None = None

    for dataset_cfg_raw in dataset_configs:
        dataset_cfg = dict(dataset_cfg_raw)
        dataset_path = _repo_path(dataset_cfg["path"])
        dataset = _load_gallery_dataset(
            dataset_path,
            lane=str(dataset_cfg["lane"]),
            status=str(dataset_cfg["status"]),
        )
        datasets.append(dataset)
        dataset_hashes[dataset.lane] = _file_hash(dataset_path)
        current_path, current_ticks, current_labels = sampled_gxm_path(dataset.k_grid_index)
        if path_indices is None:
            path_indices, path_ticks, path_labels = current_path, current_ticks, current_labels
        elif not np.array_equal(path_indices, current_path):
            raise ValueError("the two datasets do not share the frozen sampled GXM path")
    assert path_indices is not None and path_ticks is not None and path_labels is not None
    return GalleryInputs(datasets, dataset_hashes, path_indices, path_ticks, path_labels)


def _replay_sample(
    dataset: GalleryDataset,
    index: int,
    sample_label: str,
    epsilon: np.ndarray,
    *,
    gap_range: tuple[int, int],
    solver: FullCellMpbBandSolverConfig,
    solver_fn: EigenfieldSolverFn,
    max_mre: float,
) -> dict[str, Any]:
    structure = dataset.structures[index]
    stratum = infer_full_cell_stratum(structure, dataset.lane)
    gap = select_largest_gap_edge(
        dataset.Wh[index],
        lower_band_min_one_based=gap_range[0],
        lower_band_max_one_based=gap_range[1],
    )
    k_point = np.asarray(dataset.k_points[gap.k_index], dtype=np.float64)
    solve_started = time.perf_counter()
    result = solver_fn(
        structure,
        k_point=k_point,
        band_index_one_based=gap.upper_band_one_based,
        config=solver,
    )
    solve_time = time.perf_counter() - solve_started
    denominator = max(abs(float(gap.frequency)), 1.0e-12)
    frequency_mre = abs(float(result.eigenfrequency) - float(gap.frequency)) / denominator
    if not np.isfinite(frequency_mre) or frequency_mre > max_mre:
        raise RuntimeError(
            f"real-MPB field replay mismatch for {structure.sample_id}: "
            f"dataset={gap.frequency:.9g}, replay={result.eigenfrequency:.9g}, MRE={frequency_mre:.6%}"
        )
    efield, hfield, energy, normalization = normalized_electric_energy_density(
        result.efield,
        result.hfield,
        epsilon=structure.epsilon_grid(result.efield.shape[:2]),
    )
    return {
        "lane": dataset.lane,
        "dataset_status": dataset.status,
        "sample_label": sample_label,
        "sample_id": structure.sample_id,
        "dataset_index": int(index),
        "split": "test",
        "stratum": stratum,
        "structure": structure,
        "epsilon_128": epsilon,
        "Wh": dataset.Wh[index],
        "gap_edge": gap,
        "k_point": k_point,
        "band_index": gap.upper_band_one_based,
        "dataset_frequency": float(gap.frequency),
        "replay_frequency": float(result.eigenfrequency),
        "frequency_mre": float(frequency_mre),
        "efield": efield,
        "hfield": hfield,
        "energy": energy,
        "normalization": normalization,
        "solver_metadata": result.metadata,
        "solve_time_s": solve_time,
    }


def _selected_sample_row(record: Mapping[str, Any]) -> dict[str, Any]:
    structure = record["structure"]
    stats = dict(structure.metadata.get("stats") or {})
    return {
        "lane": record["lane"],
        "dataset_status": record["dataset_status"],
        "sample_label": record["sample_label"],
        "dataset_index": record["dataset_index"],
        "sample_id": structure.sample_id,
        "split": "test",
        "stratum": record["stratum"],
        "material_fraction": stats.get("material_fraction"),
        "gray_fraction": stats.get("gray_fraction"),
        "air_component_count_periodic": stats.get("air_component_count_periodic"),
        "geometry_hash": structure.geometry_hash,
    }


def _sample_band_rows(
    dataset: GalleryDataset, record: Mapping[str, Any], path_indices: np.ndarray
) -> list[dict[str, Any]]:
    band_rows: list[dict[str, Any]] = []
    index = record["dataset_index"]
    gap = record["gap_edge"]
    for path_position, k_index in enumerate(path_indices):
        for band_index in range(dataset.Wh.shape[2]):
            band_rows.append(
                {
                    "lane": dataset.lane,
                    "sample_label": record["sample_label"],
                    "sample_id": record["sample_id"],
                    "dataset_index": int(index),
                    "path_position": int(path_position),
                    "k_index": int(k_index),
                    "k_x": float(dataset.k_points[k_index, 0]),
                    "k_y": float(dataset.k_points[k_index, 1]),
                    "band_index_one_based": band_index + 1,
                    "frequency_a_over_lambda": float(dataset.Wh[index, k_index, band_index]),
                    "selected_gap_lower_band": gap.lower_band_one_based,
                    "selected_gap_upper_band": gap.upper_band_one_based,
                    "selected_gap": gap.gap,
                    "selected_gap_status": gap.status,
                    "selected_gap_k_index": gap.k_index,
                }
            )
    return band_rows


def _replay_lane(
    dataset: GalleryDataset,
    dataset_cfg: Mapping[str, Any],
    *,
    seed: int,
    max_samples_per_dataset: int | None,
    gap_range: tuple[int, int],
    solver: FullCellMpbBandSolverConfig,
    solver_fn: EigenfieldSolverFn,
    max_mre: float,
    logger: logging.Logger,
) -> list[dict[str, Any]]:
    quotas = {str(key): int(value) for key, value in dict(dataset_cfg["quotas"]).items()}
    selected = select_stratified_test_indices(
        dataset.structures,
        dataset.idx_test,
        lane=dataset.lane,
        quotas=quotas,
        seed=seed,
    )
    if max_samples_per_dataset is not None:
        limit = int(max_samples_per_dataset)
        if limit <= 0:
            raise ValueError("max_samples_per_dataset must be positive")
        selected = selected[:limit]
    epsilon_selected = _read_selected_epsilon(dataset.path, selected)
    lane_records: list[dict[str, Any]] = []
    for position, (index, epsilon) in enumerate(zip(selected, epsilon_selected, strict=True), start=1):
        record = _replay_sample(
            dataset, index, f"S{position:02d}", epsilon,
            gap_range=gap_range, solver=solver, solver_fn=solver_fn, max_mre=max_mre,
        )
        lane_records.append(record)
        logger.info(
            "Completed field replay lane=%s label=%s sample=%s band=%d k=%s MRE=%.3g time=%.3fs",
            dataset.lane,
            record["sample_label"],
            record["sample_id"],
            record["band_index"],
            record["k_point"].tolist(),
            record["frequency_mre"],
            record["solve_time_s"],
        )
    return lane_records


def _write_figure_manifest(
    out: Path, inputs: GalleryInputs, output_cfg: Mapping[str, Any], seed: int,
    all_records: Sequence[Mapping[str, Any]], figure_paths: Sequence[Path],
) -> None:
    manifest = {
        "schema_version": "phc2d.full_cell_gallery_manifest.v1",
        "core_conclusion": "Full-cell dielectric morphology is traceably paired with real-MPB TE bands and upper-gap-edge eigenfield localization.",
        "figure_archetype": "image_plate_plus_quant",
        "backend": "python_matplotlib",
        "sample_count_per_dataset": len(all_records) // len(inputs.datasets),
        "sampling": {"split": "test", "seed": seed, "policy": "stratified_random_without_replacement"},
        "band_path": {
            "name": "sampled_Gamma_X9_M9_Gamma",
            "indices": inputs.path_indices.tolist(),
            "X9": [4.0 / 9.0, 0.0],
            "M9": [4.0 / 9.0, 4.0 / 9.0],
            "interpolation": False,
        },
        "near_field": {
            "quantity": "epsilon_times_sum_abs_E_components_squared",
            "normalization": "epsilon_weighted_E_l2_then_per_sample_energy_max",
            "cross_sample_absolute_magnitude_comparable": False,
        },
        "medium_color_semantics": {
            "air_epsilon_r_1": "white",
            "material_epsilon_r_8_9": "dark_blue",
            "graded_medium": "continuous_white_to_blue",
        },
        "integrated_overview": {
            "path": "figures/full_cell_dual_lane_overview",
            "layout": "three_response_rows_by_two_dataset_columns",
            "width_mm": float(output_cfg.get("integrated_width_mm", 366.0)),
            "height_mm": float(output_cfg.get("integrated_height_mm", 521.0)),
        },
        "datasets": [
            {"path": _relative(dataset.path), "lane": dataset.lane, "status": dataset.status, "sha256": inputs.dataset_hashes[dataset.lane]}
            for dataset in inputs.datasets
        ],
        "figures": [
            {"path": _relative(path), "sha256": _file_hash(path), "format": path.suffix.lstrip(".")}
            for path in figure_paths
        ],
        "evidence_boundary": {
            "binary_air_holes": "wsl_cross_environment_acceptance_pass",
            "graded_medium": "cluster_generated_pending_wsl_acceptance",
            "gallery_field_replay": "visualization_only_not_dataset_acceptance",
            "far_field": "not_computed_scattering_contract_absent",
        },
    }
    write_json(out / "figure_manifest.json", manifest)


def _write_gallery_summary(
    out: Path, datasets: Sequence[GalleryDataset], all_records: Sequence[Mapping[str, Any]],
    figure_paths: Sequence[Path], *, started: float, load_time_s: float, replay_time_s: float, render_time_s: float,
) -> None:
    replay_timing = [record["solve_time_s"] for record in all_records]
    wall_time_s = time.perf_counter() - started
    metrics = {
        "wall_time_total_s": wall_time_s,
        "data_load_and_hash_time_s": load_time_s,
        "mpb_replay_time_s": replay_time_s,
        "figure_render_time_s": render_time_s,
        "sample_count_total": len(all_records),
        "mpb_replay_success_count": len(all_records),
        "mpb_replay_failure_count": 0,
        "mpb_replay_throughput_samples_per_s": len(all_records) / replay_time_s if replay_time_s > 0 else 0.0,
        "mpb_replay_time_per_sample_ms": 1000.0 * replay_time_s / len(all_records),
        "mpb_solve_time_mean_s": float(np.mean(replay_timing)),
        "mpb_solve_time_max_s": float(np.max(replay_timing)),
        "frequency_replay_mre_max": float(max(row["frequency_mre"] for row in all_records)),
        "frequency_replay_mre_mean": float(np.mean([row["frequency_mre"] for row in all_records])),
        "figure_file_count": len(figure_paths),
    }
    write_metrics(out, metrics)
    with (out / "history.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["phase", "wall_time_s", "record_count"])
        writer.writeheader()
        writer.writerows(
            [
                {"phase": "load_and_hash", "wall_time_s": load_time_s, "record_count": 0},
                {"phase": "real_mpb_field_replay", "wall_time_s": replay_time_s, "record_count": len(all_records)},
                {"phase": "figure_render", "wall_time_s": render_time_s, "record_count": len(figure_paths)},
            ]
        )
    write_results(
        out,
        {
            "status": "full_cell_sample_gallery_complete",
            "sample_count_total": len(all_records),
            "sample_count_per_dataset": len(all_records) // len(datasets),
            "figure_file_count": len(figure_paths),
            "figure_manifest": "figure_manifest.json",
            "near_field_records": "near_field_records.h5",
            "dataset_status": {dataset.lane: dataset.status for dataset in datasets},
            "validation_boundary": "wsl_meep_env_real_mpb_eigenfield_visualization",
            "graded_dataset_acceptance_advanced": False,
            "far_field_computed": False,
        },
    )


def build_full_cell_sample_gallery(
    config_path: str | Path,
    *,
    run_dir: str | Path | None = None,
    max_samples_per_dataset: int | None = None,
    solver_fn: EigenfieldSolverFn | None = None,
    skip_environment_check: bool = False,
) -> Path:
    """Build traceable structure/band/field plates for two full-cell datasets."""

    started = time.perf_counter()
    config_file = _repo_path(config_path)
    raw = _load_config(config_file)
    _validate_config(raw)
    _validate_python_runtime()
    if not skip_environment_check:
        _validate_wsl_mpb_boundary()
    if solver_fn is None:
        from phc2d.solvers import solve_eigenfield_for_full_cell_mpb

        solver_fn = solve_eigenfield_for_full_cell_mpb

    experiment = dict(raw["experiment"])
    output_cfg = dict(raw["output"])
    out = make_run_dir(
        str(experiment["experiment_id"]),
        runs_dir=_repo_path(output_cfg.get("runs_dir", "runs")),
        run_dir=run_dir,
    )
    logger = setup_logging(log_file=out / "run.log", run_meta={"stage": "full_cell_sample_gallery"})
    figures_dir = ensure_figures_dir(out)
    resolved = {**raw, "runtime_overrides": {"max_samples_per_dataset": max_samples_per_dataset}}
    write_resolved_config(out, yaml.safe_dump(resolved, sort_keys=False, allow_unicode=True))
    write_run_meta(
        out,
        {
            "stage": "full_cell_sample_gallery",
            "config_path": _relative(config_file),
            "validation_boundary": "wsl_meep_env_real_mpb_eigenfield_visualization",
        },
    )

    seed = int(raw["sampling"]["seed"])
    gap_lower_min, gap_lower_max = (int(value) for value in raw["bands"]["gap_lower_bands_one_based"])

    load_started = time.perf_counter()
    inputs = _load_gallery_inputs(raw["datasets"])
    load_time_s = time.perf_counter() - load_started

    replay_started = time.perf_counter()
    solver = _solver_config(raw)
    max_mre = float(raw["field"]["frequency_mre_max"])
    all_records: list[dict[str, Any]] = []
    selected_rows: list[dict[str, Any]] = []
    band_rows: list[dict[str, Any]] = []
    for dataset, config in zip(inputs.datasets, raw["datasets"], strict=True):
        records = _replay_lane(
            dataset, config, seed=seed, max_samples_per_dataset=max_samples_per_dataset,
            gap_range=(gap_lower_min, gap_lower_max), solver=solver, solver_fn=solver_fn,
            max_mre=max_mre, logger=logger,
        )
        for record in records:
            selected_rows.append(_selected_sample_row(record))
            band_rows.extend(_sample_band_rows(dataset, record, inputs.path_indices))
        all_records.extend(records)
    replay_time_s = time.perf_counter() - replay_started

    _write_csv(out / "selected_samples.csv", selected_rows)
    _write_csv(out / "band_source.csv", band_rows)
    _write_near_field_hdf5(
        out / "near_field_records.h5",
        all_records,
        {
            "quantity": "epsilon_times_sum_abs_E_components_squared",
            "visual_normalization": "per_sample_max_equals_one",
            "validation_boundary": "wsl_meep_env_real_mpb_eigenfield_visualization",
        },
    )

    render_started = time.perf_counter()
    figure_paths = render_eigenfield_gallery(
        all_records,
        lanes=[dataset.lane for dataset in inputs.datasets],
        path_indices=inputs.path_indices,
        path_ticks=inputs.path_ticks,
        path_labels=inputs.path_labels,
        figures_dir=figures_dir,
        output_cfg=output_cfg,
    )
    render_time_s = time.perf_counter() - render_started

    _write_figure_manifest(out, inputs, output_cfg, seed, all_records, figure_paths)
    _write_gallery_summary(
        out, inputs.datasets, all_records, figure_paths, started=started,
        load_time_s=load_time_s, replay_time_s=replay_time_s, render_time_s=render_time_s,
    )
    logger.info("Completed full-cell gallery run %s", out)
    return out

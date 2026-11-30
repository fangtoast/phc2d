"""Meep near/far-field response galleries for selected full-cell structures.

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
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.data.full_cell import FullCellStructureSpec
from phc2d.forward.evaluation.band_metrics import GapEdgeSelection, select_largest_gap_edge
from phc2d.plot.scattering_plates import (
    render_far_field,
    render_integrated_response,
    render_near_field,
    normalize_response_for_display,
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
from phc2d.solvers.meep_scattering import MeepScatteringConfig, MeepScatteringResult


ROOT = Path(__file__).resolve().parents[4]
ScatteringSolverFn = Callable[..., MeepScatteringResult]


def _repo_path(value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def _relative(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
    except ValueError:
        return str(path)


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _decode(value: Any) -> str:
    return value.decode("utf-8") if isinstance(value, bytes) else str(value)


def _jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.integer, np.floating, np.bool_)):
        return value.item()
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return value


def _write_hdf5(path: Path, records: Sequence[Mapping[str, Any]]) -> None:
    import h5py

    string_dtype = h5py.string_dtype(encoding="utf-8")
    with h5py.File(path, "w") as handle:
        handle.attrs["schema_version"] = "phc2d.meep_scattering_response.v1"
        handle.create_dataset("sample_label", data=np.asarray([row["sample_label"] for row in records], dtype=object), dtype=string_dtype)
        handle.create_dataset("sample_id", data=np.asarray([row["sample_id"] for row in records], dtype=object), dtype=string_dtype)
        handle.create_dataset("lane", data=np.asarray([row["lane"] for row in records], dtype=object), dtype=string_dtype)
        handle.create_dataset("frequency", data=np.asarray([row["result"].frequency for row in records], dtype=np.float64))
        for name in ("epsilon", "electric_energy", "poynting_x", "poynting_y"):
            handle.create_dataset(name, data=np.stack([getattr(row["result"], name) for row in records]), compression="gzip")
        handle.create_dataset("near_normalized", data=np.stack([row["near_normalized"] for row in records]), compression="gzip")
        handle.create_dataset("x", data=np.stack([row["result"].x for row in records]))
        handle.create_dataset("y", data=np.stack([row["result"].y for row in records]))
        handle.create_dataset("far_angles_rad", data=np.stack([row["result"].far_angles_rad for row in records]))
        handle.create_dataset("far_radial_flux", data=np.stack([row["result"].far_radial_flux for row in records]))
        handle.create_dataset("far_normalized", data=np.stack([row["far_normalized"] for row in records]))
        handle.create_dataset(
            "solver_metadata_json",
            data=np.asarray([json.dumps(_jsonable(row["result"].metadata), sort_keys=True) for row in records], dtype=object),
            dtype=string_dtype,
        )


def _write_response_shard(path: Path, result: MeepScatteringResult) -> None:
    np.savez_compressed(
        path,
        frequency=np.asarray(result.frequency),
        x=result.x,
        y=result.y,
        epsilon=result.epsilon,
        electric_energy=result.electric_energy,
        poynting_x=result.poynting_x,
        poynting_y=result.poynting_y,
        far_angles_rad=result.far_angles_rad,
        far_radial_flux=result.far_radial_flux,
        runtime_s=np.asarray(result.runtime_s),
        metadata_json=np.asarray(json.dumps(_jsonable(result.metadata), sort_keys=True)),
    )


def _read_response_shard(
    path: Path,
    *,
    frequency: float,
    geometry_hash: str,
    response_config: Mapping[str, Any],
) -> MeepScatteringResult:
    with np.load(path, allow_pickle=False) as payload:
        metadata = json.loads(str(payload["metadata_json"].item()))
        cached_frequency = float(payload["frequency"].item())
        if not np.isclose(cached_frequency, float(frequency), rtol=0.0, atol=1.0e-10):
            raise RuntimeError(f"response shard frequency mismatch: {cached_frequency} != {frequency}")
        if metadata.get("geometry_hash") != geometry_hash:
            raise RuntimeError("response shard geometry hash mismatch")
        if metadata.get("response_config") != dict(response_config):
            raise RuntimeError("response shard solver-config mismatch")
        return MeepScatteringResult(
            frequency=cached_frequency,
            x=np.asarray(payload["x"]),
            y=np.asarray(payload["y"]),
            epsilon=np.asarray(payload["epsilon"]),
            electric_energy=np.asarray(payload["electric_energy"]),
            poynting_x=np.asarray(payload["poynting_x"]),
            poynting_y=np.asarray(payload["poynting_y"]),
            far_angles_rad=np.asarray(payload["far_angles_rad"]),
            far_radial_flux=np.asarray(payload["far_radial_flux"]),
            runtime_s=float(payload["runtime_s"].item()),
            metadata=metadata,
        )


def build_full_cell_scattering_gallery(
    config_path: str | Path,
    *,
    run_dir: str | Path | None = None,
    max_samples_per_dataset: int | None = None,
    solver_fn: ScatteringSolverFn | None = None,
    skip_environment_check: bool = False,
) -> Path:
    """Run finite-array Meep responses for the frozen selected sample lineage."""

    started = time.perf_counter()
    config_file = _repo_path(config_path)
    raw = yaml.safe_load(config_file.read_text(encoding="utf-8")) or {}
    if not skip_environment_check:
        is_wsl = "microsoft" in platform.release().lower() or bool(os.environ.get("WSL_DISTRO_NAME"))
        if not is_wsl or os.environ.get("CONDA_DEFAULT_ENV") != "meep_env":
            raise RuntimeError("Meep scattering requires WSL Ubuntu with conda environment meep_env")
    if solver_fn is None:
        from phc2d.solvers import solve_finite_array_scattering_meep

        solver_fn = solve_finite_array_scattering_meep

    output_cfg = dict(raw["output"])
    experiment = dict(raw["experiment"])
    out = make_run_dir(str(experiment["experiment_id"]), runs_dir=_repo_path(output_cfg.get("runs_dir", "runs")), run_dir=run_dir)
    figures_dir = ensure_figures_dir(out)
    shards_dir = out / "response_shards"
    shards_dir.mkdir(parents=True, exist_ok=True)
    logger = setup_logging(log_file=out / "run.log", run_meta={"stage": "meep_scattering_response"})
    write_resolved_config(out, yaml.safe_dump({**raw, "runtime_overrides": {"max_samples_per_dataset": max_samples_per_dataset}}, sort_keys=False, allow_unicode=True))
    write_run_meta(out, {"stage": "meep_scattering_response", "primary_layer": "L3", "config_path": _relative(config_file), "validation_boundary": "wsl_meep_env_real_meep_finite_array_scattering"})

    source_run = _repo_path(raw["source_gallery_run"])
    with (source_run / "selected_samples.csv").open(encoding="utf-8", newline="") as handle:
        selected = list(csv.DictReader(handle))
    response_cfg = MeepScatteringConfig.from_mapping(dict(raw["response"]))
    gap_range = tuple(int(value) for value in raw["bands"]["gap_lower_bands_one_based"])
    structures_by_lane: dict[str, tuple[FullCellStructureSpec, ...]] = {}
    bands_by_lane: dict[str, np.ndarray] = {}
    dataset_hashes: dict[str, str] = {}
    import h5py

    for dataset in raw["datasets"]:
        lane, path = str(dataset["lane"]), _repo_path(dataset["path"])
        with h5py.File(path, "r") as handle:
            structures_by_lane[lane] = tuple(FullCellStructureSpec.from_mapping(json.loads(_decode(value))) for value in handle["structure_json"][:])
            bands_by_lane[lane] = np.asarray(handle["Wh"], dtype=np.float32)
        dataset_hashes[lane] = _hash(path)

    records: list[dict[str, Any]] = []
    runtimes: list[float] = []
    reused_shard_count = 0
    executed_sample_count = 0
    for lane in structures_by_lane:
        lane_rows = [row for row in selected if row["lane"] == lane]
        if max_samples_per_dataset is not None:
            lane_rows = lane_rows[: int(max_samples_per_dataset)]
        for row in lane_rows:
            index = int(row["dataset_index"])
            gap = select_largest_gap_edge(
                bands_by_lane[lane][index],
                lower_band_min_one_based=gap_range[0],
                lower_band_max_one_based=gap_range[1],
            )
            structure = structures_by_lane[lane][index]
            shard_path = shards_dir / f"{lane}_{row['sample_label']}.npz"
            if shard_path.is_file():
                result = _read_response_shard(
                    shard_path,
                    frequency=gap.frequency,
                    geometry_hash=structure.geometry_hash,
                    response_config=response_cfg.__dict__,
                )
                reused_shard_count += 1
                logger.info("Reused response shard lane=%s label=%s path=%s", lane, row["sample_label"], shard_path)
            else:
                result = solver_fn(structure, frequency=gap.frequency, config=response_cfg)
                _write_response_shard(shard_path, result)
                executed_sample_count += 1
            near_normalized, far_normalized = normalize_response_for_display(result.electric_energy, result.far_radial_flux)
            record = {"lane": lane, "sample_label": row["sample_label"], "sample_id": row["sample_id"], "dataset_index": index, "gap": gap, "result": result, "near_normalized": near_normalized, "far_normalized": far_normalized}
            records.append(record)
            runtimes.append(result.runtime_s)
            logger.info("Completed Meep response lane=%s label=%s sample=%s frequency=%.9g runtime=%.3fs", lane, row["sample_label"], row["sample_id"], gap.frequency, result.runtime_s)

    _write_hdf5(out / "scattering_response_records.h5", records)
    with (out / "response_records.csv").open("w", encoding="utf-8", newline="") as handle:
        fields = ["lane", "sample_label", "sample_id", "dataset_index", "frequency", "gap", "gap_status", "runtime_s", "farfield_negative_flux_fraction_before_clipping"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in records:
            writer.writerow({"lane": row["lane"], "sample_label": row["sample_label"], "sample_id": row["sample_id"], "dataset_index": row["dataset_index"], "frequency": row["result"].frequency, "gap": row["gap"].gap, "gap_status": row["gap"].status, "runtime_s": row["result"].runtime_s, "farfield_negative_flux_fraction_before_clipping": row["result"].metadata["farfield_negative_flux_fraction_before_clipping"]})

    formats = [str(value) for value in output_cfg["formats"]]
    dpi = int(output_cfg["dpi"])
    figure_paths: list[Path] = []
    for lane in structures_by_lane:
        lane_records = [row for row in records if row["lane"] == lane]
        figure_paths += render_near_field(lane_records, lane=lane, figures_dir=figures_dir, formats=formats, dpi=dpi, arrow_count=int(output_cfg["arrow_count"]), arrow_threshold=float(output_cfg["arrow_relative_threshold"]))
        figure_paths += render_far_field(lane_records, lane=lane, figures_dir=figures_dir, formats=formats, dpi=dpi)
    figure_paths += render_integrated_response(
        records,
        figures_dir=figures_dir,
        formats=formats,
        dpi=dpi,
        arrow_count=int(output_cfg["arrow_count"]),
        arrow_threshold=float(output_cfg["arrow_relative_threshold"]),
    )

    manifest = {
        "schema_version": "phc2d.meep_scattering_gallery_manifest.v1",
        "primary_layer": "L3",
        "core_conclusion": "A finite tiled full-cell structure produces a driven TE near-field energy-flow pattern and angular far-field scattering response at its selected band-edge frequency.",
        "source_gallery_run": _relative(source_run),
        "dataset_sha256": dataset_hashes,
        "response_contract": {"geometry": "finite_tiled_array", "source": "normally_incident_+x_TE_Hz_Gaussian_pulse", "near_field": "normalized_electric_energy_with_time_averaged_Poynting_arrows", "far_field": "closed_surface_near2far_outward_radial_Poynting", "normalization": "per_sample_visual_only"},
        "figures": [{"path": _relative(path), "sha256": _hash(path), "format": path.suffix.lstrip(".")} for path in figure_paths],
        "evidence_boundary": "finite_array_response_under_frozen_assumptions_not_intrinsic_infinite_crystal_property",
    }
    write_json(out / "figure_manifest.json", manifest)
    elapsed = time.perf_counter() - started
    metrics = {"wall_time_total_s": elapsed, "meep_scattering_time_s": float(sum(runtimes)), "meep_time_per_sample_s": float(np.mean(runtimes)), "meep_time_max_sample_s": float(np.max(runtimes)), "throughput_samples_per_s": len(records) / max(sum(runtimes), 1e-12), "sample_count_total": len(records), "meep_executed_this_invocation_count": executed_sample_count, "response_shard_reuse_count": reused_shard_count, "figure_file_count": len(figure_paths)}
    write_metrics(out, metrics)
    with (out / "history.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["phase", "wall_time_s", "record_count"])
        writer.writeheader()
        writer.writerow({"phase": "real_meep_scattering", "wall_time_s": sum(runtimes), "record_count": len(records)})
        writer.writerow({"phase": "total", "wall_time_s": elapsed, "record_count": len(figure_paths)})
    write_results(out, {"status": "full_cell_meep_scattering_complete", "sample_count_total": len(records), "response_shard_count": len(list(shards_dir.glob("*.npz"))), "meep_executed_this_invocation_count": executed_sample_count, "response_shard_reuse_count": reused_shard_count, "figure_file_count": len(figure_paths), "near_field_quantity": "normalized_electric_energy_with_time_averaged_Poynting_arrows", "far_field_quantity": "normalized_outward_radial_Poynting_flux", "validation_boundary": "wsl_meep_env_real_meep_finite_array_scattering", "source_gallery_acceptance_advanced": False})
    return out

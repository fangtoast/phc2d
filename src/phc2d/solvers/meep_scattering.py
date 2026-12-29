"""Finite-array Meep scattering responses for analytic full-cell structures.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import math
import time
from dataclasses import asdict, dataclass
from typing import Any, Mapping

import numpy as np

from phc2d.data.full_cell import FullCellStructureSpec
from phc2d.solvers.broadband_flux import MeepBroadbandFluxConfig, solve_finite_array_broadband_flux_meep


@dataclass(frozen=True)
class MeepScatteringConfig:
    periods_x: int
    periods_y: int
    resolution: int
    pml_thickness: float
    monitor_padding: float
    source_gap: float
    fractional_bandwidth: float
    dft_decay_tolerance: float
    dft_minimum_run_time: float
    dft_maximum_run_time: float
    require_decay_before_max: bool
    farfield_radius_wavelengths: float
    farfield_angle_count: int
    greencyl_tolerance: float = 1.0e-6

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "MeepScatteringConfig":
        return cls(**{key: value[key] for key in cls.__dataclass_fields__})


@dataclass(frozen=True)
class MeepScatteringResult:
    frequency: float
    x: np.ndarray
    y: np.ndarray
    epsilon: np.ndarray
    electric_energy: np.ndarray
    poynting_x: np.ndarray
    poynting_y: np.ndarray
    far_angles_rad: np.ndarray
    far_radial_flux: np.ndarray
    runtime_s: float
    metadata: dict[str, Any]


def _validate_config(config: MeepScatteringConfig) -> None:
    if min(config.periods_x, config.periods_y, config.resolution, config.farfield_angle_count) <= 0:
        raise ValueError("period counts, resolution, and farfield_angle_count must be positive")
    if min(config.pml_thickness, config.monitor_padding, config.source_gap) <= 0.0:
        raise ValueError("PML, monitor padding, and source gap must be positive")
    if not 0.0 < config.fractional_bandwidth < 1.0:
        raise ValueError("fractional_bandwidth must lie in (0, 1)")
    if not 0.0 < config.dft_decay_tolerance < 1.0:
        raise ValueError("dft_decay_tolerance must lie in (0, 1)")


def _radial_poynting_from_farfield(fields: np.ndarray, angles: np.ndarray) -> np.ndarray:
    """Return outward radial time-averaged Poynting flux from Meep far fields."""

    values = np.asarray(fields, dtype=np.complex128)
    theta = np.asarray(angles, dtype=np.float64)
    if values.shape != (theta.size, 6):
        raise ValueError(f"far fields must have shape [n_angles, 6], got {values.shape}")
    ex, ey, ez, hx, hy, hz = (values[:, index] for index in range(6))
    sx = 0.5 * np.real(ey * np.conj(hz) - ez * np.conj(hy))
    sy = 0.5 * np.real(ez * np.conj(hx) - ex * np.conj(hz))
    return sx * np.cos(theta) + sy * np.sin(theta)


def solve_finite_array_scattering_meep(
    structure: FullCellStructureSpec,
    *,
    frequency: float,
    config: MeepScatteringConfig,
) -> MeepScatteringResult:
    """Solve a normally incident +x TE (Hz) pulse for a finite tiled array."""

    _validate_config(config)
    if not isinstance(structure, FullCellStructureSpec):
        structure = FullCellStructureSpec.from_mapping(structure)
    fcen = float(frequency)
    if not np.isfinite(fcen) or fcen <= 0.0:
        raise ValueError("frequency must be finite and positive")

    import meep as mp

    started = time.perf_counter()
    span_x, span_y = float(config.periods_x), float(config.periods_y)
    air_shell = float(config.monitor_padding + config.source_gap)
    cell_x = span_x + 2.0 * (air_shell + config.pml_thickness)
    cell_y = span_y + 2.0 * (config.monitor_padding + config.pml_thickness)
    monitor_x = span_x + 2.0 * config.monitor_padding
    monitor_y = span_y + 2.0 * config.monitor_padding
    source_x = -0.5 * span_x - config.monitor_padding - 0.5 * config.source_gap

    def finite_material(position: Any) -> Any:
        x, y = float(position.x), float(position.y)
        if abs(x) <= 0.5 * span_x and abs(y) <= 0.5 * span_y:
            return mp.Medium(epsilon=structure.epsilon_at(x, y))
        return mp.air

    sim = mp.Simulation(
        cell_size=mp.Vector3(cell_x, cell_y),
        boundary_layers=[mp.PML(config.pml_thickness)],
        sources=[
            mp.Source(
                src=mp.GaussianSource(fcen, fwidth=config.fractional_bandwidth * fcen, is_integrated=True),
                component=mp.Hz,
                center=mp.Vector3(source_x, 0.0),
                size=mp.Vector3(0.0, monitor_y),
            )
        ],
        default_material=finite_material,
        resolution=config.resolution,
        dimensions=2,
    )
    half_x, half_y = 0.5 * monitor_x, 0.5 * monitor_y
    near2far = sim.add_near2far(
        fcen,
        0.0,
        1,
        mp.Near2FarRegion(center=mp.Vector3(0.0, half_y), size=mp.Vector3(monitor_x, 0.0)),
        mp.Near2FarRegion(center=mp.Vector3(0.0, -half_y), size=mp.Vector3(monitor_x, 0.0), weight=-1.0),
        mp.Near2FarRegion(center=mp.Vector3(half_x, 0.0), size=mp.Vector3(0.0, monitor_y)),
        mp.Near2FarRegion(center=mp.Vector3(-half_x, 0.0), size=mp.Vector3(0.0, monitor_y), weight=-1.0),
    )
    dft = sim.add_dft_fields(
        [mp.Ex, mp.Ey, mp.Hz],
        fcen,
        0.0,
        1,
        center=mp.Vector3(),
        size=mp.Vector3(monitor_x, monitor_y),
    )
    sim.run(
        until_after_sources=mp.stop_when_dft_decayed(
            tol=config.dft_decay_tolerance,
            minimum_run_time=config.dft_minimum_run_time,
            maximum_run_time=config.dft_maximum_run_time,
        )
    )
    simulation_end_time = float(sim.meep_time())
    decay_reached_before_max = simulation_end_time < config.dft_maximum_run_time - 1.0 / config.resolution
    if config.require_decay_before_max and not decay_reached_before_max:
        raise RuntimeError(
            f"Meep DFT fields did not satisfy the decay gate before maximum_run_time={config.dft_maximum_run_time}"
        )

    ex = np.asarray(sim.get_dft_array(dft, mp.Ex, 0), dtype=np.complex128)
    ey = np.asarray(sim.get_dft_array(dft, mp.Ey, 0), dtype=np.complex128)
    hz = np.asarray(sim.get_dft_array(dft, mp.Hz, 0), dtype=np.complex128)
    epsilon = np.asarray(
        sim.get_array(center=mp.Vector3(), size=mp.Vector3(monitor_x, monitor_y), component=mp.Dielectric),
        dtype=np.float64,
    )
    x, y, _, _ = sim.get_array_metadata(dft_cell=dft)
    if not (ex.shape == ey.shape == hz.shape == epsilon.shape):
        raise RuntimeError(f"Meep response arrays are misaligned: {ex.shape}, {ey.shape}, {hz.shape}, {epsilon.shape}")
    electric_energy = 0.25 * epsilon * (np.abs(ex) ** 2 + np.abs(ey) ** 2)
    poynting_x = 0.5 * np.real(ey * np.conj(hz))
    poynting_y = -0.5 * np.real(ex * np.conj(hz))

    angles = np.linspace(-math.pi, math.pi, config.farfield_angle_count, endpoint=False, dtype=np.float64)
    radius = config.farfield_radius_wavelengths / fcen
    fields = np.asarray(
        [
            sim.get_farfield(
                near2far,
                mp.Vector3(radius * math.cos(theta), radius * math.sin(theta)),
                config.greencyl_tolerance,
            )
            for theta in angles
        ],
        dtype=np.complex128,
    )
    radial = _radial_poynting_from_farfield(fields, angles)
    negative_fraction = float(np.mean(radial < 0.0))
    radial = np.maximum(radial, 0.0)
    runtime_s = time.perf_counter() - started
    metadata = {
        "solver_backend": "meep.Simulation",
        "meep_version": str(getattr(mp, "__version__", "unknown")),
        "problem": "finite_periodic_array_plane_wave_scattering",
        "polarization": "2d_te_hz",
        "incident_direction": "+x",
        "frequency_a_over_lambda": fcen,
        "periods": [config.periods_x, config.periods_y],
        "resolution_pixels_per_a": config.resolution,
        "pml_thickness_a": config.pml_thickness,
        "near2far_surface": "closed_box_in_air",
        "farfield_radius_a": radius,
        "farfield_negative_flux_fraction_before_clipping": negative_fraction,
        "source_inside_near2far_box": False,
        "simulation_end_time": simulation_end_time,
        "dft_decay_reached_before_max": decay_reached_before_max,
        "geometry_hash": structure.geometry_hash,
        "response_config": asdict(config),
    }
    sim.reset_meep()
    return MeepScatteringResult(
        frequency=fcen,
        x=np.asarray(x, dtype=np.float64),
        y=np.asarray(y, dtype=np.float64),
        epsilon=epsilon.T,
        electric_energy=electric_energy.T,
        poynting_x=poynting_x.T,
        poynting_y=poynting_y.T,
        far_angles_rad=angles,
        far_radial_flux=radial,
        runtime_s=runtime_s,
        metadata=metadata,
    )


@dataclass(frozen=True)
class MeepTransmissionConfig:
    """Two-run empty-reference power-normalized Meep transmission/reflection contract."""

    periods_x: int = 10
    periods_y: int = 1
    y_periodic_strip: bool = True
    resolution: int = 24
    pml_thickness: float = 1.0
    spacer_x: float = 1.0
    spacer_y: float = 1.0
    center_frequency: float = 0.55
    frequency_width: float = 0.30
    nfreq: int = 121
    epsilon_background: float = 1.0
    epsilon_material: float = 11.4
    dft_decay_tolerance: float = 1.0e-6
    dft_minimum_run_time: float = 40.0
    dft_maximum_run_time: float = 1500.0
    require_decay_before_max: bool = True

    def __post_init__(self) -> None:
        if min(int(self.periods_x), int(self.periods_y), int(self.resolution), int(self.nfreq)) <= 0:
            raise ValueError("periods, resolution, and nfreq must be positive")
        if min(float(self.pml_thickness), float(self.spacer_x), float(self.center_frequency), float(self.frequency_width)) <= 0.0:
            raise ValueError("pml_thickness, spacer_x, center_frequency, and frequency_width must be positive")
        if not self.y_periodic_strip and float(self.spacer_y) <= 0.0:
            raise ValueError("spacer_y must be positive for finite 2D arrays")
        if not (0.0 < float(self.dft_decay_tolerance) < 1.0):
            raise ValueError("dft_decay_tolerance must lie in (0, 1)")
        if min(float(self.epsilon_background), float(self.epsilon_material)) <= 0.0:
            raise ValueError("dielectric constants must be positive")

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> "MeepTransmissionConfig":
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass(frozen=True)
class MeepTransmissionResult:
    """Power-normalized transmittance, reflectance, extinction (dB), and group delay."""

    frequencies: np.ndarray
    transmittance: np.ndarray
    reflectance: np.ndarray
    side_scattering: np.ndarray
    power_balance_residual: np.ndarray
    extinction_db: np.ndarray
    group_delay_a_over_c: np.ndarray
    runtime_s: float
    metadata: dict[str, Any]


def solve_normalized_transmission_meep(
    grid: np.ndarray,
    *,
    config: MeepTransmissionConfig,
    reference_cache: dict[str, Any] | None = None,
) -> MeepTransmissionResult:
    """Compute power-normalized TE (Hz) transmittance/reflectance and group delay via two-run Meep."""
    arr = np.asarray(grid, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[0] == 0 or arr.shape[0] != arr.shape[1]:
        raise ValueError("grid must be a nonempty square 2D array")
    if not np.isfinite(arr).all() or np.any(arr < 0.0) or np.any(arr > 1.0):
        raise ValueError("grid values must be finite in [0, 1]")

    import meep as mp

    started = time.perf_counter()
    nx_p = int(config.periods_x)
    ny_p = 1 if config.y_periodic_strip else int(config.periods_y)
    span_x = float(nx_p)
    span_y = float(ny_p)
    pad_x = float(config.spacer_x)
    pml_t = float(config.pml_thickness)

    cell_x = span_x + 2.0 * (pad_x + pml_t)
    if config.y_periodic_strip:
        cell_y = 1.0
        pml_layers = [mp.PML(thickness=pml_t, direction=mp.X)]
        mon_y = cell_y
    else:
        pad_y = float(config.spacer_y)
        cell_y = span_y + 2.0 * (pad_y + pml_t)
        pml_layers = [mp.PML(thickness=pml_t)]
        mon_y = span_y + 2.0 * (0.5 * pad_y)

    src_x = -0.5 * span_x - 0.75 * pad_x
    refl_x = -0.5 * span_x - 0.35 * pad_x
    tran_x = 0.5 * span_x + 0.35 * pad_x

    fcen = float(config.center_frequency)
    df = float(config.frequency_width)
    nfreq = int(config.nfreq)
    bg_med = mp.Medium(epsilon=float(config.epsilon_background))
    hi_med = mp.Medium(epsilon=float(config.epsilon_material))

    def _make_sources() -> list[Any]:
        return [
            mp.Source(
                src=mp.GaussianSource(fcen, fwidth=df, is_integrated=True),
                component=mp.Hz,
                center=mp.Vector3(src_x, 0.0),
                size=mp.Vector3(0.0, mon_y),
            )
        ]

    cache_key = (
        nx_p,
        ny_p,
        bool(config.y_periodic_strip),
        int(config.resolution),
        pml_t,
        pad_x,
        float(config.spacer_y),
        fcen,
        df,
        nfreq,
        float(config.epsilon_background),
    )

    if reference_cache is not None and cache_key in reference_cache:
        ref_bundle = reference_cache[cache_key]
    else:
        sim_ref = mp.Simulation(
            cell_size=mp.Vector3(cell_x, cell_y),
            boundary_layers=pml_layers,
            sources=_make_sources(),
            default_material=bg_med,
            resolution=int(config.resolution),
            dimensions=2,
            k_point=mp.Vector3(0.0, 0.0, 0.0) if config.y_periodic_strip else False,
        )
        refl_ref = sim_ref.add_flux(
            fcen, df, nfreq, mp.FluxRegion(center=mp.Vector3(refl_x, 0.0), size=mp.Vector3(0.0, mon_y))
        )
        tran_ref = sim_ref.add_flux(
            fcen, df, nfreq, mp.FluxRegion(center=mp.Vector3(tran_x, 0.0), size=mp.Vector3(0.0, mon_y))
        )
        pt_dft_ref = sim_ref.add_dft_fields(
            [mp.Hz], fcen, df, nfreq, center=mp.Vector3(tran_x, 0.0), size=mp.Vector3(0.0, 0.0)
        )
        sim_ref.run(
            until_after_sources=mp.stop_when_fields_decayed(
                25.0,
                mp.Hz,
                mp.Vector3(tran_x, 0.0),
                float(config.dft_decay_tolerance),
            )
        )
        freqs = np.asarray(mp.get_flux_freqs(tran_ref), dtype=np.float64)
        inc_flux = np.asarray(mp.get_fluxes(tran_ref), dtype=np.float64)
        refl_data = sim_ref.get_flux_data(refl_ref)
        hz_ref = np.asarray(
            [np.asarray(sim_ref.get_dft_array(pt_dft_ref, mp.Hz, idx)).reshape(-1)[0] for idx in range(nfreq)],
            dtype=np.complex128,
        )
        ref_bundle = {
            "freqs": freqs,
            "inc_flux": inc_flux,
            "refl_data": refl_data,
            "hz_ref": hz_ref,
        }
        sim_ref.reset_meep()
        if reference_cache is not None:
            reference_cache[cache_key] = ref_bundle

    # Tile unit cell across (nx_p, ny_p) in fast C++ MaterialGrid (weights indexed [x, y]).
    tiled_yx = np.tile(arr, (ny_p, nx_p))
    weights_xy = np.ascontiguousarray(tiled_yx.T, dtype=np.float64)
    mat_grid = mp.MaterialGrid(
        mp.Vector3(weights_xy.shape[0], weights_xy.shape[1], 0),
        bg_med,
        hi_med,
        weights=weights_xy,
    )
    geometry = [
        mp.Block(
            size=mp.Vector3(span_x, span_y, mp.inf),
            center=mp.Vector3(0.0, 0.0, 0.0),
            material=mat_grid,
        )
    ]

    sim = mp.Simulation(
        cell_size=mp.Vector3(cell_x, cell_y),
        boundary_layers=pml_layers,
        geometry=geometry,
        sources=_make_sources(),
        default_material=bg_med,
        resolution=int(config.resolution),
        dimensions=2,
        k_point=mp.Vector3(0.0, 0.0, 0.0) if config.y_periodic_strip else False,
    )
    refl_mon = sim.add_flux(
        fcen, df, nfreq, mp.FluxRegion(center=mp.Vector3(refl_x, 0.0), size=mp.Vector3(0.0, mon_y))
    )
    tran_mon = sim.add_flux(
        fcen, df, nfreq, mp.FluxRegion(center=mp.Vector3(tran_x, 0.0), size=mp.Vector3(0.0, mon_y))
    )
    side_top = None
    side_bot = None
    if not config.y_periodic_strip:
        box_x = tran_x - refl_x
        box_cx = 0.5 * (tran_x + refl_x)
        side_top = sim.add_flux(
            fcen, df, nfreq, mp.FluxRegion(center=mp.Vector3(box_cx, 0.5 * mon_y), size=mp.Vector3(box_x, 0.0))
        )
        side_bot = sim.add_flux(
            fcen,
            df,
            nfreq,
            mp.FluxRegion(center=mp.Vector3(box_cx, -0.5 * mon_y), size=mp.Vector3(box_x, 0.0), weight=-1.0),
        )
    pt_dft = sim.add_dft_fields(
        [mp.Hz], fcen, df, nfreq, center=mp.Vector3(tran_x, 0.0), size=mp.Vector3(0.0, 0.0)
    )
    sim.load_minus_flux_data(refl_mon, ref_bundle["refl_data"])

    # Monitor decay at refl_x so threshold is normalized to full incident/reflected wave energy
    # rather than the strongly attenuated (-30..50 dB) stopband tail behind the mirror at tran_x.
    decay_window = max(25.0, float(config.dft_minimum_run_time))
    field_decay_fn = mp.stop_when_fields_decayed(
        decay_window,
        mp.Hz,
        mp.Vector3(refl_x, 0.0),
        float(config.dft_decay_tolerance),
    )

    def _stop_or_timeout(sim_obj: Any) -> bool:
        if float(sim_obj.meep_time()) >= float(config.dft_maximum_run_time):
            return True
        return bool(field_decay_fn(sim_obj))

    sim.run(until_after_sources=_stop_or_timeout)
    end_time = float(sim.meep_time())
    decayed = end_time < float(config.dft_maximum_run_time) - 1.0 / float(config.resolution)
    if config.require_decay_before_max and not decayed:
        sim.reset_meep()
        raise RuntimeError(
            f"Meep transmission DFT did not converge before maximum_run_time={config.dft_maximum_run_time}"
        )

    inc = np.maximum(ref_bundle["inc_flux"], 1.0e-18)
    t_flux = np.asarray(mp.get_fluxes(tran_mon), dtype=np.float64)
    r_flux = -np.asarray(mp.get_fluxes(refl_mon), dtype=np.float64)
    trans = t_flux / inc
    refl = r_flux / inc
    if side_top is not None and side_bot is not None:
        s_flux = np.asarray(mp.get_fluxes(side_top), dtype=np.float64) + np.asarray(
            mp.get_fluxes(side_bot), dtype=np.float64
        )
        side_scat = s_flux / inc
    else:
        side_scat = np.zeros_like(trans)

    balance_res = np.abs(1.0 - (trans + refl + side_scat))
    extinction_db = -10.0 * np.log10(np.clip(trans, 1.0e-12, None))

    hz_out = np.asarray(
        [np.asarray(sim.get_dft_array(pt_dft, mp.Hz, idx)).reshape(-1)[0] for idx in range(nfreq)],
        dtype=np.complex128,
    )
    t_complex = hz_out / np.where(np.abs(ref_bundle["hz_ref"]) > 1e-18, ref_bundle["hz_ref"], 1.0 + 0.0j)
    unwrapped_phase = np.unwrap(np.angle(t_complex))
    freqs = ref_bundle["freqs"]
    # In Meep conventions (e^{-i 2pi f t}), forward propagation phase accumulates as +2pi f n L / c or -2pi f n L / c;
    # taking derivative magnitude consistency via sign of reference propagation:
    if nfreq >= 2:
        group_delay = np.abs(np.gradient(unwrapped_phase, 2.0 * math.pi * freqs))
    else:
        group_delay = np.zeros_like(freqs)

    sim.reset_meep()
    runtime_s = time.perf_counter() - started
    metadata = {
        "solver_backend": "meep.Simulation_two_run_normalized_flux",
        "meep_version": str(getattr(mp, "__version__", "unknown")),
        "y_periodic_strip": bool(config.y_periodic_strip),
        "periods": [nx_p, ny_p],
        "simulation_end_time": end_time,
        "dft_decay_reached_before_max": decayed,
        "max_power_balance_residual": float(np.max(balance_res)),
        "transmission_config": asdict(config),
    }
    return MeepTransmissionResult(
        frequencies=freqs,
        transmittance=trans,
        reflectance=refl,
        side_scattering=side_scat,
        power_balance_residual=balance_res,
        extinction_db=extinction_db,
        group_delay_a_over_c=group_delay,
        runtime_s=runtime_s,
        metadata=metadata,
    )


__all__ = ["MeepScatteringConfig", "MeepScatteringResult", "solve_finite_array_scattering_meep",
           "MeepBroadbandFluxConfig", "solve_finite_array_broadband_flux_meep"]

"""Incident-normalized TE power on four finite-aperture flux planes."""

from dataclasses import dataclass
import time

import numpy as np


@dataclass(frozen=True)
class MeepBroadbandFluxConfig:
    periods: int
    resolution: int
    fmin: float
    fmax: float
    nfreq: int = 32
    pml: float = 1.5
    padding: float = 1.5
    maximum_time: float = 2000
    decay: float = 1e-6
    field_index: int | None = None
    lateral_extension: float = 0.0


def power_balance(incident, left, right, top, bottom):
    """Left is incident-subtracted. The two lateral monitors both face +y."""
    if not np.isfinite(incident).all() or (incident <= 0).any():
        raise ValueError("Invalid reference power")
    t, r, s = right / incident, -left / incident, (top - bottom) / incident
    residual = 1 - t - r - s
    valid = (
        np.isfinite(residual)
        & (np.abs(residual) <= 0.01)
        & (np.minimum(np.minimum(t, r), s) >= -0.001)
    )
    return dict(T=t, R=r, S_side=s, A_residual=residual, valid=valid)


def yee_curl_errors(data, structure, config):
    """Check TE curl on native Yee nodes for a nondispersive scalar medium."""
    dt = data["dt"]
    omega = 2 * np.sin(np.pi * data["field_frequency"] * dt) / dt
    result = {}
    for name, axis, sign in (("Ex", 1, 1), ("Ey", 0, -1)):
        electric = data[name]
        displacement = sign * 1j * config.resolution * np.diff(data["Hz"], axis=axis) / omega
        if electric.shape != displacement.shape:
            raise ValueError("Yee mesh extents are not aligned")
        x, y = [(np.arange(n) - (n - 1) / 2) / config.resolution for n in electric.shape]
        eps = np.ones_like(electric.real)
        a = config.periods / 2
        if structure is not None:
            for i, xx in enumerate(x):
                for j, yy in enumerate(y):
                    if max(abs(xx), abs(yy)) <= a:
                        eps[i, j] = structure.epsilon_at(xx - round(xx), yy - round(yy))
        result["inverse_eps_" + name] = 1 / eps
        interface = np.zeros_like(eps, dtype=bool)
        for ax in (0, 1):
            for direction in (-1, 1):
                interface |= eps != np.roll(eps, direction, axis=ax)
        error = displacement / eps - electric
        for region, mask in (("all", np.ones_like(interface)), ("interface", interface)):
            if mask.any():
                result[name + "_" + region + "_rel_l2"] = float(
                    np.linalg.norm(error[mask]) / np.linalg.norm(electric[mask])
                )
        result[name + "_material_rel_l2"] = float(
            np.linalg.norm(eps * electric - data["D" + name[-1]])
            / np.linalg.norm(data["D" + name[-1]])
        )
    return result


def solve_finite_array_broadband_flux_meep(structure, *, config: MeepBroadbandFluxConfig):
    """One empty and one patterned run, with identical sources and monitor grids."""
    import meep as mp

    c = config
    if not (0 < c.fmin < c.fmax and c.nfreq >= 2 and c.periods > 0 and c.resolution > 0):
        raise ValueError("Invalid spectrum or domain")
    if c.field_index is not None and not 0 <= c.field_index < c.nfreq:
        raise ValueError("Invalid field frequency index")
    started = time.monotonic()
    center = (c.fmin + c.fmax) / 2
    span = c.fmax - c.fmin
    a = c.periods / 2
    h = a + c.padding
    if c.lateral_extension < 0:
        raise ValueError("The flux box must span the full source")
    source_half = h + 2
    y_half = source_half + c.lateral_extension
    width = a
    zero = mp.Vector3()
    planes = [
        mp.FluxRegion(center=mp.Vector3(x, y), size=mp.Vector3(sx, sy))
        for x, y, sx, sy in [
            (-h, 0, 0, 2 * y_half),
            (h, 0, 0, 2 * y_half),
            (0, y_half, 2 * h, 0),
            (0, -y_half, 2 * h, 0),
        ]
    ]

    def material(p):
        if structure is None or max(abs(p.x), abs(p.y)) > a:
            return mp.air
        return mp.Medium(epsilon=structure.epsilon_at(p.x - round(p.x), p.y - round(p.y)))

    fields = {}
    ref = freqs = None
    for empty in (True, False):
        sim = mp.Simulation(
            cell_size=mp.Vector3(2 * (h + c.pml + 1.5), 2 * (y_half + c.pml + 0.5)),
            boundary_layers=[mp.PML(c.pml)],
            resolution=c.resolution,
            dimensions=2,
            default_material=mp.air if empty else material,
            sources=[
                mp.Source(
                    mp.GaussianSource(center, fwidth=span, is_integrated=True),
                    component=mp.Hz,
                    center=mp.Vector3(-h - 0.75, 0),
                    size=mp.Vector3(0, 2 * source_half),
                    amp_func=lambda p: np.exp(-((p.y / width) ** 2)),
                )
            ],
        )
        monitors = [sim.add_flux(center, span, c.nfreq, plane) for plane in planes]
        if not empty:
            net = sim.add_flux(center, span, c.nfreq, planes[0])
            sim.load_minus_flux_data(monitors[0], ref)
            if c.field_index is not None:
                f = float(freqs[c.field_index])
                region = mp.Vector3(c.periods + 1, c.periods + 1)
                dft = sim.add_dft_fields(
                    [mp.Ex, mp.Ey, mp.Hz, mp.Dx, mp.Dy],
                    f,
                    0,
                    1,
                    center=zero,
                    size=region,
                    yee_grid=True,
                )
        sim.run(
            until_after_sources=mp.stop_when_dft_decayed(
                tol=c.decay, maximum_run_time=c.maximum_time
            )
        )
        if sim.meep_time() >= c.maximum_time - 1 / c.resolution:
            raise RuntimeError("DFT decay gate failed")
        if empty:
            incident = np.array(mp.get_fluxes(monitors[0]))
            freqs = np.array(mp.get_flux_freqs(monitors[0]))
            ref = sim.get_flux_data(monitors[0])
        else:
            fluxes = np.array([mp.get_fluxes(m) for m in monitors])
            fields["net_left"] = np.array(mp.get_fluxes(net))
            fields["interference"] = (fields["net_left"] - incident - fluxes[0]) / incident
            if c.field_index is not None:
                for name in ("Ex", "Ey", "Hz", "Dx", "Dy"):
                    fields[name] = sim.get_dft_array(dft, getattr(mp, name), 0).copy()
                fields["field_frequency"] = f
                fields["dt"] = sim.fields.dt
        sim.reset_meep()
    if fields.get("field_frequency"):
        fields.update(yee_curl_errors(fields, structure, c))
    return dict(
        freqs=freqs,
        incident=incident,
        fluxes=fluxes,
        **power_balance(incident, *fluxes),
        **fields,
        runtime_s=time.monotonic() - started,
    )

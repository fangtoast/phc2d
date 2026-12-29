import numpy as np
import pytest

from phc2d.solvers.broadband_flux import power_balance
from phc2d.solvers.meep_scattering import (
    MeepBroadbandFluxConfig,
    solve_finite_array_broadband_flux_meep,
)


class Circle:
    def epsilon_at(self, x, y):
        return 1.0 if x * x + y * y < 0.3**2 else 8.9


def test_outward_flux():
    p = power_balance(*[np.array([v]) for v in (10, -2, 5, 2, -1)])
    assert p["valid"].all()
    assert p["S_side"][0] == pytest.approx(0.3)


def test_replay_fixed_circle(tmp_path, monkeypatch):
    pytest.importorskip("meep")
    from phc2d.workflows.physics import finite_power

    def solve(sample, *, config):
        assert sample.radius == 0.3
        assert config.periods == 9 and config.nfreq == 32
        assert config.decay == 1e-9 and config.maximum_time == 6500
        assert config.fmin == pytest.approx(0.85 * 0.4)
        assert config.lateral_extension == 0
        return power_balance(*[np.full(32, v) for v in (10, -2, 5, 2, -1)])

    monkeypatch.setattr(finite_power, "solve_finite_array_broadband_flux_meep", solve)
    monkeypatch.setattr(finite_power, "solve_circular_air_hole_mpb", pytest.fail)
    row = dict(family="circle", radius=0.3, band=1, lower=0.38, upper=0.42, target=0.4)
    cfg = dict(sizes=[9], resolution=24, convergence=dict(decay=1e-9, maximum_time=6500))
    record, = finite_power.solve_sample((0, row, cfg, tmp_path))
    assert record["passed"] and record["target"] == 0.4
    assert not (tmp_path / "result_0_5.json").exists()


def test_full_frequency_gate():
    values = [np.full(3, v) for v in (1.0, -0.2, 0.5, 0.2, -0.1)]
    values[2][1] += 0.011
    values[1][2], values[2][2] = 0.002, 0.702
    assert power_balance(*values)["valid"].tolist() == [True, False, False]


@pytest.mark.parametrize("structure", [None, Circle()])
def test_real_four_channel(structure):
    mp = pytest.importorskip("meep")
    mp.verbosity(0)
    cfg = MeepBroadbandFluxConfig(3, 24, 0.36, 0.44, nfreq=5, field_index=2)
    data = solve_finite_array_broadband_flux_meep(structure, config=cfg)
    assert np.isfinite(data["Hz"]).all()
    assert data["valid"].all(), {k: data[k] for k in ("T", "R", "S_side", "A_residual")}
    assert data["Ex_all_rel_l2"] < 0.01 and data["Ey_all_rel_l2"] < 0.01
    if structure is not None:
        assert data["Ex_interface_rel_l2"] < 0.01 and data["Ey_interface_rel_l2"] < 0.01

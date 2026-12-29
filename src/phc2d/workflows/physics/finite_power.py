"""Stratified finite-array validation with independently measured power balance."""

import csv
import hashlib
import json
import sys
import time
from pathlib import Path
from multiprocessing import get_context, TimeoutError

import numpy as np
import yaml

from phc2d.data.full_cell import FullCellStructureSpec
from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.solvers.full_cell import (
    FullCellMpbBandSolverConfig,
    binary_material_selector,
    solve_circular_air_hole_mpb,
)
from phc2d.solvers.meep_scattering import (
    MeepBroadbandFluxConfig,
    solve_finite_array_broadband_flux_meep,
)
from .k5_validation import start_run, pool_cpu_seconds


class Sample:
    """Analytic holes, analytic Fourier cells or frozen binary pixel cells."""

    def __init__(self, row):
        self.radius = row.get("radius")
        self.mask = self.selector = None
        if row["family"] == "generated":
            with np.load(row["sample_file"]) as data:
                self.mask = data["binary_mask"][row["sample_row"]]
            if hashlib.sha256(self.mask.tobytes()).hexdigest() != row["mask_sha256"]:
                raise ValueError("Generated mask hash mismatch")
        elif row["family"] == "freeform":
            self.selector = binary_material_selector(
                FullCellStructureSpec.from_mapping(row["structure"])
            )

    def epsilon_at(self, x, y):
        if self.mask is not None:
            n = len(self.mask)
            return 8.9 if self.mask[int((y + 0.5) % 1 * n), int((x + 0.5) % 1 * n)] else 1.0
        if self.selector is not None:
            return 8.9 if self.selector(x, y) else 1.0
        return 8.9 if x * x + y * y >= self.radius**2 else 1.0


def select_samples(cfg):
    import h5py
    from phc2d.hpc import sha256_file

    source = Path(cfg["f0"])
    old = yaml.safe_load((source / "config.resolved.yaml").read_text())
    rows = json.loads((source / "results.json").read_text())
    if (
        len(rows) != 129
        or sha256_file(Path(old["dataset"]["path"])) != old["dataset"]["expected_dataset_sha256"]
    ):
        raise ValueError("F0 inputs incomplete")
    free = []
    with h5py.File(old["dataset"]["path"]) as f:
        for label in ["narrow", "wide", "false", "miss"]:
            for r in sorted((v for v in rows if v["label"] == label), key=lambda v: v["cell"])[:4]:
                lo, hi = r["edges"][-1][-1]
                free.append(
                    dict(
                        family="freeform",
                        cell=r["cell"],
                        band=r["band"],
                        lower=lo,
                        upper=hi,
                        target=round((lo + hi) / 2, 2),
                        source_label=r["category"],
                        structure=json.loads(f["structure_json"][r["cell"]]),
                    )
                )
    with open(cfg["generated"], encoding="utf8") as handle:
        generated = [
            r
            for r in csv.DictReader(handle)
            if r["frequency"] and r["gap"] == "open" and r["solver_status"] == "confirmed"
        ]
    candidates = []
    seen = set()
    for band in cfg["bands"]:
        for narrow in [True, False]:
            pool = [
                r
                for r in generated
                if int(r["lower_band"]) == band
                and (float(r["upper"]) - float(r["lower"]) <= 0.005) == narrow
            ]
            pool.sort(key=lambda r: r["mask_sha256"])
            count = 0
            for r in pool:
                if r["mask_sha256"] in seen:
                    continue
                seen.add(r["mask_sha256"])
                candidates.append(
                    dict(
                        family="generated",
                        band=band,
                        lower=float(r["lower"]),
                        upper=float(r["upper"]),
                        target=float(r["frequency"]),
                        mask_sha256=r["mask_sha256"],
                        sample_file=r["sample_file"],
                        sample_row=int(r["sample_row"]),
                    )
                )
                count += 1
                if count == 3:
                    break
            if count != 3:
                raise ValueError("Insufficient generated samples")
    cells = []
    for i, radius in enumerate(cfg["radii"]):
        cells.extend(
            [
                dict(family="circle", radius=radius, band=1),
                *free[2 * i : 2 * i + 2],
                *candidates[3 * i : 3 * i + 3],
            ]
        )
    if len(cells) != 48:
        raise ValueError("Expected 48 structures")
    return cells


def solve_sample(args):
    import meep as mp

    mp.verbosity(0)
    index, row, cfg, root = args
    sample = Sample(row)
    if row["family"] == "circle" and "target" not in row:
        k, _ = build_full_bz_grid(9)
        f, _ = solve_circular_air_hole_mpb(
            center=(0, 0),
            radius=row["radius"],
            k_points=k,
            config=FullCellMpbBandSolverConfig(3, 64, "TE", 1.0, 8.9, eigensolver_tolerance=1e-9),
        )
        np.savez(root / f"circle_{index}.npz", k=k, w=f)
        lo, hi = float(f[:, 0].max()), float(f[:, 1].min())
        row.update(lower=lo, upper=hi, target=round((lo + hi) / 2, 2))
    target = row["target"]
    records = []
    for size in cfg["sizes"]:
        start = time.process_time()
        c = MeepBroadbandFluxConfig(
            size,
            cfg["resolution"],
            target * 0.85,
            target * 1.16,
            nfreq=32,
            field_index=15,
            **cfg.get("convergence", {}),
        )
        record = dict(
            index=index,
            size=size,
            family=row["family"],
            band=row["band"],
            target=target,
            gap=row["upper"] - row["lower"],
            margin=min(row["upper"] - target, target - row["lower"]),
        )
        try:
            data = solve_finite_array_broadband_flux_meep(sample, config=c)
            np.savez_compressed(root / f"flux_{index}_{size}.npz", **data)
            t = float(data["T"][15])
            record.update(
                passed=bool(data["valid"].all()),
                bad_bins=int((~data["valid"]).sum()),
                max_balance=float(abs(data["A_residual"]).max()),
                side=float(data["S_side"][15]),
                attenuation=-10 * np.log10(t) if t > 0 else None,
                **{k: v for k, v in data.items() if k.endswith("_rel_l2")},
            )
        except RuntimeError as e:
            record.update(passed=False, error=str(e))
        record.update(cpu_s=time.process_time() - start)
        (root / f"result_{index}_{size}.json").write_text(json.dumps(record))
        records.append(record)
    return records


def main(path):
    cfg = yaml.safe_load(Path(path).read_text())
    cells = select_samples(cfg)
    root = start_run(cfg)
    (root / "roster.json").write_text(json.dumps(cells))
    records = []
    with get_context("spawn").Pool(cfg["workers"]) as pool:
        work = pool.imap_unordered(solve_sample, [(i, r, cfg, root) for i, r in enumerate(cells)])
        while len(records) < len(cells) * len(cfg["sizes"]):
            cpu = pool_cpu_seconds(pool)
            (root / "cpu_meter.txt").write_text(str(cpu))
            if cpu > cfg["core_hours"] * 3600 - 60:
                raise SystemExit("EM0 budget exhausted")
            try:
                items = work.next(timeout=5)
            except TimeoutError:
                continue
            records.extend(items)
            with (root / "run.log").open("a") as log:
                print(items, file=log)
            (root / "results.json").write_text(json.dumps(records))
            (root / "metrics.json").write_text(
                json.dumps(
                    dict(
                        completed=len(records),
                        passed=sum(r["passed"] for r in records),
                        expected=len(cells) * len(cfg["sizes"]),
                    )
                )
            )


if __name__ == "__main__":
    main(sys.argv[1])

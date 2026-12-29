"""Pair-targeted refinement of frozen K5 validation errors."""

import json
import sys
import time
from multiprocessing import get_context
from pathlib import Path

import numpy as np

from phc2d.physics.bz_gap_refinement import propose_gap_extrema_refinement_points
from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig, make_adaptive_te_solver
from phc2d.data.full_cell import FullCellStructureSpec
from .k5_validation import gaps, load_validation, start_run, pool_cpu_seconds


def roster(cfg, idx, truth, k):
    base = Path(cfg["baseline"])
    predictions = []
    for folder in [Path(cfg["previous"]), *(base / arm for arm in "ABCD")]:
        with np.load(folder / "predictions.npz") as data:
            for key, expected in zip(("truth", "idx_val", "k_points"), (truth, idx, k)):
                np.testing.assert_allclose(data[key], expected, atol=1e-7)
            predictions.append(gaps(data["prediction"]) > 0)
    g = gaps(truth)
    narrow = (g > 0) & (g <= 0.005)
    common = narrow & ~np.any(predictions, axis=0)
    target = np.argwhere(common)
    record = json.loads((base / "common_narrow.json").read_text())
    used = set(idx[target[:, 0]].tolist())
    if len(target) != 33 or used != set(record["cells"]) - set(record["found"]):
        raise ValueError("Common misses differ from frozen audit")
    rows = [(int(idx[i]), int(j + 1), "miss") for i, j in target]
    hits = predictions[1].astype(int) + predictions[2]
    for label, mask in (("narrow", narrow), ("wide", g > 0.005), ("false", (g <= 0) & (hits > 0))):
        pool = np.argwhere(mask)
        for pos in range(cfg["controls"]):
            band = target[pos % len(target), 1]
            i, j = min(
                ((i, j) for i, j in pool if idx[i] not in used),
                key=lambda ij: (
                    abs(ij[1] - band),
                    -hits[ij] if label == "false" else 0,
                    abs(g[ij]),
                    idx[ij[0]],
                ),
            )
            used.add(int(idx[i]))
            rows.append((int(idx[i]), int(j + 1), label))
    return rows


def canonical(points):
    q = np.rint(np.asarray(points) * 144).astype(int)
    return {min(tuple((v + 72) % 144 - 72), tuple((-v + 72) % 144 - 72)) for v in q}


def classify(edges, floor):
    values = np.array(edges)
    u = max(
        floor, abs(np.diff(values[:, -1], axis=0)).max(), abs(values[:, -1] - values[:, -2]).max()
    )
    gap = float(np.diff(values[-1, -1])[0])
    return dict(
        gap=gap,
        u=float(u),
        category="A" if gap > 2 * u else "B" if gap <= 0 else "C",
        critical=bool(abs(gap) <= 2 * u),
    )


def solve_case(args):
    root, cfg, row, structure, k, truth = args
    cell, band, label = row
    start = time.process_time()
    traces = []
    for r in cfg["resolutions"]:
        if "resume" in cfg:
            previous = Path(cfg["resume"]) / f"{cell}_{r}.npz"
            if previous.exists():
                with np.load(previous) as data:
                    traces.append(data["edges"].tolist())
                continue
        params = FullCellMpbBandSolverConfig(
            band + 1, r, "TE", 1.0, 8.9, eigensolver_tolerance=cfg["tolerance"], band_guard_count=1
        )
        solver = make_adaptive_te_solver(FullCellStructureSpec.from_mapping(structure), params)

        def solve(keys):
            points = np.asarray(sorted(keys)) / 144.0
            w = solver(points)
            if not np.isfinite(w).all():
                raise ValueError("Nonfinite MPB spectrum")
            return points, w

        keys = canonical(k)
        extra = canonical(
            [[0.5, 0], [0, 0.5], [0.5, 0.5], [0.5, 0.25], [0.25, 0.5], [0.5, -0.25], [-0.25, 0.5]]
        )
        if r == 64:
            pts, w = solve(extra)
            pts = np.vstack((pts, np.rint(k.astype(float) * 9) / 9))
            w = np.vstack((w, truth[:, : band + 1]))
        else:
            pts, w = solve(keys | extra)
        keys |= extra
        trace = []
        for level in range(cfg["levels"] + 1):
            if level:
                candidates = propose_gap_extrema_refinement_points(
                    pts,
                    w,
                    step=1 / (9 * 2**level),
                    lower_band_min_one_based=band,
                    lower_band_max_one_based=band,
                )
                new = canonical(candidates) - keys
                if new:
                    p, f = solve(new)
                    pts, w = np.vstack((pts, p)), np.vstack((w, f))
                    keys |= new
            trace.append([float(w[:, band - 1].max()), float(w[:, band].min())])
        np.savez(root / f"{cell}_{r}.npz", k=pts, w=w, edges=trace, cpu=time.process_time() - start)
        traces.append(trace)
    result = dict(
        cell=cell,
        band=band,
        label=label,
        coarse=float(gaps(truth)[band - 1]),
        edges=traces,
        cpu=time.process_time() - start,
        **classify(traces, cfg["floor"]),
    )
    (root / f"{cell}.json").write_text(json.dumps(result))
    return result


def main(path):
    import h5py

    cfg, idx, truth, k = load_validation(path)
    rows = roster(cfg, idx, truth, k)
    root = start_run(cfg)
    (root / "roster.json").write_text(json.dumps(rows))
    if "resume" in cfg:
        import yaml

        old = Path(cfg["resume"])
        previous = yaml.safe_load((old / "config.resolved.yaml").read_text())
        for key in ("dataset", "levels", "tolerance", "resolutions", "floor"):
            if cfg[key] != previous[key]:
                raise ValueError("Incompatible refinement source")
        if (old / "roster.json").read_bytes() != (root / "roster.json").read_bytes():
            raise ValueError("Cannot resume with a different roster")
    with h5py.File(cfg["dataset"]["path"]) as f:
        tasks = [
            (
                root,
                cfg,
                row,
                json.loads(f["structure_json"][row[0]]),
                k,
                truth[np.searchsorted(idx, row[0])],
            )
            for row in rows
        ]
    results = []
    limit = (cfg["core_hours"] - cfg["prior_core_hours"]) * 3600 - 60
    start = time.monotonic()
    with get_context("spawn").Pool(cfg["workers"]) as pool:
        stream = pool.imap_unordered(solve_case, tasks)
        while len(results) < len(tasks):
            cpu = pool_cpu_seconds(pool)
            (root / "cpu_meter.txt").write_text(str(cpu))
            remaining = limit - cpu
            if remaining <= 0:
                break
            from multiprocessing import TimeoutError

            try:
                result = stream.next(timeout=min(5, remaining))
            except TimeoutError:
                continue
            results.append(result)
            with (root / "run.log").open("a") as log:
                print(result["cell"], result["category"], result["cpu"], file=log)
            (root / "results.json").write_text(json.dumps(results))
            (root / "metrics.json").write_text(
                json.dumps(
                    dict(
                        completed=len(results),
                        expected=len(rows),
                        elapsed=time.monotonic() - start,
                        misses={
                            key: sum(r["category"] == key and r["label"] == "miss" for r in results)
                            for key in "ABC"
                        },
                    )
                )
            )
    if len(results) != len(rows):
        raise SystemExit("F0 wall allocation exhausted")


if __name__ == "__main__":
    main(sys.argv[1])

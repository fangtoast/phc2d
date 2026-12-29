"""Time fresh MPB parent measurements under fixed and feedback-driven acquisition."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
import os
from pathlib import Path
import sys
from time import perf_counter, process_time

import numpy as np
import yaml

from .band_sampling import BandSampler


def solve_part(mask, points, resolution):
    from phc2d.replay.generated_masks import solver_config
    from phc2d.solvers.full_cell import solve_bands_for_periodic_binary_grid_mpb

    start = process_time()
    bands, meta = solve_bands_for_periodic_binary_grid_mpb(
        mask, k_points=points, config=solver_config(resolution))
    if meta["grid_sha256"] != sha256(mask.tobytes()).hexdigest():
        raise ValueError("geometry changed")
    return bands, process_time()-start, meta


def measure(sampler, arm, solve, start):
    """Pass fresh observations to the sampler. There is no archive argument."""
    batches, seen, spectra = [], [], []
    cpu = 0.

    def observe(ids):
        nonlocal cpu
        if len(set(seen).union(ids)) != len(seen)+len(ids):
            raise ValueError("repeated query")
        t = perf_counter()
        bands, cost = solve(ids)
        end = perf_counter()
        if bands.shape != (len(ids), 10) or not np.isfinite(bands).all() or cost < 0:
            raise ValueError("incomplete solve")
        seen.extend(ids)
        cpu += cost
        batches.append(dict(points=len(seen), wall=end-start, solve_wall=end-t, cpu=cpu))
        spectra.append(bands)
        return bands[:, 7:9].astype(np.float32)

    plan = sampler.query(arm, observe)[0]
    np.testing.assert_array_equal(seen, plan)
    return plan, np.vstack(spectra), batches


def execute(mask, k, sampler, arm, cfg):
    meta = {}
    workers = cfg["workers"]
    start = perf_counter()
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
        def solve(ids):
            jobs = [pool.submit(solve_part, mask, pts, cfg["resolution"])
                    for pts in np.array_split(k[ids], workers)]
            results = [job.result() for job in jobs]
            for _, _, row in results:
                if meta and row != meta:
                    raise ValueError("inconsistent solver metadata")
                meta.update(row)
            return np.vstack([x[0] for x in results]), sum(x[1] for x in results)
        plan, bands, batches = measure(sampler, arm, solve, start)
    return plan, bands, batches, meta


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2)


def setup(out, cfg):
    from phc2d.replay.sparse_parent import parent_grid
    from .spectral_replay import digest, support_index

    archive = Path(cfg["parents"])
    ref = Path(cfg["reference"])
    old = Path(cfg["sampler"])
    main = yaml.safe_load((old/"config.resolved.yaml").read_text())
    history = Path(main["reference"])
    base = yaml.safe_load((history/"config.resolved.yaml").read_text())
    freeze = read(history/"freeze.json")
    locks = [archive/"freeze.json", ref/"lock.json", old/"lock.json", old/"transfer.lock.json"]
    for entries in [freeze["hashes"], *[read(path) for path in locks]]:
        for key, expected in entries.items():
            if digest(Path(key)) != expected:
                raise ValueError(f"input changed: {key}")
    files = [Path(__file__), Path(__file__).with_name("band_sampling.py"), out/"config.resolved.yaml",
             history/"freeze.json", old/"config.resolved.yaml", ref/"102_B8.npz", *locks,
             Path("src/phc2d/solvers/full_cell.py"), Path("src/phc2d/replay/generated_masks.py")]
    write(out/"lock.json", {str(path): digest(path) for path in files})
    masks = np.load(archive/"choices.npy")[::3]
    roster = read(archive/"roster.json")
    for j, i in enumerate(cfg["ids"]):
        row = roster[i]
        if (row["selection"] != cfg["strata"][j] or row["target"] != cfg["targets"][j % 2]
                or sha256(masks[i].tobytes()).hexdigest() != row["sha256"][0]):
            raise ValueError("roster changed")
    with np.load(base["training"]) as z:
        keep = np.array(freeze["keep"])
        if max(keep) >= int(z["h"]):
            raise ValueError("outside history")
        train = z["omega"][keep[z["band"][keep] == 7], 0]
        k = z["k"]
    solve_k = np.load(archive/"k.npy")
    np.testing.assert_array_equal(k, solve_k.astype(k.dtype))
    idx = support_index(k, parent_grid(9, boundary=True))
    sampler = BandSampler(k, idx, train, main["acquisition"])
    if len(train) != 57 or len(sampler.base) != 44 or cfg["solver"]["lower_band"] != 8:
        raise ValueError("unexpected acquisition settings")
    np.save(out/"k.npy", solve_k)
    return masks, solve_k, sampler


def summary(records, ids, prefixes):
    ratios = {}
    for n in prefixes:
        wall, cpu = [], []
        for i in ids:
            fixed = records[f"{i}_original"]["batches"][-1]
            live = next(r for r in records[f"{i}_adaptive"]["batches"] if r["points"] == n)
            wall.append(live["wall"]/fixed["wall"])
            cpu.append(live["cpu"]/fixed["cpu"])
        ratios[n] = dict(wall=wall, cpu=cpu, median_wall=float(np.median(wall)),
                         median_cpu=float(np.median(cpu)))
    return ratios


def run(out):
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    if (not sys.platform.startswith("linux") or Path(sys.prefix).name != "meep_env"
            or any(os.environ.get(x) != "1" for x in
                   ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"])):
        raise RuntimeError("use WSL Ubuntu meep_env, single-thread workers")
    write(out/"started.json", dict(pid=os.getpid(), executable=sys.executable))
    masks, k, sampler = setup(out, cfg)
    records = {}
    for i, first in zip(cfg["ids"], cfg["first"], strict=True):
        for arm in (first, "adaptive" if first == "original" else "original"):
            key = f"{i}_{arm}"
            print("starting", key, flush=True)
            plan, bands, batches, meta = execute(masks[i], k, sampler, arm, cfg["solver"])
            np.savez(out/(key+".npz"), plan=plan, bands=bands)
            with np.load(Path(cfg["sampler"])/"102_B8.npz") as old:
                np.testing.assert_allclose(old["k"], k, atol=1e-7, rtol=0)
                delta = abs(bands[:, 7:9]-old["parent"][i, plan])
            expect = [84] if arm == "original" else [44, 52, 60, 68, 76, 84]
            record = dict(batches=batches, solver=meta, max_abs=float(delta.max()))
            write(out/(key+".json"), record)
            if [b["points"] for b in batches] != expect or not delta.max() <= cfg["solver"]["tolerance"]:
                raise ValueError("query count or common-point discrepancy")
            records[key] = record
            print("finished", key, batches[-1]["wall"], record["max_abs"], flush=True)
    write(out/"results.json", summary(records, cfg["ids"], cfg["prefixes"]))
    print("PASS", flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

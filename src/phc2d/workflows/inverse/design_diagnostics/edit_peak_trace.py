"""Trace the stored B8 child rankings back to sampled and refined band extrema."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import csv
import json
import sys
from zipfile import ZipFile

import numpy as np

from .online_parent import read, write


CORE = "a789488d4177f0afb9c2a434afd72e6a92850ea0522872fb89325ab9ef1c9c43"
STEPS = ("eight", "parent52", "common", "all_common", "refined")
equal = np.testing.assert_array_equal


def nearest(k, samples):
    """Periodic distance with k and -k equivalent, in reciprocal lattice units."""
    delta = samples[:, None] - np.asarray(k) * np.array([-1., 1.])[:, None]
    return float(np.linalg.norm(delta - np.rint(delta), axis=-1).min())


def trace(k, pair, grid, plan, spread, target):
    if (k.shape != pair.shape or k.shape[1] != 2 or not np.isfinite(pair).all()
            or not np.isfinite(k).all() or not np.isin(spread, plan).all()):
        raise ValueError("invalid spectrum or non-nested observations")
    # Match the last occurrence for the shared grid. Keep all repeated samples
    # in a second comparison so that repeats cannot masquerade as refinement.
    table = {}
    for i, point in enumerate(k.astype(np.float32)):
        table.setdefault(tuple(point), []).append(i)
    groups = [table[tuple(p)] for p in grid.astype(np.float32)]
    ids = np.array([g[-1] for g in groups])
    common = np.array([i for g in groups for i in g])
    if len(np.unique(ids)) != len(grid):
        raise ValueError("nonunique shared grid")
    stages = (ids[spread], ids[plan], ids, common, np.arange(len(k)))
    result = {}
    for step, rows in zip(STEPS, stages, strict=True):
        y = pair[rows]
        lo, hi = float(y[:, 0].max()), float(y[:, 1].min())
        result[step] = min(target - lo, hi - target)
    side = 0 if target - lo <= hi - target else 1
    edge = lo if side == 0 else hi
    peaks = k[pair[:, side] == edge]
    result.update(lower=lo, upper=hi, band=8 + side, ties=len(peaks),
                  kx=float(peaks[0, 0]), ky=float(peaks[0, 1]))
    for step, rows in zip(STEPS[:3], stages[:3], strict=True):
        result["dist_" + step] = min(nearest(p, k[rows]) for p in peaks)
    return result, pair[ids]


def extract(z, seed, root, locks):
    def arrays(name):
        with np.load(BytesIO(z.read(name + ".npz"))) as data:
            return dict(data)

    q = arrays(f"142/{seed}_plan")
    a = arrays(f"142/{seed}_actions")
    d = arrays(f"137/{seed}_data")
    aux = arrays(f"141/{seed}_data")
    for field in ("plan", "targets", "parent"):
        equal(q[field], d[field])
    equal(q["spread"], d["points"])
    equal(q["enabled"], arrays(f"141/{seed}")["enabled"])
    equal(q["ids"], np.arange(256))
    equal(q["k"], np.load(BytesIO(z.read("141/grid.npy"))))
    equal(a["action/spread"][:, 0], d["original"])
    if q["k"].shape != (2076, 2) or q["plan"].shape != (256, 52):
        raise ValueError("wrong sampling plan")
    path = root if seed == 20262381 else root / str(seed)
    index = {}
    manifests = sorted(path.glob("block*/b*part*/manifest.json"))
    if seed == 20262381:
        manifests.extend(sorted((root / str(seed)).glob("unet_*/manifest.json")))
    for file in manifests:
        locks[file.as_posix()] = sha256(file.read_bytes()).hexdigest()
        for j, row in enumerate(read(file)):
            key = row["index"], row["action"]
            if key in index:
                raise ValueError("duplicate child")
            index[key] = file.parent / f"mpb/out/cell_{j}", row
    full = q["enabled"].all(1) & d["converged"].all(1)
    offset = np.cumsum(q["enabled"].ravel()).reshape(256, 2) - 1
    for i in np.flatnonzero(full):
        target = float(q["targets"][i, 0])
        delta = float(d["margin"][i, 1] - d["margin"][i, 2])
        radius = float(d["error"][i, 1:].sum())
        items = []
        for action in (1, 2):
            cell, rec = index[i, action]
            h = sha256(d["masks"][i, action].tobytes()).hexdigest()
            equal([rec["index"], rec["action"], rec["frequency"], rec["lower_band"]],
                  [i, action, target, 8])
            if rec["sha256"] != h or read(cell / "identity.json")["mask_sha256"] != h:
                raise ValueError("mask identity mismatch")
            for file in ("identity.json", "refined_spectrum.npz"):
                locks[(cell / file).as_posix()] = sha256((cell / file).read_bytes()).hexdigest()
            with np.load(cell / "refined_spectrum.npz") as raw:
                result, aligned = trace(raw["k_points"], raw["bands"][:, 7:9], q["k"],
                                        q["plan"][i], q["spread"][i], target)
            pos = offset[i, action - 1]
            equal(aligned[q["spread"][i]], a["obs/spread"][pos])
            equal(aligned[aux["eval_points"][pos]], aux["truth"][pos])
            equal([result["lower"], result["upper"]], d["edges"][i, action])
            equal(result["refined"], d["margin"][i, action])
            items.append(dict(seed=seed, row=int(i), action=action, target=target,
                              noise=int(d["noise"][i]), status=str(d["status"][i, action]),
                              error=float(d["error"][i, action]), clean=bool(d["clean"][i, action]),
                              selected=bool(d["original"][i] == action), **result))
        orders = {s: 1 if items[0][s] >= items[1][s] else 2 for s in STEPS}
        equal(orders["eight"], a["order/spread"][i, 0])
        yield dict(seed=seed, row=int(i), separated=abs(delta) > radius, gap=abs(delta),
                   error_sum=radius, **orders), items


def counts(rows):
    best = np.array([x["refined"] for x in rows])
    was_wrong = None
    report = {}
    for step in STEPS:
        wrong = np.array([x[step] for x in rows]) != best
        stats = dict(wrong=int(wrong.sum()))
        if was_wrong is not None:
            stats.update(corrected=int((was_wrong & ~wrong).sum()), introduced=int((~was_wrong & wrong).sum()))
        report[step] = stats
        was_wrong = wrong
    return dict(pairs=len(rows), steps=report)


def run(core, root, out):
    if sha256(core.read_bytes()).hexdigest() != CORE:
        raise ValueError("unknown core archive")
    pairs, peaks, locks = [], [], {}
    with ZipFile(core) as z:
        for seed in (20262381, 20262382, 20262383):
            for row, children in extract(z, seed, root, locks):
                pairs.append(row)
                peaks.extend(children)
            print(seed, len(pairs), "cumulative complete pairs", flush=True)
    resolved = [r for r in pairs if r["separated"]]
    wrong = {(r["seed"], r["row"]) for r in resolved if r["eight"] != r["refined"]}
    equal([len(pairs), len(resolved), len(wrong)], [349, 227, 6])
    adverse = [x for x in peaks if (x["seed"], x["row"]) in wrong]
    report = dict(all=counts(pairs), separated=counts(resolved),
                  ambiguous=counts([r for r in pairs if not r["separated"]]))
    report["positive"] = {step: sum(x[step] > 0 for x in peaks) for step in STEPS}
    report["repeat_max_change"] = max(abs(x["common"] - x["all_common"]) for x in peaks)
    out.mkdir(parents=True, exist_ok=False)
    for filename, records in (("pairs", pairs), ("peaks", peaks), ("wrong", adverse)):
        with (out / f"{filename}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    write(out / "metrics.json", report)
    write(out / "inputs.json", dict(core=CORE, files=locks, script=sha256(Path(__file__).read_bytes()).hexdigest()))
    print(json.dumps(report["separated"]))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

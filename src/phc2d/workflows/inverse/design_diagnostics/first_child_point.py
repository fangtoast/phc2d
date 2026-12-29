"""Reorder a fixed set of eight child queries, using only the measured parent and edit."""
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .child_stopping import stop_queries
from .generated_spectra import noise_contrast
from .online_parent import read, write
from .spectral_replay import digest


def orders(plan, parent, t, points, add):
    """Return permutations of eight slots. Both band extrema can share one slot."""
    n = len(plan)
    if (plan.shape != (n, 52) or parent.shape != (n, 52, 2) or points.shape != (n, 8)
            or t.shape != (n, 1) or add.shape != (n,) or add.dtype.kind != "b"
            or not np.isfinite(parent).all() or not np.isfinite(t).all()
            or any((x < 0).any() or (np.diff(np.sort(x, axis=1)) == 0).any() for x in (plan, points))
            or not (points[:, :, None] == plan[:, None, :]).any(2).all()):
        raise ValueError("invalid parent or child plan")
    lo = parent[:, :, 0].argmax(1)
    hi = parent[:, :, 1].argmin(1)
    rows = np.arange(n)
    if (not np.array_equal(plan[rows, lo], points[:, 0])
            or not np.array_equal(plan[rows, hi], points[rows, (hi != lo).astype(int)])):
        raise ValueError("missing parent band extrema")
    lower_slack = t[:, 0] - parent[rows, lo, 0].astype(float)
    upper_slack = parent[rows, hi, 1].astype(float) - t[:, 0]

    def permute(use_upper):
        ix = np.tile(np.arange(8), (n, 1))
        switch = use_upper & (hi != lo)
        ix[switch, :2] = [1, 0]
        return ix

    return dict(lower=permute(False), upper=permute(True), direction=permute(add),
                reverse=permute(~add), limiting=permute(upper_slack < lower_slack))


def measure(data, order, schedule, observe):
    if schedule[-1] != 8 or not np.array_equal(np.sort(order, axis=1), np.tile(np.arange(8), (len(order), 1))):
        raise ValueError("all eight slots must be available")
    args = (data["parent"], data["targets"], data["clean"], data["matched"], order, schedule)
    seen = np.full((len(order), 2, 8, 2), np.nan)

    def fetch(rows, arms, slots):
        ix = rows[:, None], arms[:, None], slots
        if np.isfinite(seen[ix]).any():
            raise ValueError("slot already measured")
        observed = observe(rows, arms, slots)
        seen[ix] = observed
        return observed

    action, counts = stop_queries(*args, fetch)
    replay = stop_queries(*args, lambda r, a, s: seen[r[:, None], a[:, None], s])
    np.testing.assert_array_equal(action, replay[0])
    np.testing.assert_array_equal(counts, replay[1])
    np.testing.assert_array_equal(counts, np.isfinite(seen[..., 0]).sum(2))
    rounds = (counts.max(1)[:, None] >= np.asarray(schedule)).sum(1)
    return action, counts, rounds


def prepare(cfg, seed, checked):
    roster = Path(cfg["masks"]) / str(seed)
    rows = read(checked(roster / "lock.json", cfg["rosters"][seed]))["rows"]
    x = np.load(checked(roster / "pool.npy"))
    add = np.array([v["add"] for v in rows])
    matched = np.array([v["matched"] for v in rows])
    delta = x[:, 1:].astype(int) - x[:, :1].astype(int)
    if len(rows) != 256 or x.shape != (256, 3, 64, 64) or not np.isin(x, [0, 1]).all():
        raise ValueError("unexpected masks")
    np.testing.assert_array_equal(np.abs(delta).sum((2, 3)), np.repeat((8*matched)[:, None], 2, 1))
    np.testing.assert_array_equal(delta.sum((2, 3)), np.repeat((np.where(add, 8, -8)*matched)[:, None], 2, 1))
    for masks, row in zip(x, rows, strict=True):
        if row["sha256"] != [sha256(m.tobytes()).hexdigest() for m in masks] or row["lower_band"] != 8:
            raise ValueError("mask identity changed")
    stop = Path(cfg["stopping"])
    transfer = Path(cfg["transfer"])
    if seed == 20262383:
        d = transfer / "evaluate"
        ready = read(checked(d / "ready.json", cfg["ready"]))
        lookup = read(checked(d / "plans.json", ready["plans"]))
        file = checked(d / "queries.npz", lookup["queries.npz"])
        lock = read(checked(d / "decisions.json", ready["decisions"]))
        grid = transfer / f"{seed}_grid.npz"
        sources = (grid, ready["grid"], d / "stopping.npz", lock["stopping.npz"],
                   d / "counts.npz", lock["counts.npz"])
    else:
        lock = read(checked(stop / "lock.json", cfg["lock"]))
        file = Path(cfg["feedback"]) / f"{seed}_queries.npz"
        checked(file, lock[file.as_posix()])
        grid = Path(cfg["archive"]) / f"{seed}_grid.npz"
        ref, num = (stop / f"{seed}_{tag}.npz" for tag in ["actions", "counts"])
        sources = (grid, lock[grid.as_posix()], ref, lock[ref.as_posix()], num, lock[num.as_posix()])
    q = dict(np.load(file))
    data = dict(parent=q["parent/adaptive"], plan=q["plan/adaptive"], points=q["points/adaptive/spread"],
                add=add, matched=matched, clean=q["clean"], targets=q["targets"],
                noise=np.array([r["noise_offset"] for r in rows]))
    np.testing.assert_array_equal(q["matched"], matched)
    np.testing.assert_array_equal(q["targets"][:, 0], [r["frequency"] for r in rows])
    np.testing.assert_array_equal(np.sort(data["noise"]), np.repeat(np.arange(64), 4))
    perms = orders(data["plan"], data["parent"], data["targets"], data["points"], add)
    return data, perms, sources


def evaluate(data, perms, sources, cfg, checked):
    grid, h, ref, h_ref, num, h_num = sources
    rows = np.arange(len(data["plan"]))[:, None]
    with np.load(checked(grid, h)) as z:
        for key in ("matched", "noise"):
            np.testing.assert_array_equal(z[key], data[key])
        omega = z["omega"]
    np.testing.assert_array_equal(omega[rows, 0, data["plan"]], data["parent"])
    with np.load(checked(ref, h_ref)) as f:
        original = f["spread/full"]
    stored = dict(np.load(checked(num, h_num)))
    points = data["points"]

    def observe(i, j, slots):
        return omega[i[:, None], j[:, None]+1, points[i[:, None], slots]]

    entries, costs, rounds, log = {}, {}, {}, {}
    for method, schedule in cfg["schedules"].items():
        order = perms.get(method, perms["lower"])
        chosen, n, k = measure(data, order, schedule, observe)
        np.testing.assert_array_equal(chosen, original)
        if method in ("full", "four", "two"):
            prev = {"full": "full", "four": "split", "two": "two_then_six"}[method]
            if "spread/"+prev in stored:
                np.testing.assert_array_equal(n, stored["spread/"+prev])
            else:
                np.testing.assert_array_equal(n, np.where(stored["spread/staged"] == 4, 8, stored["spread/staged"]))
        costs[method], rounds[method] = 52+n.sum(1), k
        log["counts/"+method] = n
        entries[method] = dict(points=int(costs[method].sum()), rounds=int(k.sum()),
                               stopped=int(((n > 0) & (n < 8)).sum()), changed=0)
    active = log["counts/full"] > 0
    values = np.stack([omega[rows, j, points] for j in (1, 2)], axis=1)
    parent, targets = data["parent"].astype(float), data["targets"]
    bound = np.minimum(targets[:, 0]-parent[..., 0].max(1), parent[..., 1].min(1)-targets[:, 0])
    below = np.minimum(targets[:, :, None]-values[..., 0].astype(float),
                       values[..., 1].astype(float)-targets[:, :, None]) <= bound[:, None, None]
    can_stop = active & below.any(2)
    floor = 52*len(points) + int(np.where(active, np.where(can_stop, 1, 8), 0).sum())
    control = cfg["control"]
    for key, info in entries.items():
        def compare(v):
            return noise_contrast(v[key]-v[control], data["noise"], np.ones(len(points), bool), **cfg["bootstrap"])
        info.update(cost_difference=compare(costs), round_difference=compare(rounds),
                    fewer=int((costs[key] < costs[control]).sum()), more=int((costs[key] > costs[control]).sum()))
    primary = cfg["primary"]
    split = {}
    for label, mask in [("add", data["add"]), ("remove", ~data["add"])]:
        split[label] = dict(eligible=int(active[mask].sum()), excludable=int(can_stop[mask].sum()),
                            first={key: int((log["counts/"+key][mask] == 1).sum()) for key in perms})
    log.update(values=values, original=original, **data)
    return log, dict(methods=entries, split=split, floor=floor, eligible=int(active.sum()),
                     excludable=int(can_stop.sum()), shared_extrema=int(np.all(perms["lower"] == perms["upper"], 1).sum()),
                     saved=entries[control]["points"]-entries[primary]["points"],
                     fewer_queries=entries[primary]["cost_difference"]["interval"][1] < 0)


def run(out):
    start = perf_counter()
    hashes = {}

    def checked(file, expect=None):
        value = digest(file)
        if expect is not None and expect != value:
            raise ValueError(f"changed file: {file}")
        hashes[file.as_posix()] = value
        return file

    cfg = yaml.safe_load(checked(out/"config.resolved.yaml").read_text())
    for name in ("first_child_point", "child_stopping", "screen_decisions", "generated_spectra"):
        checked(Path(__file__).with_name(name+".py"))
    panels = {seed: prepare(cfg, seed, checked) for seed in cfg["seeds"]}
    plans = {}
    for seed, (_, perms, _) in panels.items():
        f = out/f"{seed}_orders.npz"
        with f.open("xb") as stream:
            np.savez_compressed(stream, **perms)
        plans[f.name] = digest(f)
    write(out/"plans.json", plans)
    stats, files = {}, {}
    for seed, (data, perms, sources) in panels.items():
        log, summary = evaluate(data, perms, sources, cfg, checked)
        f = out/f"{seed}_decisions.npz"
        with f.open("xb") as stream:
            np.savez_compressed(stream, **log)
        stats[str(seed)], files[f.name] = summary, digest(f)
    write(out/"lock.json", hashes)
    write(out/"decisions.json", files)
    write(out/"metrics.json", stats)
    write(out/"results.json", dict(seconds=perf_counter()-start, solver_calls=0,
                                   metrics=digest(out/"metrics.json"), scope=cfg["scope"]))
    print("PASS", len(stats), "panels", len(cfg["schedules"]), "schedules")


if __name__ == "__main__":
    run(Path(sys.argv[1]))

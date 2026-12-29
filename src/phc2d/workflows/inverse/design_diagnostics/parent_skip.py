"""Conditional skipping from single-sign edits. Keep the measured bound as control."""
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .first_child_point import measure, orders
from .generated_spectra import noise_contrast
from .online_parent import read, write
from .spectral_replay import digest


def gate(masks, plan, parent, points, targets, matched):
    """Require both children to have the same one-sided edit and a common limiting point."""
    n = len(plan)
    if (masks.ndim != 4 or masks.shape[:2] != (n, 3) or not np.isin(masks, [0, 1]).all()
            or plan.shape != (n, 52) or points.shape != (n, 8) or parent.shape != (n, 52, 2)
            or targets.shape != (n, 1) or matched.shape != (n,) or matched.dtype.kind != 'b'
            or not np.isfinite(parent).all() or not np.isfinite(targets).all()
            or any((a < 0).any() or (np.diff(np.sort(a, axis=1)) == 0).any() for a in (plan, points))):
        raise ValueError("invalid panel")
    d = masks[:, 1:].astype(np.int8) - masks[:, :1].astype(np.int8)
    changed = np.any(d != 0, axis=(2, 3)).all(1)
    add = matched & changed & (d >= 0).all((1, 2, 3))
    remove = matched & changed & (d <= 0).all((1, 2, 3))
    i = np.arange(n)
    lo, hi = parent[:, :, 0].argmax(1), parent[:, :, 1].argmin(1)
    lower = targets[:, 0] - parent[i, lo, 0].astype(float)
    upper = parent[i, hi, 1].astype(float) - targets[:, 0]
    has_lo = (plan[i, lo, None] == points).any(1)
    has_hi = (plan[i, hi, None] == points).any(1)
    lower_first, upper_first = (lower <= upper) & has_lo, (upper <= lower) & has_hi
    return dict(skip=(add & upper_first) | (remove & lower_first),
                reverse=(add & lower_first) | (remove & upper_first),
                add=add, remove=remove, lower=lower, upper=upper)


def simulate(data, first, skip, stages, observe):
    usable = data["matched"] & ~skip

    def fetch(i, j, k):
        if not usable[i].all():
            raise ValueError("queried a skipped child")
        return observe(i, j, k)

    return measure(dict(data, matched=usable), first, stages, fetch)


def diagnostics(data, valid, enabled, values, shifts):
    t = data["targets"][:, :, None]
    margins = np.minimum(t-values[..., 0].astype(float), values[..., 1].astype(float)-t)
    bound = np.minimum(data["lower"], data["upper"])
    i = np.arange(len(t))
    first = margins[i, :, data["first"][:, 0]]
    eligible = valid[:, None] & enabled
    first_drop = bound[:, None] - first
    final_drop = bound[:, None] - margins.min(2)
    def assess(drop):
        return dict(minimum=float(drop[eligible].min()) if eligible.any() else None,
                    negative=int(((drop < 0) & eligible).sum()),
                    flips=[int(((drop < eps) & eligible).any(1).sum()) for eps in shifts])
    return dict(eligible=int(eligible.sum()), first=assess(first_drop), full=assess(final_drop))


def physical(data, z, enabled, original, proposed):
    for label in ("matched", "noise"):
        np.testing.assert_array_equal(z[label], data[label])
    mask = data["skip"]
    ok = z["converged"].all(1)
    m = z["margin"]
    e = z["error"]
    rows = np.arange(len(m))
    potential = mask[:, None] & ok[:, None] & enabled
    gain = m[:, 1:] - m[:, :1]
    excess = gain - (e[:, 1:]+e[:, :1])
    st = z["status"]
    def stats(choice):
        status = st[rows, choice]
        return dict(hits=int((status == "hit").sum()), unresolved=int((status == "unresolved").sum()),
                    repairs=int(((st[:, 0] == "miss") & (status == "hit")).sum()),
                    regret=float((m.max(1)-m[rows, choice])[ok].mean()))
    return dict(complete=int(ok.sum()), skip_complete=int((mask & ok).sum()),
                positive=np.flatnonzero((potential & (gain > 0)).any(1)).tolist(),
                separated=np.flatnonzero((potential & (excess > 0)).any(1)).tolist(),
                repairable=np.flatnonzero(mask & (st[:, 0] == "miss") &
                                          ((st[:, 1:] == "hit") & enabled).any(1)).tolist(),
                original=stats(original), proposed=stats(proposed))


def prepare(root, name, cfg, locked, checked):
    file = name+"_decisions.npz"
    path = checked(root/file, locked[file])
    with np.load(path) as f:
        data = {k:f[k] for k in ("plan", "points", "parent", "targets", "matched", "noise", "clean")}
    masks = np.load(checked(root/(name+"_masks.npy"), cfg["mask_hash"][name]))
    data.update(gate(masks, **{k:data[k] for k in ("plan", "parent", "points", "targets", "matched")}))
    data["first"] = orders(data["plan"], data["parent"], data["targets"], data["points"], data["add"])["direction"]
    return data


def evaluate(cfg, data, saved):
    n = len(data["parent"])
    empty = np.zeros(n, bool)
    methods = {"full": (empty, [8]), "direction": (empty, [1, 8]), "skip_full": (data["skip"], [8]),
               "skip_direction": (data["skip"], [1, 8]), "reverse": (data["reverse"], [1, 8])}
    y = saved["values"]
    def observe(i, j, k):
        return y[i[:, None], j[:, None], k]
    records, trace, costs, rounds = {}, {}, {}, {}
    for key, (skip, stages) in methods.items():
        action, counts, steps = simulate(data, data["first"], skip, stages, observe)
        if key in ("full", "direction"):
            np.testing.assert_array_equal(counts, saved["counts/"+key])
            np.testing.assert_array_equal(action, saved["original"])
        costs[key], rounds[key] = 52+counts.sum(1), steps
        trace["action/"+key], trace["counts/"+key] = action, counts
        records[key] = dict(points=int(costs[key].sum()), rounds=int(steps.sum()),
                            changed=np.flatnonzero(action != saved["original"]).tolist())
    for key, record in records.items():
        for label, source in (("cost", costs), ("rounds_diff", rounds)):
            record[label] = noise_contrast(source[key]-source[cfg["control"]], data["noise"],
                                           ~empty, **cfg["bootstrap"])
    main = records[cfg["primary"]]
    enabled = trace["counts/full"] > 0
    detail = diagnostics(data, data["skip"], enabled, y, cfg["adverse_shift"])
    return trace, dict(n=n, skip=int(data["skip"].sum()), skip_add=int((data["skip"] & data["add"]).sum()),
                       skip_remove=int((data["skip"] & data["remove"]).sum()),
                       methods=records, diagnostics=detail,
                       passed=not main["changed"] and main["cost"]["interval"][1] < 0)


def run(out):
    start = perf_counter()
    hashes = {}
    def checked(path, want=None):
        value = digest(path)
        if want is not None and value != want:
            raise ValueError(f"changed: {path}")
        hashes[path.as_posix()] = value
        return path
    cfg = yaml.safe_load(checked(out/"config.resolved.yaml").read_text())
    for file in ("parent_skip", "first_child_point", "child_stopping", "screen_decisions", "generated_spectra"):
        checked(Path(__file__).with_name(file+".py"))
    root = Path(cfg["source"])
    locked = {}
    for filename, h in cfg["locks"].items():
        locked.update(read(checked(root/filename, h)))
    panels = {key:prepare(root, key, cfg, locked, checked) for key in cfg["panels"]}
    def save(key, tag, data):
        file = out/f"{key}_{tag}.npz"
        with file.open("xb") as stream:
            np.savez_compressed(stream, **data)
        return file.name, digest(file)
    write(out/"plans.json", dict(save(key, "gate", d) for key,d in panels.items()))
    stats, actions, trace = {}, {}, {}
    for key, data in panels.items():
        with np.load(root/(key+"_decisions.npz")) as saved:
            trace[key], stats[key] = evaluate(cfg, data, saved)
        name, h = save(key, "actions", trace[key])
        actions[name] = h
    write(out/"actions.json", actions)
    for key, file in cfg["reference"].items():
        with np.load(checked(Path(file), locked[file])) as ref:
            r = trace[key]
            stats[key]["physical"] = physical(panels[key], ref, r["counts/full"] > 0,
                                               r["action/full"], r["action/skip_direction"])
    for path, h in list(hashes.items()):
        checked(Path(path), h)
    write(out/"inputs.json", hashes)
    write(out/"metrics.json", stats)
    write(out/"results.json", dict(seconds=perf_counter()-start, metrics=digest(out/"metrics.json"),
                                   solver_calls=0, passed={k:v["passed"] for k,v in stats.items()}))
    print("PASS: five panels checked")


if __name__ == "__main__":
    run(Path(sys.argv[1]))

"""Measure both edits only at frozen high- and low-edge candidates of the parent."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .online_parent import read, write
from .query_budget import paired
from .selective_queries import evaluate
from .spectral_replay import digest


def positions(values, count):
    if (values.ndim != 3 or values.shape[2] != 2 or not 0 < count <= values.shape[1]
            or not np.isfinite(values).all()):
        raise ValueError("invalid parent sample or count")
    order = np.argsort(values.astype(float)*[-1., 1.], axis=1, kind="stable")
    choices = []
    for row in order:
        used = []
        for step in range(count):
            used.append(next(int(i) for i in row[:, step % 2] if i not in used))
        choices.append(used)
    return np.array(choices)


def margins(values, targets):
    if not np.isfinite(values).all():
        raise ValueError("missing observation")
    lo = values[..., 0].max(-1).astype(float)
    hi = values[..., 1].min(-1).astype(float)
    return np.minimum(targets-lo[..., None], hi[..., None]-targets)


def reorder(actions, observed):
    if observed.shape != (actions.shape[1], 3, actions.shape[2]):
        raise ValueError("inconsistent targets")
    best = observed[:, 1:].argmax(1)+1
    tied = observed[:, 1] == observed[:, 2]
    return np.where((actions == 0) | tied[None], actions, best[None])


def acquire(plan, values, omega, count):
    offsets = positions(values, count)
    points = np.take_along_axis(plan, offsets, axis=1)
    if any(len(set(row)) != count for row in points):
        raise ValueError("repeated point")
    obs = np.take_along_axis(omega, points[:, None, :, None], axis=2)
    np.testing.assert_array_equal(obs[:, 0],
                                  np.take_along_axis(values, offsets[..., None], axis=1))
    return points, obs


def decide(out, panel, cfg):
    z = np.load(Path(cfg["archive"])/(panel+".npz"))
    raw = np.load(cfg["panels"][panel])
    ids, targets = z["ids"], z["targets"]
    np.testing.assert_array_equal(targets, cfg["targets"])
    np.testing.assert_allclose(z["k"], raw["k"], rtol=0, atol=1e-7)
    values, plan = z["values/adaptive52"], z["plan/adaptive52"]
    omega = raw["omega"][ids]
    if plan.shape != (len(ids), cfg["parent_points"]):
        raise ValueError("wrong parent budget")
    np.testing.assert_array_equal(omega[np.arange(len(ids))[:, None], 0, plan], values)
    data = dict(ids=ids, targets=targets, parent=values, parent_plan=plan)
    models = [key[7:-11] for key in z if key.startswith("scores/") and key.endswith("/adaptive52")]
    for method in models:
        for n in (52, 68):
            data[f"{method}/parent{n}"] = z[f"scores/{method}/adaptive{n}"].argmax(2)
    for n in cfg["child_points"]:
        idx, obs = acquire(plan, values, omega, n)
        masked = np.full_like(omega, np.nan)
        np.put_along_axis(masked, idx[:, None, :, None], obs, axis=2)
        trial, measured = acquire(plan, values, masked, n)
        np.testing.assert_array_equal(trial, idx)
        np.testing.assert_array_equal(measured, obs)
        score = margins(obs, targets)
        data[f"indices{n}"], data[f"values{n}"] = idx, obs
        data[f"scores{n}"] = score
        data[f"direct{n}"] = score.argmax(1)[None]
        for method in models:
            action = data[method+"/parent52"]
            data[f"{method}/reorder{n}"] = reorder(action, score)
    np.savez_compressed(out/(panel+".npz"), **data)
    return models


def assess(out, panel, cfg, methods):
    z = np.load(Path(cfg["archive"])/(panel+".npz"))
    prev = read(Path(cfg["selection"])/"metrics.json")[panel]
    data = np.load(out/(panel+".npz"))
    valid, t = z["valid"], z["targets"]
    edges = z["edges"][valid]
    truth = np.minimum(t-edges[..., :1], edges[..., 1:]-t)
    boot = cfg["bootstrap"]
    samples = np.random.default_rng(boot["seed"]).integers(
        valid.sum(), size=(boot["draws"], valid.sum()))
    result = {}
    for model in methods:
        full = z[f"scores/{model}/known"].argmax(2)
        rows, loss, acts = {}, {}, {}
        for rule in ("parent52", "parent68", "reorder2", "reorder8", "direct2", "direct8"):
            a = (np.broadcast_to(data[rule], full.shape) if rule.startswith("direct")
                 else data[model+"/"+rule])
            row, delta = evaluate(a, full, truth, valid, z["error"])
            if rule.startswith("parent"):
                ref = prev[model][rule.replace("parent", "fixed")]
                for name in row:
                    np.testing.assert_allclose(row[name], ref[name], rtol=0, atol=1e-12)
            else:
                for base in ("parent52", "parent68"):
                    diff = delta-loss[base]
                    contrast = paired(diff, samples)
                    safe = all(np.all(np.asarray(row[key]) >= rows[base][key])
                               for key in ("retained", "repaired"))
                    contrast.update(eligible=bool(safe and contrast["passes"]),
                                    changed=int((a[:, valid] != acts[base][:, valid]).sum()),
                                    better=int((diff < 0).sum()), worse=int((diff > 0).sum()))
                    row["vs_"+base] = contrast
            rows[rule], loss[rule], acts[rule] = row, delta, a
        result[model] = rows
    return result


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    ref, prior = Path(cfg["archive"]), Path(cfg["selection"])
    files = [Path(__file__), Path(__file__).with_name("selective_queries.py"),
             out/"config.resolved.yaml", prior/"metrics.json", prior/"lock.json"]
    sources = {}
    for lock in cfg["locks"]+[str(prior/"lock.json")]:
        entries = read(Path(lock))
        sources.update(entries.get("hashes", entries))
    for name, file in cfg["panels"].items():
        for path in [Path(file), ref/(name+".npz")]:
            if digest(path) != sources[path.as_posix()]:
                raise ValueError(f"input changed: {path}")
            files.append(path)
    write(out/"lock.json", {str(f):digest(f) for f in files})
    models = {name:decide(out, name, cfg) for name in cfg["panels"]}
    locked = {name:digest(out/(name+".npz")) for name in models}
    write(out/"decisions.json", locked)
    report = {}
    for name, methods in models.items():
        if digest(out/(name+".npz")) != locked[name]:
            raise ValueError("changed decisions")
        report[name] = assess(out, name, cfg, methods)
    write(out/"metrics.json", report)
    main = cfg["primary"]
    primary = report[main["panel"]][main["method"]][main["rule"]]["vs_"+main["control"]]
    write(out/"results.json", primary)
    with (out/"history.csv").open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["panel", "model", "rule", "regret", "repaired", "retained"])
        for panel, tables in report.items():
            for method, rows in tables.items():
                for rule, row in rows.items():
                    writer.writerow([panel, method, rule, row["regret"], row["repaired"], row["retained"]])
    write(out/"run.meta.json", dict(seconds=perf_counter()-start, numpy=np.__version__,
                                    python=sys.executable, source="archived B8, no new solve"))
    print(primary, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

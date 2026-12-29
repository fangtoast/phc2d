"""Replay a shared two-target stopping decision at 52 parent queries."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .query_budget import paired
from .seed_mixture import measure
from .spectral_replay import digest


def gates(early, now, values, threshold):
    """One decision per ensemble and parent. No validation labels or later scores."""
    if (now.ndim != 4 or now.shape != early.shape or now.shape[2:] != (3, 2)
            or values.shape != (now.shape[1], 52, 2) or threshold < 0
            or not all(np.isfinite(x).all() for x in (now, early, values, threshold))):
        raise ValueError("invalid scores, prefix or threshold")
    ordered = np.sort(now.astype(float), axis=2)
    close = ((ordered[:, :, -1]-ordered[:, :, -2]) <= threshold).any(2)
    flip = (early.argmax(2) != now.argmax(2)).any(2)
    transformed = values.astype(float) * [1, -1]
    moved = (transformed.max(1)-transformed[:, :44].max(1) > threshold).any(1)
    return dict(close=close, flip=flip, edge=np.broadcast_to(moved, close.shape))


def matched_expectation(low, high, gate):
    """Exact expected loss at the same count, sampling uniformly without replacement."""
    if low.shape != high.shape or gate.ndim != 2 or low.shape[0] != len(gate):
        raise ValueError("invalid paired losses")
    return low + gate.mean(1)[:, None, None]*(high-low)


def evaluate(actions, full, truth, valid, error):
    selected = actions[:, valid]
    if error is None:
        gains = np.take_along_axis(truth[None], selected[:, :, None], axis=2)[:, :, 0]
        loss = truth.max(1)[None]-gains
        row = dict(regret=float(loss.mean()))
    else:
        row, loss = measure(selected, truth, error[valid])
    row.update(mismatches=int((selected != full[:, valid]).sum()), decisions=int(selected.size))
    return row, loss


def panel(z, cfg, old, output):
    valid, e, t = z["valid"], z["edges"], z["targets"]
    truth = np.minimum(t-e[valid, :, :1], e[valid, :, 1:]-t)
    error = z["error"] if "error" in z else None
    boot = cfg["bootstrap"]
    samples = np.random.default_rng(boot["seed"]).integers(
        valid.sum(), size=(boot["draws"], valid.sum()))
    keys = ["mirror44", "adaptive52", "adaptive60", "adaptive68"]
    for n, name in zip((44, 52, 60), keys):
        for kind in ("plan/", "values/"):
            np.testing.assert_array_equal(z[kind+name], z[kind+"adaptive68"][:, :n])
    result = {}
    for key in sorted(k for k in z if k.startswith("scores/") and k.endswith("/adaptive52")):
        method = key[7:].rsplit("/", 1)[0]
        base = "scores/"+method+"/"
        switches = gates(z[base+"mirror44"], z[key], z["values/adaptive52"], cfg["threshold"])
        score = {n: z[base+"adaptive"+str(n)] for n in (52, 60, 68)}
        if not all(np.isfinite(v).all() for v in [*score.values(), z[base+"known"]]):
            raise ValueError("missing scores")
        full = z[base+"known"].argmax(2)
        acts = {n: v.argmax(2) for n, v in score.items()}
        methods, losses = {}, {}
        for n, a in acts.items():
            row, loss = evaluate(a, full, truth, valid, error)
            ref = old[method+"/adaptive"+str(n)]
            for k, v in row.items():
                np.testing.assert_allclose(v, ref[k], atol=1e-12, rtol=0)
            methods["fixed"+str(n)], losses[n] = row, loss
        for rule, gate in switches.items():
            tag = method+"/"+rule
            a = np.where(gate[..., None], acts[68], acts[52])
            row, loss = evaluate(a, full, truth, valid, error)
            random = matched_expectation(losses[52], losses[68], gate)
            row.update(count=gate.sum(1).tolist(), total=int(gate.size),
                       queries=float(52+16*gate.mean()), changed=int(
                           (a[:, valid] != acts[52][:, valid]).sum()),
                       random_regret=float(random.mean()),
                       vs_random=paired(loss-random, samples),
                       vs_fixed52=paired(loss-losses[52], samples))
            if error is not None:
                control = methods["fixed52"]
                safe = all(np.all(np.asarray(row[k]) >= control[k]) for k in ("retained", "repaired"))
                row["eligible"] = bool(safe and row["vs_fixed52"]["passes"])
            methods[rule] = row
            output["gate/"+tag] = gate
            output["actions/"+tag] = a
        net = (losses[52]-losses[68]).mean(2)
        methods["oracle"] = dict(regret=float(np.minimum(
            losses[52].mean(2), losses[68].mean(2)).mean()),
            beneficial=int((net > 0).sum()), harmful=int((net < 0).sum()),
            unchanged=int((net == 0).sum()))
        result[method] = methods
    return result


def read(path):
    return json.loads(path.read_text())


def write(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, indent=2, allow_nan=False)


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    archive, timing = Path(cfg["archive"]), Path(cfg["timing"])
    for lock in [archive/"lock.json", timing/"lock.json", timing/"measurement.lock.json"]:
        for filename, sha in read(lock).items():
            if digest(Path(filename)) != sha:
                raise ValueError(f"changed source {filename}")
    files = [Path(__file__), out/"config.resolved.yaml", archive/"metrics.json",
             archive/"lock.json", timing/"measurement.lock.json", timing/"metrics.json",
             timing/"scores.npz", timing/"config.resolved.yaml"]
    files.extend(archive/(k+".npz") for k in cfg["panels"])
    write(out/"lock.json", {str(f): digest(f) for f in files})
    old, report = read(archive/"metrics.json"), {}
    for name in cfg["panels"]:
        with np.load(archive/(name+".npz")) as z:
            arrays = {k: z[k] for k in z if k in ("ids", "targets", "valid", "edges", "error")
                      or k.endswith(("/known", "/mirror44", "/adaptive52", "/adaptive60", "/adaptive68"))}
        output = dict(ids=arrays["ids"], valid=arrays["valid"])
        methods = panel(arrays, cfg, old[name]["methods"], output)
        report[name] = methods
        np.savez_compressed(out/(name+".npz"), **output)
        if name == "102_B8":
            ids = yaml.safe_load((timing/"config.resolved.yaml").read_text())["ids"]
            with np.load(timing/"scores.npz") as live:
                measured = {}
                for method in methods:
                    v = live[method+"/adaptive52"].mean(0)[None]
                    # Only the close rule can be evaluated from the 52-point scores alone.
                    close = ((np.diff(np.sort(v.astype(float), axis=2), axis=2)[:, :, -1])
                              <= cfg["threshold"]).any(2)
                    measured[method] = dict(live=close[0].tolist(),
                        archive=output["gate/"+method+"/close"][0, ids].tolist())
                write(out/"online_check.json", measured)
    main = cfg["primary"]
    selected = report[main["panel"]][main["method"]][main["arm"]]
    write(out/"metrics.json", report)
    write(out/"results.json", selected)
    with (out/"history.csv").open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["panel", "model", "rule", "queries", "regret", "random_regret",
                         "different", "decisions"])
        for name, models in report.items():
            for model, rows in models.items():
                for rule in ("close", "flip", "edge"):
                    r = rows[rule]
                    writer.writerow([name, model, rule, r["queries"], r["regret"],
                                     r["random_regret"], r["mismatches"], r["decisions"]])
    write(out/"run.meta.json", dict(seconds=perf_counter()-start, numpy=np.__version__,
                                    panels=list(report), python=sys.executable))
    print("primary", selected, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

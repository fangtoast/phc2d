"""Compare parent-only versus incumbent-based stopping on fixed single-target edit panels."""

import csv
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .edit_direction import digest, verify
from .generated_spectra import noise_contrast
from .online_parent import read, write
from .pooled_bounds import acquire


def margin(y, t):
    return min(t - float(y[:, 0].max()), float(y[:, 1].min()) - t)


def race(parent, anchors, t, enabled, rule, observe):
    """Only completed structures can win. A smaller action index wins a tie."""
    if (
        parent.shape != (52, 2)
        or anchors.shape != (8, 2)
        or enabled.shape != (2,)
        or enabled.dtype.kind != "b"
        or not np.isfinite(parent).all()
        or not np.isfinite(anchors).all()
        or not np.isfinite(t)
        or rule not in ("best", "single", "parent_stop")
    ):
        raise ValueError("invalid request")
    incumbent = (margin(parent, t), 0)
    arms = (np.flatnonzero(enabled) + 1).tolist()
    trace = []

    def finish(first):
        return dict(
            action=-incumbent[1],
            value=incumbent[0],
            capped=first,
            trace=trace,
            points=52 + sum(len(a) * len(p) for a, p in trace),
        )

    if not arms:
        return finish(0)
    lo, hi = int(anchors[:, 0].argmax()), int(anchors[:, 1].argmin())
    lower, upper = float(anchors[lo, 0]), float(anchors[hi, 1])
    if lower != parent[:, 0].max() or upper != parent[:, 1].min():
        raise ValueError("parent extrema missing")
    if rule == "single":
        initial = [lo if t - lower <= upper - t else hi]
    else:
        initial = [lo, hi if hi != lo else int(lo == 0)]
    rest = sorted(set(range(8)) - set(initial))

    def batch(active, points):
        trace.append([active, points])
        y = observe(active, points)
        if y.shape != (len(active), len(points), 2) or not np.isfinite(y).all():
            raise ValueError("incomplete batch")
        return {a: margin(v, t) for a, v in zip(active, y, strict=True)}

    bounds = batch(arms, initial)
    first = 0
    while True:
        live = [a for a in bounds if (bounds[a], -a) > incumbent]
        if not live:
            return finish(first)
        chosen = live if rule == "parent_stop" else [max(live, key=lambda a: (bounds[a], -a))]
        for a, v in batch(chosen, rest).items():
            incumbent = max(incumbent, (min(bounds.pop(a), v), -a))
        if len(trace) == 2:
            first = -incumbent[1]


def replay(parent, anchors, t, enabled, y, rule):
    hidden = np.full_like(y, np.nan)

    def take(arms, pts):
        idx = np.ix_(np.asarray(arms) - 1, pts)
        if np.isfinite(hidden[idx]).any():
            raise ValueError("duplicate probe")
        hidden[idx] = y[idx]
        return hidden[idx]

    args = parent, anchors, t, enabled, rule
    result = race(*args, take)
    if result != race(*args, lambda a, p: hidden[np.ix_(np.asarray(a) - 1, p)]):
        raise ValueError("inconsistent masked replay")
    if enabled.all() and rule != "single":
        ref = acquire(parent, anchors, [t], False, 2, rule, lambda a, p: y[np.ix_(a - 1, p)])
        if (
            ref["action"] != [result["action"]]
            or ref["value"] != [result["value"]]
            or ref["points"] != result["points"]
            or [list(b) for b in ref["trace"]] != result["trace"]
        ):
            raise ValueError("149 disagreement")
    return result


def load_panel(key, source, frozen, locks):
    def load(name):
        (f,) = [f for f in frozen["inputs"] if f.endswith("/" + name + ".npz")]
        locks[f] = frozen["inputs"][f]
        verify({f: locks[f]})
        return dict(np.load(f))

    seed = key.isdigit()
    data = load(key + "_decisions" if seed else key)
    if seed:
        gate = load(key + "_gate")
        for name in ("matched", "noise", "clean", "plan", "points", "parent", "targets"):
            np.testing.assert_array_equal(data[name], gate[name])
        data["skip"] = gate["skip"]
    path = source / (key + ".npz")
    locks[str(path)] = frozen["files"][path.name]
    verify({str(path): locks[str(path)]})
    with np.load(path) as z:
        np.testing.assert_array_equal(data["noise"], z["noise"])
        data["enabled"] = z["enabled"]
        data["expected"] = z["direct"]
    n = 256 if seed else 32 if key.startswith("126") else 64
    if (
        len(data["parent"]) != n
        or data["values"].shape != (n, 2, 8, 2)
        or not np.all(np.unique(data["noise"], return_counts=True)[1] == 4)
    ):
        raise ValueError("unexpected panel")
    return {
        k: data[k]
        for k in (
            "parent",
            "values",
            "targets",
            "enabled",
            "expected",
            "noise",
            "matched",
            "skip",
            "clean",
            "points",
            "plan",
        )
    }


def evaluate(key, x, boot):
    rows, logs = [], []
    for i, parent in enumerate(x["parent"]):
        t = float(x["targets"][i, 0])
        enabled = x["enabled"][i]
        expected = x["matched"][i] and not x["skip"][i]
        protect = x["clean"][i, 0] and margin(parent, t) > 0
        np.testing.assert_array_equal(enabled, expected & (x["clean"][i, 1:] | (not protect)))
        plan = list(x["plan"][i])
        pts = x["points"][i]
        if len(set(plan)) != 52 or len(set(pts)) != 8 or not set(pts) <= set(plan):
            raise ValueError("changed locations")
        anchors = parent[[plan.index(j) for j in pts]]
        y = x["values"][i]
        rules = {
            k: replay(parent, anchors, t, enabled, y, k) for k in ("parent_stop", "best", "single")
        }
        arms = np.flatnonzero(enabled)
        winner = max([(margin(parent, t), 0)] + [(margin(y[a], t), -int(a + 1)) for a in arms])
        action = -winner[1]
        if action != x["expected"][i] or any(
            (r["value"], -r["action"]) != winner for r in rules.values()
        ):
            raise ValueError("full decision changed")
        # The winner is fully measured. One worst-location witness suffices per loser.
        lower = 52 + len(arms) + 7 * int(action != 0)
        row = dict(
            panel=key,
            index=i,
            noise=int(x["noise"][i]),
            target=t,
            enabled=len(arms),
            action=action,
            margin=winner[0],
            full=52 + 8 * len(arms),
            lower=lower,
        )
        for k, r in rules.items():
            if not lower <= r["points"] <= row["full"]:
                raise ValueError("invalid certificate cost")
            row[k] = r["points"]
            row[k + "_rounds"] = len(r["trace"])
            row[k + "_capped"] = r["capped"]
        rows.append(row)
        logs.append(rules)

    def field(k):
        return np.array([r[k] for r in rows])

    summary = dict(
        n=len(rows),
        enabled=int((field("enabled") > 0).sum()),
        both=int((field("enabled") == 2).sum()),
        full=int(field("full").sum()),
        lower=int(field("lower").sum()),
    )
    for k in ("best", "single", "parent_stop"):
        delta = field(k) - field("parent_stop")
        s = noise_contrast(delta, x["noise"], np.ones(len(rows), bool), **boot)
        summary[k] = dict(
            points=int(field(k).sum()),
            rounds=int(field(k + "_rounds").sum()),
            third=np.flatnonzero(field(k + "_rounds") == 3).tolist(),
            capped_changes=np.flatnonzero(field(k + "_capped") != field("action")).tolist(),
            less=int((delta < 0).sum()),
            more=int((delta > 0).sum()),
            contrast=s,
        )
    summary["passed"] = summary["best"]["contrast"]["interval"][1] < 0
    return summary, rows, logs


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_bytes())
    source = Path(cfg["source"])
    locks = dict(cfg["locks"])
    for f in (Path(__file__), out / "config.resolved.yaml"):
        locks[f.resolve().relative_to(Path.cwd()).as_posix()] = digest(f)
    verify(locks)
    frozen = read(source / "freeze.json")
    if {k + ".npz" for k in cfg["panels"]} != set(frozen["files"]) or (
        cfg["primary"],
        cfg["control"],
    ) != ("best", "parent_stop"):
        raise ValueError("unknown comparison")
    inputs = {k: load_panel(k, source, frozen, locks) for k in cfg["panels"]}
    write(out / "lock.json", locks)
    metrics, traces = {}, {}
    history = []
    for key, x in inputs.items():
        metrics[key], rows, traces[key] = evaluate(key, x, cfg["bootstrap"])
        history.extend(rows)
        with (out / (key + ".npz")).open("xb") as f:
            np.savez_compressed(f, **x)
        print(key, metrics[key]["best"])
    if len(history) != 960 or perf_counter() - start > 60 * cfg["budget"]["local_minutes"]:
        raise ValueError("incomplete or over budget")
    verify(locks)
    with (out / "history.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(history[0]))
        w.writeheader()
        w.writerows(history)
    write(out / "metrics.json", metrics)
    write(out / "traces.json", traces)
    write(
        out / "run.meta.json",
        dict(seconds=perf_counter() - start, mpb_calls=0, requests=len(history)),
    )
    names = [
        "history.csv",
        "metrics.json",
        "run.meta.json",
        "traces.json",
        "lock.json",
        *frozen["files"],
    ]
    write(
        out / "results.json",
        dict(
            experiment_id=cfg["experiment_id"],
            sparse_replay=metrics,
            passed=all(v["passed"] for v in metrics.values()),
            hashes={n: digest(out / n) for n in names},
        ),
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))

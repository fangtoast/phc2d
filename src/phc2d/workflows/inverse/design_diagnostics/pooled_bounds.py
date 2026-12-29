"""Replay two-target editing with bounds from measured child points only."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml


RULES = ("all_four", "directed", "parent_stop", "best", "directed_best")


def acquire(parent, anchors, targets, add, count, rule, observe):
    """Return winning actions and a trace. Internal column zero is the complete parent."""
    targets = np.asarray(targets, float)
    if (
        rule not in RULES
        or count not in (2, 4)
        or parent.shape != (52, 2)
        or anchors.shape != (8, 2)
        or targets.shape not in ((1,), (2,))
        or not all(np.isfinite(v).all() for v in (targets, parent, anchors))
    ):
        raise ValueError("invalid request")
    lo, hi = parent[:, 0].max(), parent[:, 1].min()
    first = int(anchors[:, 0].argmax())
    second = int(anchors[:, 1].argmin())
    if anchors[first, 0] != lo or anchors[second, 1] != hi:
        raise ValueError("missing limiting anchor")
    if first == second:
        second = int(first == 0)
    index = np.arange(count + 1)
    allowed = np.ones((len(targets), count + 1), bool)
    if rule.startswith("directed") and count == 4:
        original = (targets - lo <= hi - targets) == add
        allowed[:, 1:] = original[:, None] == (index[1:] <= 2)
    bound = np.full(allowed.shape, np.inf)
    bound[:, 0] = np.minimum(targets - lo, hi - targets)
    complete = index == 0
    trace = []

    def measure(arms, points):
        trace.append((arms.tolist(), points.tolist()))
        data = np.asarray(observe(arms, points), float)
        if data.shape != (len(arms), len(points), 2) or not np.isfinite(data).all():
            raise ValueError("missing measurement")
        now = np.minimum(
            targets[:, None] - data[:, :, 0].max(1), data[:, :, 1].min(1) - targets[:, None]
        )
        bound[:, arms] = np.minimum(bound[:, arms], now)

    arms = np.flatnonzero(allowed.any(0) & ~complete)
    initial = np.arange(8) if rule in ("all_four", "directed") else np.array([first, second])
    rest = np.setdiff1d(np.arange(8), initial)
    measure(arms, initial)
    if not len(rest):
        complete[arms] = True
    while True:
        winner = np.where(allowed & complete, bound, -np.inf).argmax(1)
        value = bound[np.arange(len(targets)), winner]
        # A tied lower-numbered challenger can still displace the incumbent.
        beats = (bound > value[:, None]) | ((bound == value[:, None]) & (index < winner[:, None]))
        live = allowed & ~complete & beats
        if not live.any():
            return dict(
                action=winner.tolist(),
                value=value.tolist(),
                trace=trace,
                points=52 + sum(len(a) * len(p) for a, p in trace),
            )
        if rule == "parent_stop":
            take = np.flatnonzero(live.any(0))
        else:
            priority = np.where(live, bound, -np.inf)
            take = np.unique(priority[live.any(1)].argmax(1))
        measure(take, rest)
        complete[take] = True


def replay(parent, anchors, targets, add, children, rule):
    """Replay again with all unrequested observations masked."""
    seen = np.zeros(children.shape[:2], bool)

    def observe(arms, points):
        key = np.ix_(arms - 1, points)
        if seen[key].any():
            raise ValueError("repeated observation")
        seen[key] = True
        return children[key]

    args = parent, anchors, targets, add, len(children), rule
    result = acquire(*args, observe)
    masked = np.where(seen[..., None], children, np.nan)
    rerun = acquire(*args, lambda a, p: masked[np.ix_(a - 1, p)])
    if result != rerun or result["points"] != 52 + seen.sum():
        raise ValueError("masked replay or bill changed")
    return result


def records(panel, root, targets):
    dev = panel == "143"
    with np.load(root / ("observations.npz" if dev else "transfer.npz")) as x:
        source = {
            k: x[k]
            for k in (
                "ids",
                "plan",
                "points",
                "parent",
                "targets",
                "add",
                "original",
                "children" if dev else "reverse",
            )
        }
    ids = source["ids"] if dev else np.arange(32)
    if len(np.unique(ids)) != len(ids) or len(ids) != (46 if dev else 32):
        raise ValueError("family count")
    if not dev:
        np.testing.assert_array_equal(source["ids"], np.delete(ids, [2, 11, 18]))
    with (root / "history.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 2 * len(ids):
        raise ValueError("request count")
    for i, family in enumerate(ids):
        frozen = rows[2 * i : 2 * i + 2]
        np.testing.assert_array_equal(source["targets"][i], targets)
        if any(
            (int(r["family"]), float(r["target"]), int(r["original_add"]))
            != (family, t, source["add"][i])
            for r, t in zip(frozen, targets, strict=True)
        ):
            raise ValueError("identity mismatch")
        plan, points, parent = (source[k][i] for k in ("plan", "points", "parent"))
        if len(set(plan)) != 52 or len(set(points)) != 8 or not set(points) <= set(plan):
            raise ValueError("invalid query locations")
        anchors = parent[[list(plan).index(p) for p in points]]
        child = source["original"][i]
        if dev:
            child = source["children"][i]
        elif i in source["ids"]:
            child = np.concatenate([child, source["reverse"][list(source["ids"]).index(i)]])
        yield int(family), parent, anchors, source["add"][i], child, frozen


def evaluate(panel, root, cfg):
    targets = cfg["targets"]
    rows, traces = [], {}
    for family, parent, anchors, add, child, frozen in records(panel, root, targets):
        row = dict(panel=panel, family=family, children=len(child))
        traces[family] = {}
        for rule in RULES:

            def call(t):
                return replay(parent, anchors, t, add, child, rule)

            both = call(targets)
            singles = [call([t]) for t in targets]
            control = "directed" if rule.startswith("directed") else "all_four"
            if both["action"] != [int(r[control]) for r in frozen]:
                raise ValueError("frozen action mismatch")
            for k in ("action", "value"):
                if both[k] != [s[k][0] for s in singles] or (
                    rule != control and both[k] != traces[family][control]["both"][k]
                ):
                    raise ValueError("pooled or bounded decision changed")
            traces[family][rule] = dict(both=both, singles=singles)
            row[rule] = both["points"]
            row[rule + "_separate"] = sum(s["points"] for s in singles)
            row[rule + "_rounds"] = len(both["trace"])
            row[rule + "_changed"] = sum(
                a != int(r["all_four"]) for a, r in zip(both["action"], frozen, strict=True)
            )
        rows.append(row)
    seed = cfg["bootstrap"]
    sample = np.random.default_rng(seed["seed"]).integers(0, len(rows), (seed["draws"], len(rows)))

    def array(k):
        return np.array([r[k] for r in rows])

    results = {}
    for rule in RULES:
        delta = array(rule) - array(cfg["control"])
        ci = np.quantile(delta[sample].mean(1), [0.025, 0.975])
        results[rule] = dict(
            points=int(array(rule).sum()),
            separate=int(array(rule + "_separate").sum()),
            changed=int(array(rule + "_changed").sum()),
            mean_delta=float(delta.mean()),
            interval=ci.tolist(),
            more=array("family")[delta > 0].tolist(),
            less=int((delta < 0).sum()),
            equal=int((delta == 0).sum()),
            rounds=np.bincount(array(rule + "_rounds"))[1:].tolist(),
        )
    main = results[cfg["primary"]]
    return (
        dict(
            families=len(rows),
            methods=results,
            passed=main["changed"] == 0 and main["interval"][1] < 0,
        ),
        rows,
        traces,
    )


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_bytes())

    def digest(path):
        return sha256(path.read_bytes()).hexdigest()

    for path, h in cfg["locks"].items():
        if digest(Path(path)) != h:
            raise ValueError("changed panel")
    if set(cfg["panels"]) != {"143", "145"} or (cfg["primary"], cfg["control"]) != (
        "best",
        "directed",
    ):
        raise ValueError("changed comparison")
    results, rows, traces = {}, [], {}
    for panel, root in cfg["panels"].items():
        results[panel], data, traces[panel] = evaluate(panel, Path(root), cfg)
        rows.extend(data)

    def save(name, v):
        with (out / name).open("x") as f:
            json.dump(v, f, indent=2, allow_nan=False)

    with (out / "history.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    save("traces.json", traces)
    save("metrics.json", results)
    save(
        "run.meta.json",
        dict(
            python=sys.version,
            numpy=np.__version__,
            elapsed=perf_counter() - start,
            source=digest(Path(__file__)),
            new_solver_points=0,
        ),
    )
    save(
        "results.json",
        dict(
            experiment_id=cfg["experiment_id"],
            sparse_replay=results,
            passed=all(d["passed"] for d in results.values()),
            hashes={
                n: digest(out / n)
                for n in (
                    "config.resolved.yaml",
                    "traces.json",
                    "history.csv",
                    "metrics.json",
                    "run.meta.json",
                )
            },
        ),
    )
    for k, r in results.items():
        print(k, r["methods"]["best"], r["passed"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))

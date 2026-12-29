"""Compare sampling two edits and sampling one more deeply, request by request."""
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .child_locations import choose
from .online_parent import read, write
from .single_edit import evaluate
from .spectral_replay import digest


def allocate(enabled, scores):
    n = len(enabled)
    if (enabled.shape != (n, 2) or enabled.dtype.kind != "b" or scores.shape != (3, n, 2)
            or not np.isfinite(scores).all()):
        raise ValueError("invalid edit availability or model predictions")
    pair = enabled.all(1)
    counts = {"both8": 8*enabled.astype(int)}
    for key, arm in (("thin16", np.zeros(n, int)), ("broad16", np.ones(n, int)),
                     ("model16", scores.mean(0).argmax(1))):
        c = counts["both8"].copy()
        c[pair] = 0
        c[pair, arm[pair]] = 16
        np.testing.assert_array_equal(c.sum(1), counts["both8"].sum(1))
        counts[key] = c
    return counts


def select(parent_margin, target, counts, points, fetch):
    n = len(target)
    if (points.shape != (n, 16) or counts.shape != (n, 2) or parent_margin.shape != (n,)
            or target.shape != (n,) or not np.isin(counts, [0, 8, 16]).all()
            or (counts.sum(1) > 16).any() or (points < 0).any()
            or (np.diff(np.sort(points, axis=1)) == 0).any() or not np.isfinite(target).all()
            or not np.isfinite(parent_margin).all()):
        raise ValueError("invalid plan")
    scores = np.full((n, 3), -np.inf)
    scores[:, 0] = parent_margin
    for k in (8, 16):
        i, j = np.where(counts == k)
        if not len(i):
            continue
        y = fetch(i[:, None], j[:, None]+1, points[i, :k])
        if y.shape != (len(i), k, 2) or not np.isfinite(y).all():
            raise ValueError("missing measurement")
        scores[i, j+1] = np.minimum(target[i]-y[:, :, 0].max(1).astype(float),
                                    y[:, :, 1].min(1).astype(float)-target[i])
    return scores.argmax(1)


def decompose(ref, counts, action):
    ok = ref["converged"].all(1)
    margin = ref["margin"][ok]
    available = np.column_stack([np.ones(len(margin), bool), counts[ok] > 0])
    row = np.arange(len(margin))
    if not available[row, action[ok]].all():
        raise ValueError("selected unmeasured edit")
    best = np.where(available, margin, -np.inf).max(1)
    return dict(omission=float((margin.max(1)-best).mean()),
                selection=float((best-margin[row, action[ok]]).mean()))


def prepare(q, data, router):
    for key in ("plan", "parent", "matched"):
        np.testing.assert_array_equal(q[key], data[key])
    np.testing.assert_array_equal(q["points/spread"], data["points"])
    target = data["targets"][:, 0]
    np.testing.assert_array_equal(q["targets"][q["target"]], target)
    n = len(target)
    plan, parent = q["plan"], q["parent"]
    loc = choose(parent, q["k"][plan], np.zeros((1, n, 2, 52, 2)), "spread",
                 dict(parent=52, children=16, anchors=4))[0, :, 0]
    points = np.take_along_axis(plan, loc, axis=1)
    np.testing.assert_array_equal(points[:, :8], data["points"])
    v = np.minimum(target-parent[:, :, 0].max(1).astype(float),
                   parent[:, :, 1].min(1).astype(float)-target)
    clean = data["clean"]
    enabled = ((data["matched"] & ~data["skip"])[:, None] &
               (clean[:, 1:] | (~clean[:, 0] | (v <= 0))[:, None]))
    scores = np.take_along_axis(q[router][:, :, 1:], q["target"][None, :, None, None], axis=3)[..., 0]
    return points, v, scores, allocate(enabled, scores)


def run(out):
    start = perf_counter()
    locked = {}

    def check(f, expected=None):
        h = digest(f)
        if expected is not None and h != expected:
            raise ValueError(f"changed {f}")
        locked[f.as_posix()] = h
        return f

    def save(f, **arrays):
        with f.open("xb") as stream:
            np.savez_compressed(stream, **arrays)
        return digest(f)

    cfg = yaml.safe_load(check(out/"config.resolved.yaml").read_bytes())
    prior = Path(cfg["prior"])
    old = {k:read(check(prior/k, h)) for k, h in cfg["hashes"].items()}
    inputs = old["lock.json"]
    base = prior/"config.resolved.yaml"
    spec = yaml.safe_load(check(base, inputs[base.as_posix()]).read_bytes())
    for key in ("single_edit", "regret_sensitivity", "generated_spectra", "child_locations",
                "child_measurements", "band_sampling", "edit_coverage"):
        f = Path(__file__).with_name(key+".py")
        check(f, inputs.get(f.as_posix()))
    plans, decisions, data, actions, costs, metrics, parts = {}, {}, {}, {}, {}, {}, {}
    for seed in spec["seeds"]:
        path, h = cfg["plans"][seed]
        g = Path(spec["gate"])/f"{seed}_gate.npz"
        x = dict(np.load(check(g, inputs[g.as_posix()])))
        with np.load(check(Path(path), h)) as q:
            points, v, scores, counts = prepare(q, x, cfg["router"])
            x.update(points16=points, v=v, counts=counts, k=q["k"])
        data[seed] = x
        f = out/f"{seed}_plan.npz"
        plans[f.name] = save(f, points=points, scores=scores, **counts)
    write(out/"plans.json", plans)

    for seed, x in data.items():
        grid = Path(spec["reference"][seed])
        with np.load(check(grid, inputs[grid.as_posix()])) as z:
            np.testing.assert_array_equal(z["k"], x["k"])
            omega = z["omega"]
        np.testing.assert_array_equal(omega[np.arange(len(omega))[:, None], 0, x["plan"]], x["parent"])
        a, c = {}, {}
        for key, count in x["counts"].items():
            a[key] = select(x["v"], x["targets"][:, 0], count, x["points16"],
                            lambda i, j, p: omega[i, j, p])
            c[key] = 52+count.sum(1)
        path = prior/f"{seed}_choices.npz"
        with np.load(check(path, old["decisions.json"][path.name])) as baseline:
            np.testing.assert_array_equal(a["both8"], baseline["skip_both"])
            for cost in c.values():
                np.testing.assert_array_equal(cost, baseline["cost/skip_both"])
        f = out/f"{seed}_choices.npz"
        decisions[f.name] = save(f, **a, **{"cost/"+k:v for k, v in c.items()})
        actions[seed], costs[seed] = a, c
    write(out/"decisions.json", decisions)

    for seed, x in data.items():
        with np.load(spec["reference"][seed]) as z:
            ref = {k:z[k] for k in ("matched", "noise", "margin", "error", "status", "converged")}
        for key in ("matched", "noise"):
            np.testing.assert_array_equal(x[key], ref[key])
        metrics[seed] = evaluate(ref, x["clean"], actions[seed], costs[seed], cfg)
        parts[seed] = {}
        for key, act in actions[seed].items():
            p = decompose(ref, x["counts"][key], act)
            np.testing.assert_allclose(sum(p.values()), metrics[seed]["methods"][key]["regret"],
                                       rtol=0, atol=1e-12)
            parts[seed][key] = p
        print(seed, metrics[seed]["comparisons"][cfg["control"]])
    for name, h in list(locked.items()):
        check(Path(name), h)
    for name, h in {**plans, **decisions}.items():
        if digest(out/name) != h:
            raise ValueError(name)
    for name, content in (("lock", locked), ("metrics", metrics), ("parts", parts)):
        write(out/(name+".json"), content)
    hashes = {k:digest(out/(k+".json")) for k in ("lock", "plans", "decisions", "metrics", "parts")}
    write(out/"results.json", dict(scope=cfg["scope"], hashes=hashes,
                                   seconds=perf_counter()-start, solver_calls=0))


if __name__ == "__main__":
    run(Path(sys.argv[1]))

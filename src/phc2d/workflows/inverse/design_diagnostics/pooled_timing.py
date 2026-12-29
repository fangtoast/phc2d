"""Paired timing on the fixed 149 geometries. No archived samples reach the live policy."""

from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import os
import sys
from time import perf_counter, time

import numpy as np
import yaml

from .edit_direction import digest, verify
from .online_parent import read, solve_part, write
from .pooled_bounds import acquire, records


RULES = ("best", "directed")


def order(panels, seed):
    rng = np.random.default_rng(seed)
    roster = []
    for name, ids in panels.items():
        if not ids or len(ids) % 2 or len(set(ids)) != len(ids):
            raise ValueError("unbalanced panel")
        for j, i in enumerate(rng.permutation(ids)):
            roster.append(
                dict(panel=name, family=int(i), methods=list(RULES[:: 1 if j % 2 == 0 else -1]))
            )
    rng.shuffle(roster)
    return roster


def prepare(cfg):
    source = Path(cfg["replay"])
    verify(cfg["locks"])
    previous = yaml.safe_load((source / "config.resolved.yaml").read_bytes())
    verify(previous["locks"])
    grid = np.load(cfg["grid"])["k"]
    np.testing.assert_array_equal(
        grid, np.load(next(p for p in cfg["locks"] if p.endswith("/aligned_64.npz")))["k"]
    )
    traces = read(source / "traces.json")
    cases, panels = {}, {}
    for key, path in previous["panels"].items():
        root = Path(path)
        dev = key == "143"
        with np.load(root / ("observations.npz" if dev else "transfer.npz")) as z:
            x = {
                k: z[k]
                for k in (
                    "plan",
                    "points",
                    "ids",
                    *(("cells", "k") if dev else ("masks", "new_masks")),
                )
            }
        panels[key] = []
        for pos, (i, parent, _, add, child, frozen) in enumerate(
            records(key, root, previous["targets"])
        ):
            panels[key].append(i)
            if dev:
                cells = x["cells"][pos]
                np.testing.assert_array_equal(grid[x["points"][pos]], x["k"][pos])
            else:
                cells = x["masks"][pos]
                if i in x["ids"]:
                    cells = np.concatenate([cells, x["new_masks"][list(x["ids"]).index(i)]])
            pts = x["points"][pos]
            plan = x["plan"][pos]
            anchors = np.array([list(plan).index(p) for p in pts])
            if cells.shape != (1 + len(child), 64, 64) or not np.isin(cells, [0, 1]).all():
                raise ValueError("invalid cell set")
            reference = traces[key][str(i)]
            if reference["all_four"]["both"]["action"] != [int(r["all_four"]) for r in frozen]:
                raise ValueError("baseline changed")
            cases[key, i] = dict(
                cells=cells,
                k=grid[plan],
                anchors=anchors,
                add=bool(add),
                targets=previous["targets"],
                parent=parent,
                child=child,
                reference=reference,
            )
    roster = order(panels, cfg["order_seed"])
    limit = 4 + sum(52 + 16 * (len(v["cells"]) - 1) for v in cases.values())
    if limit != cfg["budget"]["max_points"] or len(roster) != 78:
        raise ValueError("count mismatch")
    return roster, cases, previous["locks"]


def dispatch(pool, cells, k, arms, points, solver):
    """Equal workers per mask and identical splitting for the two policies."""
    workers = solver["workers"]
    if (
        not len(arms)
        or workers % len(arms)
        or len(set(arms)) != len(arms)
        or len(points) < workers // len(arms)
        or len(set(points)) != len(points)
    ):
        raise ValueError("invalid round")
    jobs = [
        pool.submit(solve_part, cells[a], k[part], solver["resolution"])
        for a in arms
        for part in np.array_split(points, workers // len(arms))
    ]
    data = [job.result() for job in jobs]
    cpu = sum(r[1] for r in data)
    values = np.vstack([r[0] for r in data])
    if (
        values.shape != (len(arms) * len(points), 10)
        or not np.isfinite(values).all()
        or not np.isfinite(cpu)
        or cpu < 0
    ):
        raise ValueError("failed round")
    return values.reshape(len(arms), len(points), 10), float(cpu)


def timed(parent, anchors, targets, add, count, rule, solve):
    batches, results = [], {}
    tick = perf_counter()

    def observe(arms, points):
        start = perf_counter()
        bands, cpu = solve(arms, points)
        batches.append(dict(cpu=cpu, wall=perf_counter() - start))
        results[f"bands_{len(batches)}"] = bands
        return bands[..., 7:9].astype(np.float32)

    response = acquire(parent, parent[anchors], targets, add, count, rule, observe)
    response.update(wall=perf_counter() - tick, cpu=sum(b["cpu"] for b in batches), batches=batches)
    return response, results


def difference(measured, reference, tolerance):
    if measured.shape != reference.shape:
        raise ValueError("reference mismatch")
    d = float(np.abs(measured.astype(float) - reference).max())
    if not np.isfinite(d) or d > tolerance:
        raise ValueError(f"frequency mismatch {d}")
    return d


def validate(stats, raw, ref, expected, tol):
    checked = set()
    errors = []
    for j, (arms, points) in enumerate(stats["trace"], 1):
        pairs = {(a, p) for a in arms for p in points}
        if checked & pairs or len(pairs) != len(arms) * len(points):
            raise ValueError("duplicate query")
        checked.update(pairs)
        target = ref[np.ix_(np.array(arms) - 1, points)]
        errors.append(difference(raw[f"bands_{j}"][..., 7:9], target, tol))
    if len(checked) + 52 != stats["points"] or len(raw) != len(errors):
        raise ValueError("invalid cost")
    trace = [[a, p] for a, p in stats["trace"]]
    stats.update(max_difference=max(errors), trace_changed=trace != expected["trace"])


def summarize(rows, bootstrap):
    n = len(rows)
    if (
        not n
        or len({row["family"] for row in rows}) != n
        or any(sorted(row["methods"]) != sorted(RULES) for row in rows)
        or sum(row["methods"][0] == "best" for row in rows) * 2 != n
    ):
        raise ValueError("unpaired")
    take = np.random.default_rng(bootstrap["seed"]).integers(0, n, (bootstrap["draws"], n))
    result = {}
    for label, unit, shared in (
        ("wall", "wall", True),
        ("child_wall", "wall", False),
        ("cpu", "cpu", True),
        ("points", "points", False),
    ):
        a, b = (
            np.array([r[name][unit] + (r["parent"][unit] if shared else 0) for r in rows])
            for name in RULES
        )
        diff = a - b
        result[label] = dict(
            mean=float(diff.mean()),
            interval=np.quantile(diff[take].mean(1), [0.025, 0.975]).tolist(),
            best=float(a.sum()),
            directed=float(b.sum()),
            ratio=float(a.sum() / b.sum()),
            more=[r["family"] for r, d in zip(rows, diff, strict=True) if d > 0],
        )
    result["by_first"] = {
        name: float(
            np.mean(
                [r["best"]["wall"] - r["directed"]["wall"] for r in rows if r["methods"][0] == name]
            )
        )
        for name in RULES
    }
    result["rules"] = {
        name: dict(
            changed=[[r["family"], t] for r in rows for t in r[name]["changed"]],
            trace_changed=[r["family"] for r in rows if r[name]["trace_changed"]],
            rounds=[len(r[name]["trace"]) for r in rows],
        )
        for name in RULES
    }
    result["passed"] = result["wall"]["interval"][1] < 0 and not any(
        v["changed"] for v in result["rules"].values()
    )
    return result


def freeze(out, cfg):
    roster, _, locks = prepare(cfg)
    write(out / "roster.json", roster)
    paths = [Path(__file__), out / "roster.json", out / "config.resolved.yaml"]
    locks.update(cfg["locks"])
    locks.update({str(p.resolve().relative_to(Path.cwd())): digest(p) for p in paths})
    write(out / "lock.json", locks)
    print("PASS", len(roster), "families", digest(out / "lock.json"))


def run(out, cfg, expected):
    if digest(out / "lock.json") != expected:
        raise ValueError("wrong lock")
    locks = read(out / "lock.json")
    verify(locks)
    roster, cases, _ = prepare(cfg)
    if (
        roster != read(out / "roster.json")
        or (out / "STOP.json").exists()
        or (out / "PAUSE").exists()
        or any(out.glob("case_*"))
        or (out / "start.json").exists()
    ):
        raise ValueError("unavailable or already started")
    solver, budget = cfg["solver"], cfg["budget"]
    if solver["workers"] != 4 or solver["resolution"] != 128 or budget["local_minutes"] != 150:
        raise ValueError("settings changed")
    write(out / "start.json", dict(time=time(), pid=os.getpid(), lock=expected))
    tick = perf_counter()
    rows = []
    spent = 0

    def check():
        if (
            perf_counter() - tick > 60 * budget["local_minutes"]
            or (out / "PAUSE").exists()
            or (out / "STOP.json").exists()
            or digest(out / "lock.json") != expected
        ):
            raise ValueError("budget, pause or lock")

    def measure(case, arms, points):
        nonlocal spent
        check()
        spent += len(arms) * len(points)
        if spent > budget["max_points"]:
            raise ValueError("over budget")
        return dispatch(pool, case["cells"], case["k"], arms, points, solver)

    def save(path, data):
        with path.open("xb") as f:
            np.savez_compressed(f, **data)
        return digest(path)

    try:
        with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as pool:
            first = cases[roster[0]["panel"], roster[0]["family"]]
            w, cpu = measure(first, [0], np.arange(4))
            warm = dict(
                wall=perf_counter() - tick,
                cpu=cpu,
                points=4,
                error=difference(w[0, :, 7:9], first["parent"][:4], solver["tolerance"]),
                sha=save(out / "warm.npz", dict(bands=w)),
            )
            write(out / "warm.json", warm)
            for j, item in enumerate(roster):
                verify(locks)
                case = cases[item["panel"], item["family"]]
                base = out / f"case_{j}"
                base.mkdir()
                row = dict(item)
                start = perf_counter()
                bands, cpu = measure(case, [0], np.arange(52))
                parent = bands[0, :, 7:9].astype(np.float32)
                row["parent"] = dict(
                    wall=perf_counter() - start,
                    cpu=cpu,
                    points=52,
                    sha=save(base / "parent.npz", dict(bands=bands)),
                    error=difference(bands[0, :, 7:9], case["parent"], solver["tolerance"]),
                )
                write(base / "parent.json", row["parent"])

                def solve(arms, points):
                    return measure(case, arms, case["anchors"][points])

                for name in item["methods"]:
                    stats, raw = timed(
                        parent,
                        case["anchors"],
                        case["targets"],
                        case["add"],
                        len(case["cells"]) - 1,
                        name,
                        solve,
                    )
                    stats["sha"] = save(base / (name + ".npz"), raw)
                    ref = case["reference"]
                    validate(stats, raw, case["child"], ref[name]["both"], solver["tolerance"])
                    stats["changed"] = [
                        t
                        for t, a, b in zip(
                            case["targets"],
                            stats["action"],
                            ref["all_four"]["both"]["action"],
                            strict=True,
                        )
                        if a != b
                    ]
                    row[name] = stats
                    write(base / (name + ".json"), stats)
                rows.append(row)
                print(
                    "Verified",
                    j,
                    item["panel"],
                    item["family"],
                    spent,
                    round(perf_counter() - tick, 2),
                    flush=True,
                )
        check()
        verify(locks)
        if len(rows) != 78 or spent != 4 + sum(
            sum(r[k]["points"] for k in RULES) - 52 for r in rows
        ):
            raise ValueError("ledger mismatch")
        panels = {
            p: summarize([r for r in rows if r["panel"] == p], cfg["bootstrap"])
            for p in ("143", "145")
        }
        write(out / "history.json", rows)
        write(
            out / "run.meta.json",
            dict(points=spent, seconds=perf_counter() - tick, lock=expected, warm=warm),
        )
        write(
            out / "results.json",
            dict(
                experiment_id=cfg["experiment_id"],
                panels=panels,
                passed=all(v["passed"] for v in panels.values()),
                history=digest(out / "history.json"),
            ),
        )
        print("PASS acquisition", spent, "points")
    except BaseException as exc:
        if not (out / "STOP.json").exists():
            write(out / "STOP.json", dict(reason=repr(exc), points_started=spent, time=time()))
        raise


if __name__ == "__main__":
    if (
        not __debug__
        or sys.platform != "linux"
        or Path(sys.prefix).name != "meep_env"
        or any(
            os.environ.get(k) != "1"
            for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")
        )
    ):
        raise RuntimeError("use Ubuntu meep_env and single-threaded workers")
    root = Path(sys.argv[1])
    settings = yaml.safe_load((root / "config.resolved.yaml").read_bytes())
    if sys.argv[2] == "freeze":
        freeze(root, settings)
    elif sys.argv[2] == "run":
        run(root, settings, sys.argv[3])
    else:
        raise ValueError("unsupported phase")

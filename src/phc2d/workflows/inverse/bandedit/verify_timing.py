"""Read-only verification for EXP-INV-150. Does not import the acquisition code or any solver."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np


PIN = "05cf47cff90f098986e79e706b7051630fc63c5decd3fc9d0f0c41f9cd2bdeae"
RULES = ("best", "directed")


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read_spectrum(file, info):
    assert digest(file) == info["sha"]
    with np.load(file) as f:
        assert f.files == ["bands"]
        a = f["bands"]
    assert a.shape == (1, info["points"], 10) and np.isfinite(a).all()
    return a[0, :, 7:9]


def cases(root):
    """Resolve the four original inputs locally, checking them against the frozen run lock."""
    assert digest(root / "lock.json") == PIN
    pins = read(root / "lock.json")
    for name in ("roster.json", "observations.npz", "transfer.npz", "traces.json"):
        hashes = [v for k, v in pins.items() if Path(k).name == name]
        assert hashes == [digest(root / name)], name
    cfg = dict(
        experiment_id="EXP-INV-150",
        bootstrap=dict(seed=20261216, draws=10000),
        budget=dict(max_points=8956, local_minutes=150),
    )
    roster = read(root / "roster.json")
    traces = read(root / "traces.json")
    bank = {}
    for panel in ("143", "145"):
        dev = panel == "143"
        with np.load(root / ("observations.npz" if dev else "transfer.npz")) as source:
            ids = source["ids"] if dev else np.arange(32)
            plan, points, parents, add, targets = (
                source[k] for k in ("plan", "points", "parent", "add", "targets")
            )
            edits = source["children"] if dev else source["original"]
            if not dev:
                extras = dict(zip(source["ids"], source["reverse"], strict=True))
            for i, f in enumerate(ids):
                child = edits[i]
                if not dev and f in extras:
                    child = np.vstack([child, extras[f]])
                anchors = [list(plan[i]).index(k) for k in points[i]]
                assert len(set(anchors)) == 8 and list(targets[i]) == [0.76, 0.80]
                # Full eight-point reference, independent of the submitted traces.
                assert len(child) == (2 if not dev and f in (2, 11, 18) else 4)
                pool = [parents[i], *child]
                edges = [(float(y[:, 0].max()), float(y[:, 1].min())) for y in pool]
                ref = traces[panel][str(f)]["all_four"]["both"]
                for idx, t in enumerate((0.76, 0.8)):
                    score = [min(t - lo, hi - t) for lo, hi in edges]
                    assert score.index(max(score)) == ref["action"][idx]
                    assert max(score) == ref["value"][idx]
                bank[panel, int(f)] = (
                    parents[i],
                    anchors,
                    child,
                    bool(add[i]),
                    traces[panel][str(f)],
                )
    assert len(roster) == len(bank) == 78 and {(r["panel"], r["family"]) for r in roster} == set(
        bank
    )
    for panel, n in (("143", 46), ("145", 32)):
        q = [r for r in roster if r["panel"] == panel]
        assert len(q) == n and sum(r["methods"][0] == "best" for r in q) == n // 2
    assert all(sorted(r["methods"]) == list(RULES) for r in roster)
    return cfg, roster, bank


def match(values, ref):
    assert values.shape == ref.shape and np.isfinite(values).all()
    d = float(np.max(np.abs(values.astype(float) - ref)))
    assert d <= 0.000005
    return d


def cost(st):
    assert np.isfinite([st["wall"], st["cpu"]]).all() and st["wall"] > 0 and st["cpu"] >= 0


def verify_policy(rule, st, file, parent, anchors, children, add, ref):
    cost(st)
    assert digest(file) == st["sha"]
    assert len(st["trace"]) == len(st["batches"]) > 0
    for b in st["batches"]:
        cost(b)
    assert sum(b["wall"] for b in st["batches"]) <= st["wall"]
    assert sum(b["cpu"] for b in st["batches"]) == st["cpu"]
    parent = parent.astype(np.float32)
    y = parent[anchors]
    lo, hi = float(y[:, 0].max()), float(y[:, 1].min())
    assert lo == parent[:, 0].max() and hi == parent[:, 1].min()
    first = int(y[:, 0].argmax())
    second = int(y[:, 1].argmin())
    initial = [first, second if second != first else min(i for i in range(8) if i != first)]
    rest = sorted(set(range(8)) - set(initial))
    targets = [0.76, 0.80]
    n = len(children)
    seen = {i: {} for i in range(1, n + 1)}

    def permitted(t):
        if rule == "directed" and n == 4:
            return [1, 2] if (t - lo <= hi - t) == add else [3, 4]
        return list(seen)

    def rank(a, t):
        if not a:
            return (min(t - lo, hi - t), 0)
        return (min(min(t - x, z - t) for x, z in seen[a].values()), -a)

    def winners():
        return [
            max([rank(0, t)] + [rank(a, t) for a in permitted(t) if len(seen[a]) == 8])
            for t in targets
        ]

    def pending():
        chosen = set()
        for t, best in zip(targets, winners(), strict=True):
            can = [rank(a, t) for a in permitted(t) if len(seen[a]) < 8 and rank(a, t) > best]
            if can:
                chosen.add(-max(can)[1])
        return sorted(chosen)

    max_error = 0.0
    with np.load(file) as raw:
        assert len(raw.files) == len(st["trace"])
        for j, (arms, points) in enumerate(st["trace"]):
            if j == 0:
                assert arms == sorted(set(permitted(0.76) + permitted(0.8)))
                assert points == (list(range(8)) if rule == "directed" else initial)
            else:
                assert arms and arms == pending() and points == rest
            v = raw["bands_" + str(j + 1)]
            assert v.shape == (len(arms), len(points), 10) and np.isfinite(v).all()
            for a, vals in zip(arms, v[:, :, 7:9], strict=True):
                assert not set(seen[a]).intersection(points)
                max_error = max(max_error, match(vals, children[a - 1, points]))
                for k, pair in zip(points, vals, strict=True):
                    seen[a][k] = pair.astype(np.float32).tolist()
    assert not pending() and st["points"] == 52 + sum(map(len, seen.values()))
    assert st["max_difference"] == max_error
    assert st["action"] == [-a for v, a in winners()] and st["value"] == [v for v, a in winners()]
    assert st["trace_changed"] == (st["trace"] != ref[rule]["both"]["trace"])
    assert st["changed"] == [
        t
        for t, a, b in zip(targets, st["action"], ref["all_four"]["both"]["action"], strict=True)
        if a != b
    ]


def stats(rows, metrics, bootstrap):
    rng = np.random.default_rng(bootstrap["seed"])
    n = len(rows)
    draw = rng.choice(n, (bootstrap["draws"], n), replace=True)
    for key, unit in (
        ("wall", "wall"),
        ("child_wall", "wall"),
        ("cpu", "cpu"),
        ("points", "points"),
    ):
        m = metrics[key]
        both = np.asarray(
            [
                [r[k][unit] + (r["parent"][unit] if key in ("wall", "cpu") else 0) for k in RULES]
                for r in rows
            ]
        )
        diff = both[:, 0] - both[:, 1]
        sums = both.sum(0)
        np.testing.assert_allclose(
            [m["best"], m["directed"], m["ratio"], m["mean"]],
            [*sums, sums[0] / sums[1], diff.mean()],
            atol=1e-12,
            rtol=1e-12,
        )
        np.testing.assert_allclose(
            m["interval"], np.percentile(diff[draw].mean(1), [2.5, 97.5]), atol=1e-12, rtol=1e-12
        )
        assert m["more"] == [r["family"] for r, d in zip(rows, diff, strict=True) if d > 0]
    for name in RULES:
        m = metrics["rules"][name]
        assert m["rounds"] == [len(r[name]["trace"]) for r in rows]
        assert m["trace_changed"] == [r["family"] for r in rows if r[name]["trace_changed"]]
        assert m["changed"] == [[r["family"], t] for r in rows for t in r[name]["changed"]]
        assert metrics["by_first"][name] == np.mean(
            [r["best"]["wall"] - r["directed"]["wall"] for r in rows if r["methods"][0] == name]
        )
    assert metrics["passed"] == (
        metrics["wall"]["interval"][1] < 0 and not any(r[k]["changed"] for r in rows for k in RULES)
    )


def complete(folder, cfg, roster, bank, key):
    assert not any((folder / p).exists() for p in ("STOP.json", "PAUSE"))
    assert read(folder / "start.json")["lock"] == key
    history = read(folder / "history.json")
    meta = read(folder / "run.meta.json")
    results = read(folder / "results.json")
    assert meta["lock"] == key and results["history"] == digest(folder / "history.json")
    assert (
        results["experiment_id"] == cfg["experiment_id"] and len(list(folder.glob("case_*"))) == 78
    )
    warm = read(folder / "warm.json")
    assert warm == meta["warm"] and warm["points"] == 4
    cost(warm)
    ref = bank[roster[0]["panel"], roster[0]["family"]][0]
    assert match(read_spectrum(folder / "warm.npz", warm), ref[:4]) == warm["error"]
    total, wall = 4, warm["wall"]
    for idx, (item, row) in enumerate(zip(roster, history, strict=True)):
        assert all(row[k] == v for k, v in item.items())
        original, anchors, children, add, ref = bank[row["panel"], row["family"]]
        path = folder / f"case_{idx}"
        st = row["parent"]
        assert st == read(path / "parent.json") and st["points"] == 52
        cost(st)
        parent = read_spectrum(path / "parent.npz", st)
        assert match(parent, original) == st["error"]
        total += 52
        wall += st["wall"]
        for rule in row["methods"]:
            part = row[rule]
            assert part == read(path / (rule + ".json"))
            verify_policy(rule, part, path / (rule + ".npz"), parent, anchors, children, add, ref)
            total += part["points"] - 52
            wall += part["wall"]
    assert wall <= meta["seconds"] <= cfg["budget"]["local_minutes"] * 60
    assert total == meta["points"] <= cfg["budget"]["max_points"]
    assert set(results["panels"]) == {"143", "145"}
    for panel, m in results["panels"].items():
        stats([r for r in history if r["panel"] == panel], m, cfg["bootstrap"])
    assert results["passed"] == all(v["passed"] for v in results["panels"].values())
    return total


def expected_files():
    names = {
        "lock.json",
        "roster.json",
        "observations.npz",
        "transfer.npz",
        "traces.json",
        "verify.py",
        "README.md",
        "start.json",
        "history.json",
        "run.meta.json",
        "results.json",
        "warm.json",
        "warm.npz",
    }
    for idx in range(78):
        for name in ("parent", *RULES):
            names.update(f"case_{idx}/{name}.{ext}" for ext in ("json", "npz"))
    return names


def verify(root):
    names = expected_files()
    found = {f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file()}
    assert found == names | {"SHA256SUMS"}, "missing or unexpected file"
    manifest = (root / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    assert manifest == [f"{digest(root / name)}  {name}" for name in sorted(names)]
    cfg, roster, bank = cases(root)
    total = complete(root, cfg, roster, bank, PIN)
    print("PASS 78 paired families, 312 policy decisions, two panel gates,", total, "points")
    print("Both timing criteria met:", read(root / "results.json")["passed"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    verify(Path(__file__).resolve().parent)

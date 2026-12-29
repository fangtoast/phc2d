"""Independent finite-spectrum replay for the completed, fixed B8 edit panel."""

from hashlib import sha256
from pathlib import Path
import csv
import json

import numpy as np


TARGETS = (0.76, 0.80)
MISSING = (2, 11, 18)
LOCK = "b02f0d85684b50c9e88529519884d90303b3dcd8faf00b5330897fc28146f9e6"
RULES = "original opposite broad thin directed reverse add remove all_four shared".split()
PAIRS = (("broad", "original"), ("directed", "original"), ("shared", "broad"))


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-14)


def edges(v):
    return float(v[:, 0].max()), float(v[:, 1].min())


def margin(pair, t):
    return min(t - pair[0], pair[1] - t)


def status(value, radius, ok):
    if not ok or abs(value) <= radius:
        return "unresolved"
    return "hit" if value > 0 else "miss"


def endpoint(k, y, ends, probes, location, points, observed):
    """Reconstruct nested search and fixed-location resolution checks from B8 and B9."""
    assert y.shape == k.shape == (int(ends[-1]), 2) and probes.shape == (2, 2, 2)
    assert all(np.isfinite(v).all() for v in (k, y, probes, observed))
    counts = np.diff([0, *ends])
    assert len(counts) == 8 and min(counts) >= 0
    np.testing.assert_array_equal(counts[[0, 1, 2, 5]], [81, 289, 629, 1089])
    levels = [edges(y[:end]) for end in ends]
    loc = k[[y[:, 0].argmax(), y[:, 1].argmin()]]
    np.testing.assert_array_equal(location, loc)
    high = [levels[-1], *((float(v[0, 0]), float(v[1, 1])) for v in probes)]
    sampling = float(np.abs(np.diff(levels[-4:], axis=0)).max())
    resolution = float(np.abs(np.diff(high, axis=0)).max())
    index = {tuple(v): j for j, v in enumerate(k)}
    sparse = y[[index[tuple(v)] for v in points]]
    assert sparse.shape == observed.shape
    diff = float(np.abs(sparse - observed).max())
    assert diff <= 5e-6
    return dict(
        edges=levels[-1],
        error=sampling + resolution,
        converged=max(sampling, resolution) <= 0.0005,
        max_difference=diff,
        sampling=sampling,
        resolution=resolution,
        levels=levels,
        high=high,
    )


def candidates(x, i):
    masks = list(x["masks"][i])
    values = [x["parent"][i], *x["original"][i]]
    if i not in MISSING:
        j = list(x["ids"]).index(i)
        masks.extend(x["new_masks"][j])
        values.extend(x["reverse"][j])
    for arm, mask in enumerate(masks):
        assert mask.shape == (64, 64) and np.isin(mask, [0, 1]).all()
        if arm:
            diff = mask.astype(int) - masks[0]
            sign = 1 if (arm <= 2) == bool(x["add"][i]) else -1
            assert np.abs(diff).sum() == x["sizes"][i] == sign * diff.sum()
    return masks, values


def sparse_policy(obs, add):
    """Recompute sparse choices and separate vs pooled billing, without reference spectra."""
    assert len(obs) in (3, 5)
    pairs = list(map(edges, obs))
    lo, hi = pairs[0]
    want = [t - lo <= hi - t for t in TARGETS]
    plus, minus = ((1, 2), (3, 4)) if add else ((3, 4), (1, 2))
    chosen, used = {}, {}
    for j, t in enumerate(TARGETS):
        scores = [margin(v, t) for v in pairs]
        arms = dict(
            original=(1, 2),
            opposite=(3, 4),
            broad=(2, 4),
            thin=(1, 3),
            add=plus,
            remove=minus,
            directed=plus if want[j] else minus,
            reverse=minus if want[j] else plus,
            all_four=(1, 2, 3, 4),
        )
        arms["shared"] = arms["directed"] if want[0] == want[1] else arms["broad"]
        for name in RULES:
            active = arms[name] if len(obs) == 5 else (1, 2)
            a = max((0, *active), key=lambda v: (scores[v], -v))
            chosen[name, j] = (a, scores[a])
            used[name, j] = set(active)
    costs = {
        name: dict(
            separate=104 + 8 * (len(used[name, 0]) + len(used[name, 1])),
            shared=52 + 8 * len(used[name, 0] | used[name, 1]),
        )
        for name in RULES
    }
    return chosen, costs


def records(x, refs, history):
    """Rebuild every row from locked sparse inputs and a common available action pool."""
    assert len(history) == 64 and len(refs) == 154
    out, charges, legacy, failed, unresolved = {}, {}, [], [], []
    for i in range(32):
        masks, obs = candidates(x, i)
        selected, charges[i] = sparse_policy(obs, bool(x["add"][i]))
        pool = [refs[i, a] for a in range(len(masks))]
        complete = all(r["converged"] for r in pool)
        failed.extend([i, a] for a, r in enumerate(pool) if not r["converged"])
        for j, t in enumerate(TARGETS):
            frozen = history[2 * i + j]
            assert int(frozen["family"]) == i and float(frozen["target"]) == t
            values = [margin(r["edges"], t) for r in pool]
            states = [
                status(v, r["error"], r["converged"]) for v, r in zip(values, pool, strict=True)
            ]
            unresolved.extend(
                dict(family=i, target=t, action=a)
                for a, s in enumerate(states)
                if s == "unresolved"
            )
            for name in RULES:
                a, score = selected[name, j]
                assert a == int(frozen[name]) and score == float(frozen["margin_" + name])
                out[i, t, name] = dict(
                    family=i,
                    target=t,
                    method=name,
                    action=a,
                    parent=states[0],
                    status=states[a],
                    clean=int(x["clean"][i, a]),
                    margin=values[a],
                    radius=pool[a]["error"],
                    complete=int(complete),
                    regret=max(values) - values[a] if complete else "",
                )
            if i != 19:
                legacy.append(max(values[:3]) - values[selected["original", j][0]])
    assert [r for r in failed if r[1] < 3] == [[19, 1]]
    return out, charges, failed, unresolved, float(np.mean(legacy))


def compare(rows, charges, ids, report):
    complete = [i for i in ids if rows[i, 0.76, "original"]["complete"]]
    assert report["families"] == len(ids) and report["requests"] == 2 * len(ids)
    assert report["complete"] == len(complete) > 0
    assert report["excluded"] == [i for i in ids if i not in complete]
    assert set(report["methods"]) == set(RULES)
    summaries = {}
    for name in RULES:
        group = [rows[i, t, name] for i in ids for t in TARGETS]
        for s, key in (("hit", "parent_hits"), ("miss", "parent_misses")):
            assert report[key] == sum(r["parent"] == s for r in group)
        hits = [r for r in group if r["status"] == "hit"]
        counts = dict(
            hits=len(hits),
            retained=sum(r["parent"] == "hit" for r in hits),
            repaired=sum(r["parent"] == "miss" for r in hits),
            clean_hits=sum(r["clean"] for r in hits),
            misses=sum(r["status"] == "miss" for r in group),
            unresolved=sum(r["status"] == "unresolved" for r in group),
        )
        summaries[name] = counts
        saved = report["methods"][name]
        assert all(saved[k] == v for k, v in counts.items())
        assert saved["cost"] == {
            k: sum(charges[i][name][k] for i in ids) for k in ("separate", "shared")
        }
        close(saved["regret"], np.mean([r["regret"] for r in group if r["complete"]]))
    draws = np.random.default_rng(20261216).choice(len(complete), (10000, len(complete)))
    assert set(report["comparisons"]) == {f"{a}-{b}" for a, b in PAIRS}
    for new, control in PAIRS:
        saved = report["comparisons"][new + "-" + control]

        def change(i, t):
            return rows[i, t, new]["action"] != rows[i, t, control]["action"]

        assert saved["changed"] == sum(change(i, t) for i in ids for t in TARGETS)
        assert saved["changed_valid"] == sum(change(i, t) for i in complete for t in TARGETS)
        a, b = summaries[new], summaries[control]
        gates = {k: a[k] >= b[k] for k in ("retained", "repaired", "clean_hits")}
        gates["unresolved"] = a["unresolved"] <= b["unresolved"]
        for variant in ("nominal", "adverse"):
            diffs = []
            for i in complete:
                pair = []
                for t in TARGETS:
                    v, w = rows[i, t, new], rows[i, t, control]
                    d = w["margin"] - v["margin"]
                    assert abs(d - (v["regret"] - w["regret"])) < 1e-14
                    if variant == "adverse" and change(i, t):
                        d += v["radius"] + w["radius"]
                    pair.append(d)
                diffs.append(pair)
            avg = np.mean(diffs, axis=1)
            interval = np.percentile(avg[draws].mean(1), [2.5, 97.5])
            close(saved[variant]["mean"], avg.mean())
            close(saved[variant]["interval"], interval)
            close(saved[variant]["by_target"], np.mean(diffs, axis=0))
            # The stored implementation cancels the shared oracle before subtraction.
            support = bool(interval[1] < 0)
            assert saved["passed" if variant == "nominal" else "passed_adverse"] == (
                support and all(gates.values())
            )
            if variant == "nominal":
                assert saved["gates"] == dict(gates, regret=support)


def verify_recovery(item):
    r = item["recovery"]
    assert r["upper_seconds"] == 1000 and r["reused_blocks"] == 13
    assert 0 < r["continued_seconds"] <= 800
    assert r["upper_seconds"] + r["continued_seconds"] == item["seconds"]


def verify(root):
    if not __debug__:
        raise RuntimeError("assertions required")
    lines = (root / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    hashes = {s[66:]: s[:64] for s in lines}
    assert len(hashes) == len(lines)
    assert hashes == {
        p.name: sha256(p.read_bytes()).hexdigest() for p in root.iterdir() if p.name != "SHA256SUMS"
    }

    def table(name):
        with (root / name).open(newline="") as f:
            return list(csv.DictReader(f))

    report = json.loads((root / "results.json").read_bytes())
    assert report["experiment_id"] == "EXP-INV-148" and report["lock"] == LOCK
    assert report["primary"] == "broad-original" and report["bootstrap"] == dict(
        seed=20261216, draws=10000
    )
    x = dict(np.load(root / "transfer.npz"))
    grid = np.load(root / "grid.npy")
    assert list(x["ids"]) == [i for i in range(32) if i not in MISSING]
    np.testing.assert_array_equal(x["targets"], np.tile(TARGETS, (32, 1)))
    refs, seen = {}, set()
    with np.load(root / "measurements.npz") as data:
        for i in range(32):
            masks, obs = candidates(x, i)
            for a, (mask, v) in enumerate(zip(masks, obs, strict=True)):
                h = sha256(mask.tobytes()).hexdigest()
                assert h not in seen
                seen.add(h)
                points = grid[x["plan" if not a else "points"][i]]
                r = endpoint(
                    *(data[f"{i}_{a}_{k}"] for k in ("k", "y", "ends", "probes", "location")),
                    points,
                    v,
                )
                refs[i, a] = r
                if a < 3:
                    np.testing.assert_array_equal(x["edges"][i, a], r["edges"])
                    assert x["error"][i, a] == r["error"]
    assert len(seen) == 154
    ledger = json.loads((root / "ledger.json").read_bytes())
    assert len(ledger) == 154 and set(ledger) == {f"{i}_{a}" for i, a in refs}
    seconds = []
    for (i, a), r in refs.items():
        item = ledger[f"{i}_{a}"]
        assert item["hash"] == sha256(candidates(x, i)[0][a].tobytes()).hexdigest()
        for k in ("sampling", "resolution", "converged", "max_difference"):
            assert r[k] == item[k]
        assert item["source"] == (102 if a < 3 else 147 if (i, a) == (9, 3) else 148)
        if item["source"] == 148:
            assert 0 < item["seconds"] <= 1800
            if (i, a) == (24, 4):
                verify_recovery(item)
            else:
                assert "recovery" not in item
            seconds.append(item["seconds"])
    audit = report["acquisition"]
    assert audit["complete"] and audit["batches"] == 8 and audit["verified"] == len(seconds) == 57
    assert abs(sum(seconds) - audit["seconds"]) < 1e-7 and sum(seconds) <= 57600
    assert report["reused_seconds"] == ledger["9_3"]["seconds"]
    assert report["max_difference"] == max(
        r["max_difference"] for (i, a), r in refs.items() if a >= 3
    )
    expected, charges, failed, unresolved, legacy = records(x, refs, table("history.csv"))
    assert report["unconverged"] == failed and report["unresolved_actions"] == unresolved
    assert report["legacy"]["families"] == 31
    close(report["legacy"]["regret"], legacy)
    actual = table("requests.csv")
    assert len(actual) == len(expected) == 640
    remaining = expected.copy()
    for r in actual:
        want = remaining.pop((int(r["family"]), float(r["target"]), r["method"]))
        assert r == {k: str(v) for k, v in want.items()}
    assert not remaining
    grouped = expected
    compare(grouped, charges, list(range(32)), report["all"])
    compare(grouped, charges, [i for i in range(32) if i != 9], report["without_9"])
    print("PASS 154 spectra, 640 choices, two cohort definitions, paired intervals and joint gates")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parent)

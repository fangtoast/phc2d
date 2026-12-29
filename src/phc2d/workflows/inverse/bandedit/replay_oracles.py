"""Reproduce B8 correction ceilings and observed switches from the original core ZIP.

Usage: python -I replay_oracles.py BandEdit-evidence-core.zip new_output_directory
Python 3.11+, NumPy 2.x. Reads numeric arrays and JSON without executing archive code.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import csv
import json
import sys

import numpy as np


CORE = "a789488d4177f0afb9c2a434afd72e6a92850ea0522872fb89325ab9ef1c9c43"
TARGET = np.array([.76, .80])
equal = np.testing.assert_array_equal


def arrays(z, name):
    with np.load(BytesIO(z.read(name + ".npz")), allow_pickle=False) as data:
        return dict(data)


def observations(z, name, x):
    """Align by target, position, convergence and all three dense margins."""
    if name.startswith("generated_"):
        seed = name.split("_")[1]
        d = arrays(z, f"137/{seed}_data")
        decisions = arrays(z, f"137/{seed}_choices")
        for k in ("status", "converged", "margin", "noise"):
            equal(x[k], d[k])
        equal(TARGET[x["target"]], d["targets"][:, 0])
        equal(d["original"], decisions["both"])
        equal(decisions["both"], decisions["skip_both"])
        t = d["targets"].astype(float)
        m = np.minimum(t - d["edges"][:, :, 0], d["edges"][:, :, 1] - t)
        equal(m, x["margin"])
        return (m, d["error"], d["noise"], d["converged"].all(1), d["matched"],
                np.arange(len(m)), x["target"], decisions["both"])
    ref = arrays(z, f"116/{name}_reference")
    plans = arrays(z, f"116/{name}_plans")
    decisions = arrays(z, f"116/{name}_actions")
    equal(plans["targets"], TARGET)
    equal(plans["ids"], np.arange(32))
    equal(ref["edges"], x["edges"])
    equal(ref["error"], x["error"])
    equal(ref["valid"], x["converged"].all(1))
    action = decisions["direct/original/siamese/spread"]
    for key, a in decisions.items():
        if key.startswith("direct/") and key.endswith("/spread"):
            equal(a, action)
    f = np.tile(TARGET, 32)[:, None]
    row = np.arange(64) // 2
    e = ref["edges"][row]
    m = np.minimum(f - e[:, :, 0], e[:, :, 1] - f)
    return (m, ref["error"][row], row, ref["valid"][row], np.ones(64, bool),
            row, np.arange(64) % 2, action.ravel())


def intervals(groups, ok):
    _, g = np.unique(groups, return_inverse=True)
    count = np.bincount(g, weights=ok)
    ids = np.random.default_rng(2026121604).integers(len(count), size=(10000, len(count)))
    n = count[ids].sum(1)
    if n.min() == 0:
        raise ValueError("empty sampled panel")

    def bounds(delta, low, high):
        def sample(v):
            sums = np.bincount(g, weights=np.where(ok, v, 0.))
            return sums[ids].sum(1) / n

        return dict(delta=delta[ok].mean(), lo=np.quantile(sample(delta), .025),
                    hi=np.quantile(sample(delta), .975),
                    stress_lo=np.quantile(sample(low), .025),
                    stress_hi=np.quantile(sample(high), .975))
    return bounds


def oracle(m, e, act, top, matched):
    """Closed-form extrema, independently of the eight-corner repository calculation."""
    i = np.arange(len(m))
    p, c, o = m[:, 0], m[i, top], m[i, 3 - top]
    ep, ec, eo = e[:, 0], e[i, top], e[i, 3 - top]
    base = m[i, act]
    rank = np.where(act > 0, np.maximum(c, o), p)
    gate = np.maximum(p, c)

    def extreme(sign):
        parent = p - sign * ep
        other = o + sign * eo
        # max(x, other) - max(x, parent) flattens to zero as x increases.
        child = c + np.where(sign * (other - parent) >= 0, -ec, ec)
        diff = np.maximum(child, other) - np.maximum(child, parent)
        stay = np.minimum(0., (p + sign * ep) - (c - sign * ec))
        return np.where(matched, np.where(act > 0, diff, stay), 0.)

    return rank - base, gate - base, rank - gate, extreme(-1), extreme(1)


def switches(m, e, before, after, ok, valid_edit, bounds):
    # A request with no admissible edit has only the unchanged physical structure.
    before, after = (np.where(valid_edit, a, 0) for a in (before, after))
    i = np.arange(len(m))
    gain = m[i, after] - m[i, before]
    changed = before != after
    stats = dict(complete=ok.sum(), excluded_changes=(changed & ~ok).sum(),
                 net=gain[ok].mean())
    swap = changed & (before > 0) & (after > 0)
    for k, mask in (("swap", swap), ("start", changed & (before == 0)),
                    ("stop", changed & (after == 0))):
        stats[k + "_count"] = (mask & ok).sum()
        stats[k + "_worse"] = (mask & ok & (gain < 0)).sum()
        stats[k] = np.where(mask, gain, 0.)[ok].mean()
    np.testing.assert_allclose(stats["net"], stats["swap"] + stats["start"] + stats["stop"],
                               atol=1e-15, rtol=0)
    delta = np.where(swap, gain, -gain)
    width = np.where(changed, e[i, before] + e[i, after], 0.)
    return dict(**stats, **bounds(delta, delta - width, delta + width))


def replay(z):
    limits, observed, changes = [], [], []
    original = json.loads(z.read("103/results.json"))
    for name in ("086_B8", "102_B8", "generated_20262381", "generated_20262382"):
        x = arrays(z, "103/" + name)
        m, e, g, ok, match, row, target, direct = observations(z, name, x)
        bounds = intervals(g, ok)
        ref = (json.loads(z.read("103/metrics.json"))[name]["policies"] if name in original
               else json.loads(z.read("103/generated.json"))[name.split("_")[1]]["methods"])
        for key in sorted(ref):
            if key.split("/")[-1] not in ("idw", "learned", "known"):
                continue
            score = x[key].mean(0)[row, :, target]
            act = score.argmax(1)
            if name in original:
                equal(act, np.ravel(original[name][key]))
            top = np.where(score[:, 2] > score[:, 1], 2, 1)
            base = m[np.arange(len(m)), act]
            regret = (m.max(1) - base)[ok].mean()
            np.testing.assert_allclose(regret, ref[key]["regret"], atol=1e-14, rtol=0)
            r, b, d, lo, hi = oracle(m, e, act, top, match)
            limits.append(dict(panel=name, method=key, regret=regret, rank_gain=r[ok].mean(),
                               gate_gain=b[ok].mean(), **bounds(d, lo, hi)))
            if key in ("original/siamese/idw", "original/response/idw"):
                equal(act[~match], direct[~match])
                for j in np.flatnonzero(act != direct):
                    a, b = act[j], direct[j]
                    changes.append(dict(panel=name, method=key, row=row[j], target=TARGET[target[j]],
                                        group=g[j], complete=ok[j], old=a, new=b,
                                        old_margin=m[j, a], new_margin=m[j, b],
                                        error_sum=e[j, a] + e[j, b],
                                        old_status=x["status"][j, a] if "status" in x else "",
                                        new_status=x["status"][j, b] if "status" in x else ""))
                observed.append(dict(panel=name, method=key,
                                     **switches(m, e, act, direct, ok, match, bounds)))
    equal([len(limits), len(observed)], [72, 8])
    return limits, observed, changes


def failures(z, changes):
    """Trace generated cases worse than their combined archived error radii."""
    cases = {}
    for x in changes:
        if (x["panel"].startswith("generated_") and x["complete"]
                and x["old_margin"] - x["new_margin"] > x["error_sum"]):
            key = (x["panel"].split("_")[1], x["row"], x["old"], x["new"])
            cases.setdefault(key, []).append(x["method"])
    for (seed, i, old, new), methods in sorted(cases.items()):
        d = arrays(z, f"137/{seed}_data")
        f = arrays(z, f"141/{seed}")
        v = arrays(z, f"141/{seed}_data")
        alt = arrays(z, f"142/{seed}_actions")
        for field in ("margin", "error", "targets", "noise", "status", "converged"):
            equal(d[field], v[field])
        equal(f["direct"][i], new)
        equal(alt["action/spread"][i, 0], new)
        enabled = f["enabled"]
        equal(d["values"][enabled], v["observed"])
        equal(enabled[i], [True, True])
        j = int(enabled[:i].sum())
        measured = v["observed"][j:j + 2]
        complete = np.concatenate([measured, v["truth"][j:j + 2]], axis=1)
        t = float(d["targets"][i, 0])
        fields = {}
        for label, values in (("eight", measured), ("full52", complete)):
            edges = np.column_stack([values[:, :, 0].max(1), values[:, :, 1].min(1)]).astype(float)
            scores = np.minimum(t - edges[:, 0], edges[:, 1] - t)
            fields[label + "_winner"] = 1 + scores.argmax()
            fields[label + "_thin_lower"], fields[label + "_broad_lower"] = edges[:, 0]
        yield dict(seed=seed, row=i, methods=" ".join(methods), old=old, new=new,
                   loss=d["margin"][i, old] - d["margin"][i, new],
                   error_sum=d["error"][i, old] + d["error"][i, new], **fields,
                   dense_thin_lower=d["edges"][i, 1, 0], dense_broad_lower=d["edges"][i, 2, 0],
                   mean=alt["action/mean"][i, 0], ucb=alt["action/ucb"][i, 0],
                   far=alt["action/far"][i, 0])


def run(path, out):
    data = path.read_bytes()
    if sha256(data).hexdigest() != CORE:
        raise ValueError("expected the original BandEdit evidence core ZIP")
    with ZipFile(BytesIO(data)) as z:
        limits, observed, changes = replay(z)
        adverse = list(failures(z, changes))
        equal(len(adverse), 3)
    out.mkdir(parents=True, exist_ok=False)
    for filename, records in (("limits.csv", limits), ("switches.csv", observed),
                              ("changes.csv", changes), ("adverse.csv", adverse)):
        with (out / filename).open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    print("Replayed 72 single-stage comparisons and 8 observed action comparisons.")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

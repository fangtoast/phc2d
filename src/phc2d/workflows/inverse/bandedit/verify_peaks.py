"""Run python -I verify.py in the extracted directory with Python 3.10+ and NumPy."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


STEPS = ("eight", "parent52", "common", "all_common", "refined")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def replay(k, y, grid, plan, spread, target):
    require(k.shape == y.shape and k.shape[1] == 2 and np.isfinite(y).all()
            and np.isfinite(k).all(), "invalid spectrum")
    require(len(set(plan)) == 52 and min(plan) >= 0 and max(plan) < len(grid)
            and len(set(spread)) == 8 and set(spread) <= set(plan), "invalid observations")
    # Group by the archived coordinate precision, keeping the last occurrence separately.
    _, inv = np.unique(np.vstack([grid, k]).astype(np.float32), axis=0, return_inverse=True)
    inv = inv.ravel()
    shared, current = inv[:len(grid)], inv[len(grid):]
    last = np.full(inv.max() + 1, -1, dtype=int)
    np.maximum.at(last, current, np.arange(len(k)))
    ids = last[shared]
    require(len(set(shared)) == len(grid) and ids.min() >= 0, "missing common points")
    samples = (ids[spread], ids[plan], ids, np.flatnonzero(np.isin(current, shared)), np.arange(len(k)))
    values = {}
    for name, subset in zip(STEPS, samples, strict=True):
        lower = float(np.max(y[subset, 0]))
        upper = float(np.min(y[subset, 1]))
        values[name] = min(target - lower, upper - target)
    require(np.all(np.diff(list(values.values())) <= 0), "non-nested extrema")
    side = int(upper - target < target - lower)
    peaks = k[y[:, side] == (lower, upper)[side]]
    values.update(lower=lower, upper=upper, band=8 + side, ties=len(peaks), kx=peaks[0, 0], ky=peaks[0, 1])
    for name, subset in zip(STEPS[:3], samples[:3], strict=True):
        best = np.inf
        for peak in peaks:
            for sign in (-1, 1):
                delta = k[subset] - sign * peak
                delta -= np.round(delta)
                best = min(best, np.sqrt(np.min(np.sum(delta**2, axis=1))))
        values["dist_" + name] = best
    return values


def compare(row, expected):
    require(set(row) == set(expected), "unexpected columns")
    for key, val in expected.items():
        if isinstance(val, (float, np.floating)):
            require(abs(float(row[key]) - val) <= 1e-14, "changed " + key)
        else:
            require(row[key] == str(val), "changed " + key)


def verify(root):
    hashes = json.loads((root / "hashes.json").read_bytes())
    require(set(hashes) == {"verify.py", "peaks.csv", "pairs.csv", "metrics.json", "spectra.npz"},
            "incomplete manifest")
    for file, h in hashes.items():
        require(sha256((root / file).read_bytes()).hexdigest() == h, "changed " + file)
    with np.load(root / "spectra.npz") as f:
        data = dict(f)
    with (root / "peaks.csv").open(newline="") as f:
        children = list(csv.DictReader(f))
    with (root / "pairs.csv").open(newline="") as f:
        pairs = list(csv.DictReader(f))
    complete = data["enabled"].all(2) & data["converged"].all(2)
    locations = np.argwhere(complete)
    offsets = data["offsets"]
    require(complete.shape == (3, 256) and data["grid"].shape == (2076, 2)
            and len(locations) == len(pairs) == 349 and len(children) == 698
            and data["keys"].shape == (698, 3) and len(offsets) == 699 and offsets[0] == 0
            and np.all(np.diff(offsets) > 0) and offsets[-1] == len(data["points"]) == len(data["bands"]),
            "incomplete coverage")
    rankings, resolved, positives = [], [], Counter()
    max_difference = 0.
    for j, (s, i) in enumerate(locations):
        seed = 20262381 + int(s)
        target = float(data["target"][s, i])
        margins = []
        for a in (1, 2):
            p = 2*j + a - 1
            require(tuple(data["keys"][p]) == (seed, i, a), "misaligned child")
            sl = slice(offsets[p], offsets[p + 1])
            v = replay(data["points"][sl], data["bands"][sl], data["grid"],
                       data["plan"][s, i], data["spread"][s, i], target)
            error = float(data["error"][s, i, a])
            status = "unresolved" if abs(v["refined"]) <= error else ("hit" if v["refined"] > 0 else "miss")
            compare(children[p], dict(seed=seed, row=i, action=a, target=target, noise=data["noise"][s, i],
                    status=status, error=error, clean=bool(data["clean"][s, i, a]),
                    selected=bool(data["chosen"][s, i] == a), **v))
            margins.append([v[name] for name in STEPS])
            max_difference = max(max_difference, abs(v["common"] - v["all_common"]))
            if v["eight"] > 0:
                positives[status] += 1
        rankings.append(margins)
        gap = abs(margins[0][-1] - margins[1][-1])
        radius = float(data["error"][s, i, 1:].sum())
        resolved.append(gap > radius)
        order = 1 + np.argmax(margins, axis=0)
        compare(pairs[j], dict(seed=seed, row=i, gap=gap, error_sum=radius, separated=resolved[-1],
                               **dict(zip(STEPS, order, strict=True))))
    margins = np.asarray(rankings)
    chosen = margins.argmax(1)
    wrong = chosen != chosen[:, -1:]
    ok = np.array(resolved)
    metrics = json.loads((root / "metrics.json").read_bytes())
    for name, rows in (("all", wrong), ("separated", wrong[ok]), ("ambiguous", wrong[~ok])):
        report = {}
        for n, step in enumerate(STEPS):
            item = dict(wrong=int(rows[:, n].sum()))
            if n:
                item.update(corrected=int((rows[:, n-1] & ~rows[:, n]).sum()),
                            introduced=int((~rows[:, n-1] & rows[:, n]).sum()))
            report[step] = item
        require(metrics[name] == dict(pairs=len(rows), steps=report), "wrong transition counts")
    require(metrics["positive"] == dict(zip(STEPS, (margins > 0).sum((0, 1)), strict=True))
            and metrics["repeat_max_change"] == max_difference, "wrong measurement summary")
    print("PASS. Archived pairs", len(pairs), "separated", int(ok.sum()))
    print("Separated pair errors", dict(zip(STEPS, map(int, wrong[ok].sum(0)))))
    print("Eight-point positive edits by dense status", dict(positives))


if __name__ == "__main__":
    verify(Path(__file__).parent)

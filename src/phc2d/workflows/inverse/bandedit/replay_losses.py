"""Cross-check opened 137 decisions against 142 rankings over every generated B8 request."""
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np


CORE = "a789488d4177f0afb9c2a434afd72e6a92850ea0522872fb89325ab9ef1c9c43"
equal = np.testing.assert_array_equal


def losses(margins, radii, chosen):
    """A different action must beat the selected action by more than both error radii."""
    if (margins.shape != radii.shape or margins.shape != (len(chosen), 3)
            or chosen.shape != (len(margins),) or chosen.dtype.kind not in "iu"
            or not np.isin(chosen, [0, 1, 2]).all() or not np.isfinite(margins).all()
            or not np.isfinite(radii).all() or (radii < 0).any()):
        raise ValueError("invalid actions or references")
    idx = np.arange(len(chosen))
    delta = margins - margins[idx, chosen, None]
    beats = delta > radii + radii[idx, chosen, None]
    return delta.max(1), beats


def panel(seed, data, plan, actions, archive, baseline):
    """Check actual sparse choices before intersecting losses with pairwise ranking errors."""
    enabled = plan["enabled"]
    t = data["targets"].astype(float)
    parent = data["parent"].astype(float)
    children = data["values"].astype(float)
    equal(plan["parent"], parent)
    equal(plan["targets"], t)
    equal(plan["spread"], data["points"])
    equal(actions["obs/spread"], children[enabled])
    equal(archive["cost/skip_both"], 52 + 8 * enabled.sum(1))
    p = np.minimum(t - parent[:, :, 0].max(1, keepdims=True),
                   parent[:, :, 1].min(1, keepdims=True) - t)
    child = np.minimum(t - children[..., 0].max(2), children[..., 1].min(2) - t)
    chosen = np.column_stack((p, np.where(enabled, child, -np.inf))).argmax(1)
    for old in (archive["skip_both"], data["original"], actions["action/spread"][:, 0]):
        equal(chosen, old)
    complete = data["converged"].all(1)
    both = enabled.all(1)
    margins = np.minimum(t - data["edges"][..., 0], data["edges"][..., 1] - t)
    np.testing.assert_allclose(margins, data["margin"], rtol=0, atol=1e-12)
    radii, status = data["error"], data["status"]
    equal(status, np.where(~data["converged"] | (abs(margins) <= radii), "unresolved",
                           np.where(margins > 0, "hit", "miss")))
    loss, beats = losses(margins, radii, chosen)
    np.testing.assert_allclose(loss[complete].mean(), baseline["regret"], rtol=0, atol=1e-15)
    early = 1 + child.argmax(1)
    equal(early[both], actions["order/spread"][both, 0])
    dense = 1 + margins[:, 1:].argmax(1)
    separated = abs(margins[:, 1] - margins[:, 2]) > radii[:, 1:].sum(1)
    selected = status[np.arange(len(chosen)), chosen]
    equal([(selected == k).sum() for k in ("hit", "unresolved")],
          [baseline[k] for k in ("hits", "unresolved")])
    rows = []
    for i, a in enumerate(chosen):
        ok = bool(complete[i])
        pair = ok and bool(both[i])
        wrong = pair and early[i] != dense[i]
        rows.append(dict(
            seed=seed, row=i, noise=int(data["noise"][i]), enabled=int(enabled[i].sum()), action=int(a),
            complete=ok, parent=status[i, 0], thin=status[i, 1], broad=status[i, 2], selected=selected[i],
            regret=float(loss[i]) if ok else None, ranking_error=bool(wrong) if pair else None,
            separated=bool(separated[i]) if pair else None,
            better_actions=[int(j) for j in np.flatnonzero(beats[i])] if ok else None,
            nominal_best=int(margins[i].argmax()) if ok else None,
            margin=[float(v) for v in margins[i]], radius=[float(v) for v in radii[i]]))
    return rows


def summary(rows):
    complete = [r for r in rows if r["complete"]]
    positive = [r for r in complete if r["regret"] > 0]
    robust = [r for r in complete if r["better_actions"]]
    errors = [r for r in complete if r["ranking_error"] and r["separated"]]
    total = sum(r["regret"] for r in complete)
    return dict(
        requests=len(rows), complete=len(complete), positive_regret=len(positive),
        regret=total / len(complete), beyond_radii=len(robust),
        nominal_regret_on_those=sum(r["regret"] for r in robust),
        nominal_regret_sum=total,
        both_complete=sum(r["enabled"] == 2 for r in complete),
        order_errors=sum(bool(r["ranking_error"]) for r in complete),
        separated_errors=len(errors),
        same_cases=[(r["seed"], r["row"]) for r in robust] == [(r["seed"], r["row"]) for r in errors],
        all_actions_miss=sum(r["parent"] == r["thin"] == r["broad"] == "miss" for r in robust),
        keep_better=sum(0 in r["better_actions"] for r in robust),
        hits=sum(r["selected"] == "hit" for r in rows),
        unresolved=sum(r["selected"] == "unresolved" for r in rows),
        confirmed_repairable=sum(r["parent"] == "miss" and "hit" in (r["thin"], r["broad"]) for r in rows),
        repaired=sum(r["parent"] == "miss" and r["selected"] == "hit" for r in rows))


def replay(core, out):
    raw = core.read_bytes()
    if sha256(raw).hexdigest() != CORE:
        raise ValueError("changed input archive")
    rows = []
    result = {}
    with ZipFile(BytesIO(raw)) as zipfile:
        def arrays(key):
            with np.load(BytesIO(zipfile.read(key + ".npz"))) as z:
                return dict(z)

        reference = json.loads(zipfile.read("137/metrics.json"))
        for seed in (20262381, 20262382, 20262383):
            group = panel(seed, arrays(f"137/{seed}_data"), arrays(f"142/{seed}_plan"),
                          arrays(f"142/{seed}_actions"), arrays(f"137/{seed}_choices"),
                          reference[str(seed)]["methods"]["skip_both"])
            result[str(seed)] = summary(group)
            rows.extend(group)
    result["all"] = summary(rows)
    out.mkdir(exist_ok=False)
    with (out / "requests.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False))
    print(json.dumps(result["all"], indent=2))


if __name__ == "__main__":
    replay(*map(Path, sys.argv[1:]))

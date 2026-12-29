"""Audit 148 without peeking at partial comparisons, then score the frozen 145 policies."""

import argparse
import csv
from pathlib import Path

import numpy as np
import yaml

from .dense_direction import batches, verify_cell
from .direction_scores import margins
from .direction_transfer import combine
from .edit_direction import digest, verify
from .online_parent import read, write


LOCK = "b02f0d85684b50c9e88529519884d90303b3dcd8faf00b5330897fc28146f9e6"


def prefix(out, schedule, budget, inspect):
    """Reconcile each finished cell with its raw spectrum and the controller ledger."""
    if (out / "STOP.json").exists() or (out / "PAUSE").exists():
        raise ValueError("acquisition stopped")
    pending = {
        p.name for pattern in ("check_*", "start_*", "done_*") for p in out.glob(pattern + ".json")
    }
    spent, completed, cells = 0.0, 0, {}
    for b, block in enumerate(schedule):
        start, done = out / f"start_{b}.json", out / f"done_{b}.json"
        if start.name not in pending:
            break
        pending.remove(start.name)
        meta = read(start)
        if meta["lock"] != LOCK or meta["spent"] != spent:
            raise ValueError("start mismatch")
        rows = []
        for entry in block:
            i, a = entry["family"], entry["arm"]
            check = out / f"check_{i}_{a}.json"
            if check.name not in pending:
                break
            pending.remove(check.name)
            row = read(check)
            if row["input"] != entry or row["output"] != inspect(entry) or (i, a) in cells:
                raise ValueError("changed or repeated cell")
            if not 0 < row["seconds"] <= 60 * budget["per_mask_minutes"]:
                raise ValueError("invalid time")
            spent += row["seconds"]
            cells[i, a] = row["output"]
            rows.append(row)
        if done.name not in pending:
            break
        pending.remove(done.name)
        if len(rows) != len(block) or read(done) != dict(lock=LOCK, spent=spent, rows=rows):
            raise ValueError("batch mismatch")
        completed += 1
    if pending or spent > 60 * budget["local_minutes"]:
        raise ValueError("out-of-order records or budget exceeded")
    return cells, dict(
        batches=completed,
        verified=len(cells),
        seconds=spent,
        complete=completed == len(schedule) and len(cells) == budget["max_new"],
    )


def policies(x, root, ids):
    """Replay sparse measurements for billing and require exact agreement with frozen choices."""
    subset = {k: x[k][ids] for k in ("parent", "original", "targets", "add")}
    match = np.isin(x["ids"], ids)
    actions, _, costs, _, _ = combine(
        subset, np.flatnonzero(np.isin(ids, x["ids"])), x["reverse"][match]
    )
    prior = read(root / "results.json")["sparse"]
    with (root / "history.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 64 or actions.keys() != prior["methods"].keys():
        raise ValueError("method or request mismatch")
    for name, a in actions.items():
        locked = np.array([int(row[name]) for row in rows]).reshape(32, 2)[ids]
        np.testing.assert_array_equal(a, locked)
        if len(ids) == 32 and costs[name] != prior["methods"][name]["cost"]:
            raise ValueError("cost mismatch")
    return actions, costs


def pool(edges, radius, converged, available, targets):
    n = len(targets)
    if (
        edges.shape != (n, 5, 2)
        or targets.shape != (n, 2)
        or not np.isfinite(targets).all()
        or any(x.shape != (n, 5) for x in (radius, converged, available))
        or not available[:, :3].all()
        or not np.array_equal(available[:, 3], available[:, 4])
        or not np.isfinite(edges[available]).all()
        or not np.isfinite(radius[available]).all()
        or (radius[available] < 0).any()
        or (converged & ~available).any()
    ):
        raise ValueError("invalid action pool")
    m = margins(edges, targets)
    err = radius[:, None, :]
    status = np.where(m > err, "hit", np.where(m < -err, "miss", "unresolved"))
    status = np.where(converged[:, None, :], status, "unresolved")
    status = np.where(available[:, None, :], status, "unavailable")
    valid = (converged | ~available).all(1)
    oracle = np.where(available[:, None, :], m, -np.inf).max(2)
    return dict(m=m, radius=radius, status=status, valid=valid, oracle=oracle, available=available)


def contrast(new, control, methods, chosen, actions, valid, draws):
    # With the same oracle on both sides, regret(new)-regret(control) = margin(control)-margin(new).
    m, r = chosen[new]
    cm, cr = chosen[control]
    change = actions[new] != actions[control]
    delta = cm - m
    adverse = delta + np.where(change, r + cr, 0.0)

    def interval(d):
        values = d[valid].mean(1)
        ci = np.quantile(values[draws].mean(1), [0.025, 0.975])
        return dict(
            mean=float(values.mean()), interval=ci.tolist(), by_target=d[valid].mean(0).tolist()
        )

    nominal, stress = interval(delta), interval(adverse)
    a, b = methods[new], methods[control]
    gates = {k: a[k] >= b[k] for k in ("retained", "repaired", "clean_hits")}
    gates["unresolved"] = a["unresolved"] <= b["unresolved"]
    safe = all(gates.values())
    gates["regret"] = nominal["interval"][1] < 0
    return dict(
        nominal=nominal,
        adverse=stress,
        changed=int(change.sum()),
        changed_valid=int(change[valid].sum()),
        gates=gates,
        passed=all(gates.values()),
        passed_adverse=safe and stress["interval"][1] < 0,
    )


def score(ref, ids, targets, clean, actions, costs, bootstrap):
    valid = ref["valid"][ids]
    n = int(valid.sum())
    if not n:
        raise ValueError("no complete families")
    draws = np.random.default_rng(bootstrap["seed"]).integers(0, n, (bootstrap["draws"], n))
    parent = ref["status"][ids, :, 0]
    i, j = ids[:, None], np.arange(2)
    chosen, methods, rows = {}, {}, []
    for name, a in actions.items():
        if (
            a.shape != (len(ids), 2)
            or a.dtype.kind not in "iu"
            or not np.isin(a, range(5)).all()
            or not ref["available"][i, a].all()
        ):
            raise ValueError("unavailable selection")
        m, r, st = ref["m"][i, j, a], ref["radius"][i, a], ref["status"][i, j, a]
        chosen[name] = m, r
        hit = st == "hit"
        loss = ref["oracle"][ids] - m
        methods[name] = dict(
            cost=costs[name],
            regret=float(loss[valid].mean()),
            hits=int(hit.sum()),
            retained=int((hit & (parent == "hit")).sum()),
            repaired=int((hit & (parent == "miss")).sum()),
            clean_hits=int((hit & clean[i, a]).sum()),
            unresolved=int((st == "unresolved").sum()),
            misses=int((st == "miss").sum()),
        )
        for pos, t in np.ndindex(a.shape):
            f = int(ids[pos])
            rows.append(
                dict(
                    family=f,
                    target=float(targets[f, t]),
                    method=name,
                    action=int(a[pos, t]),
                    parent=parent[pos, t],
                    status=st[pos, t],
                    clean=int(clean[f, a[pos, t]]),
                    margin=float(m[pos, t]),
                    radius=float(r[pos, t]),
                    complete=int(valid[pos]),
                    regret=float(loss[pos, t]) if valid[pos] else "",
                )
            )
    pairs = [("broad", "original"), ("directed", "original"), ("shared", "broad")]
    comparisons = {
        f"{new}-{old}": contrast(new, old, methods, chosen, actions, valid, draws)
        for new, old in pairs
    }
    return dict(
        families=len(ids),
        requests=2 * len(ids),
        complete=n,
        excluded=ids[~valid].tolist(),
        parent_hits=int((parent == "hit").sum()),
        parent_misses=int((parent == "miss").sum()),
        methods=methods,
        comparisons=comparisons,
    ), rows


def summarize(x, old, cells, root, cfg):
    edges = np.full((32, 5, 2), np.nan)
    radius = np.full((32, 5), np.nan)
    converged = np.zeros((32, 5), bool)
    edges[:, :3], radius[:, :3], converged[:, :3] = x["edges"], x["error"], old
    available = np.zeros_like(converged)
    available[:, :3] = True
    available[x["ids"], 3:] = True
    if set(cells) != {(int(i), a) for i in x["ids"] for a in (3, 4)}:
        raise ValueError("missing spectra")
    for (i, a), cell in cells.items():
        edges[i, a], radius[i, a], converged[i, a] = cell["edges"], cell["error"], cell["converged"]
    ref = pool(edges, radius, converged, available, x["targets"])
    result = dict(
        unconverged=np.argwhere(available & ~converged).tolist(),
        unresolved_actions=[
            dict(family=int(i), target=float(x["targets"][i, t]), action=int(a))
            for i, t, a in np.argwhere(ref["status"] == "unresolved")
        ],
        max_difference=max(cell["max_difference"] for cell in cells.values()),
    )
    for key, ids in (("all", np.arange(32)), ("without_9", np.delete(np.arange(32), 9))):
        actions, costs = policies(x, root, ids)
        result[key], rows = score(
            ref, ids, x["targets"], x["clean"], actions, costs, cfg["bootstrap"]
        )
        if key == "all":
            full_rows = rows
            result["legacy"] = legacy(x, actions["original"], root)
    return result, full_rows


def legacy(x, action, root):
    m = margins(x["edges"], x["targets"])
    picked = np.take_along_axis(m, action[..., None], 2)[..., 0]
    regret = float((m.max(2) - picked)[x["valid"]].mean())
    prior = read(root / "results.json")["sparse"]
    np.testing.assert_array_equal(np.flatnonzero(~x["valid"]), [19])
    if prior["dense_original_n"] != 31 or not np.isclose(
        regret, prior["dense_original_regret"], rtol=0, atol=1e-15
    ):
        raise ValueError("original three-action check failed")
    return dict(families=31, regret=regret)


def run(out, final=False):
    if digest(out / "lock.json") != LOCK:
        raise ValueError("unknown experiment lock")
    verify(read(out / "lock.json"))
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_bytes())
    root = Path(cfg["source"])
    x = dict(np.load(root / "transfer.npz"))
    k = np.load(root / "design.npz")["k"]
    schedule = read(out / "schedule.json")
    expected = batches(x["ids"], cfg["order_seed"], cfg["budget"]["families_per_batch"])
    if [[(r["family"], r["arm"]) for r in block] for block in schedule["batches"]] != expected:
        raise ValueError("schedule mismatch")
    prior = Path(cfg["previous"])

    def inspect(entry):
        i, a, j = entry["family"], entry["arm"], entry["row"]
        folder = prior / "arm3" if (i, a) == (9, 3) else out / f"cell_{i}_{a}"
        if x["ids"][j] != i:
            raise ValueError("mask row mismatch")
        return verify_cell(folder, x["new_masks"][j, a - 3], k[j], x["reverse"][j, a - 3], cfg)

    reuse = inspect(dict(family=9, arm=3, row=list(x["ids"]).index(9)))
    if reuse != schedule["reused"]:
        raise ValueError("147 mismatch")
    actions, _ = policies(x, root, np.arange(32))
    legacy(x, actions["original"], root)
    cells, audit = prefix(out, schedule["batches"], cfg["budget"], inspect)
    if not final:
        return audit
    if not audit["complete"]:
        raise ValueError("incomplete experiment")
    cells[9, 3] = reuse
    old = np.load(cfg["original"])["converged"]
    result, rows = summarize(x, old, cells, root, cfg)
    result.update(
        experiment_id=cfg["experiment_id"],
        lock=LOCK,
        acquisition=audit,
        reused_seconds=read(prior / "results.json")["results"]["3"]["seconds"],
        bootstrap=cfg["bootstrap"],
        primary="broad-original",
    )
    dest = out / "analysis"
    dest.mkdir()
    with (dest / "requests.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write(dest / "results.json", result)
    paths = [
        dest / "requests.csv",
        dest / "results.json",
        *out.glob("done_*.json"),
        *(
            Path(__file__).with_name(name + ".py")
            for name in ("dense_direction_results", "direction_transfer", "direction_scores")
        ),
    ]
    write(
        dest / "hashes.json", {str(p.resolve().relative_to(Path.cwd())): digest(p) for p in paths}
    )
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    phase = parser.add_mutually_exclusive_group(required=True)
    phase.add_argument("--audit", action="store_true")
    phase.add_argument("--final", action="store_true")
    args = parser.parse_args()
    print(run(args.out, args.final))

"""Prospective, paired two-target evaluation for EXP-INV-154. No solver calls."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
import yaml

from .dense_direction_results import contrast, pool, score
from .edit_direction import digest, verify
from .fresh_measurements import inputs, load
from .online_parent import read, write


def conditions(base):
    for fit, model, arm, size in product(base["fits"], base["methods"], base["arms"], base["prefixes"]):
        yield f"{fit}/{model}/{arm}{size}", size


def models(base, predictions):
    """Validate the complete set of frozen ensemble decisions and point costs."""
    actions, costs = {}, {}
    for key, size in conditions(base):
        y = predictions["score/" + key]
        if y.shape != (32, 3, 2) or not np.isfinite(y).all():
            raise ValueError("invalid ensemble scores")
        a = predictions["action/" + key]
        np.testing.assert_array_equal(a, y.argmax(1))
        actions[key] = a
        costs[key] = dict(separate=64 * size, shared=32 * size)
    if len(actions) != 48:
        raise ValueError("expected 48 ensemble conditions")
    return actions, costs


def assess(ref, targets, clean, actions, costs, pair, bootstrap):
    """All requests count toward operational outcomes, only complete families toward regret."""
    valid = ref["valid"]
    n = int(valid.sum())
    parent = ref["status"][:, :, 0]
    repairable = (parent == "miss") & (ref["status"][:, :, 1:] == "hit").any(2)
    methods, chosen, rows = {}, {}, []
    family, target = np.arange(len(valid))[:, None], np.arange(2)
    for name, a in actions.items():
        if (a.shape != targets.shape or a.dtype.kind not in "iu" or not np.isin(a, range(5)).all()
                or not ref["available"][family, a].all()):
            raise ValueError("unavailable selection")
        margin = ref["m"][family, target, a]
        radius = ref["radius"][family, a]
        chosen[name] = margin, radius
        status = ref["status"][family, target, a]
        hit = status == "hit"
        passed = clean[family, a]
        regret = ref["oracle"] - margin
        methods[name] = dict(
            cost=costs[name], regret=float(regret[valid].mean()) if n else None,
            hits=int(hit.sum()), retained=int((hit & (parent == "hit")).sum()),
            repaired=int((hit & (parent == "miss")).sum()), clean_hits=int((hit & passed).sum()),
            unresolved=int((status == "unresolved").sum()), misses=int((status == "miss").sum()))
        for i, j in np.ndindex(a.shape):
            rows.append(dict(family=i, target=float(targets[i, j]), method=name, action=int(a[i, j]),
                             parent=parent[i, j], status=status[i, j], clean=int(passed[i, j]),
                             margin=float(margin[i, j]), radius=float(radius[i, j]),
                             complete=int(valid[i]), regret=float(regret[i, j]) if valid[i] else ""))
    if n:
        draws = np.random.default_rng(bootstrap["seed"]).integers(0, n, (bootstrap["draws"], n))
        result = contrast(*pair, methods, chosen, actions, valid, draws)
    else:
        result = dict(nominal=None, adverse=None, passed=False, passed_adverse=False,
                      reason="no complete families")
    summary = dict(requests=int(parent.size), complete=n, excluded=np.flatnonzero(~valid).tolist(),
                   parent_hits=int((parent == "hit").sum()), parent_misses=int((parent == "miss").sum()),
                   parent_unresolved=int((parent == "unresolved").sum()),
                   confirmed_repairable=int(repairable.sum()), methods=methods, pair=list(pair),
                   comparison=result)
    return summary, rows


def evaluate(base, bootstrap, counts, clean, edges, error, converged, predictions, decisions, costs):
    """Keep the oracle, convergence mask and loss denominator specific to each question."""
    counts = np.asarray(counts)
    if (counts.shape != (32,) or not np.isin(counts, [3, 5]).all()
            or clean.shape != (32, 5) or clean.dtype.kind != "b" or converged.dtype.kind != "b"):
        raise ValueError("invalid panel")
    available = np.arange(5) < counts[:, None]
    targets = np.tile(base["targets"][8], (32, 1))
    all_ref = pool(edges, error, converged, available, targets)
    three = available & (np.arange(5) < 3)
    primary = pool(edges, error, converged & three, three, targets)
    names = "original opposite broad thin directed reverse add remove shared all_four".split()
    actions = {name: decisions["action/" + name] for name in names}
    for name, a in actions.items():
        if not np.array_equal(a[counts == 3], actions["original"][counts == 3]):
            raise ValueError("changed fallback action")
    budget = dict(separate=64 * 68, shared=32 * 68)
    if any(costs[name] != budget for name in ("original", "broad")):
        raise ValueError("changed point budget")
    predicted, rates = models(base, predictions)
    predicted["original"], rates["original"] = actions["original"], costs["original"]
    first, rows = assess(primary, targets, clean, predicted, rates, base["primary"], bootstrap)
    second, extra = assess(all_ref, targets, clean, actions, costs, base["secondary"], bootstrap)
    # Independently check the full-pool comparison and report the additional 148 diagnostics.
    if second["complete"]:
        check, history = score(all_ref, np.arange(32), targets, clean, actions, costs, bootstrap)
        if (check["methods"] != second["methods"] or history != extra
                or check["comparisons"]["broad-original"] != second["comparison"]):
            raise ValueError("148 comparison mismatch")
        second["diagnostics"] = check["comparisons"]
    for scope, entries in (("primary", rows), ("secondary", extra)):
        for r in entries:
            r["scope"] = scope
    return dict(primary=first, secondary=second,
                unconverged=np.argwhere(available & ~converged).tolist()), rows + extra


def regression(base, bootstrap):
    """Compare against archived three-action results only. No opposite-direction labels."""
    root = Path(base["controls"])
    child = Path(base["children"])
    old = load(root / "102_B8.npz")
    fixed = load(root / "fixed_102_B8.npz")
    clean = load(Path(base["direction"]) / "transfer.npz")["clean"]
    predictions = {}
    for key, size in conditions(base):
        y = (fixed[key] if key in fixed else old["scores/" + key])[0]
        predictions["score/" + key] = y
        predictions["action/" + key] = y.argmax(1)
    actions, costs = models(base, predictions)
    with np.load(child / "102_B8_actions.npz") as z:
        actions["original"] = z["direct/original/siamese/spread"][0]
    costs["original"] = dict(separate=4352, shared=2176)
    available = np.tile([True, True, True, False, False], (32, 1))
    edges = np.full((32, 5, 2), np.nan)
    error = np.full((32, 5), np.nan)
    ok = np.zeros_like(available)
    edges[:, :3], error[:, :3], ok[:, :3] = old["edges"], old["error"], old["converged"]
    targets = np.tile(base["targets"][8], (32, 1))
    ref = pool(edges, error, ok, available, targets)
    summary, rows = assess(ref, targets, clean, actions, costs, base["primary"], bootstrap)
    if summary["excluded"] != [19] or len(rows) != 49 * 64:
        raise ValueError("archived request or convergence mismatch")
    # Independent scalar calculation, including the 24 no-feedback and fixed controls.
    for name, action in actions.items():
        losses = []
        for i in np.flatnonzero(old["valid"]):
            for j, t in enumerate(old["targets"]):
                margin = [min(t - lo, hi - t) for lo, hi in old["edges"][i]]
                losses.append(max(margin) - margin[action[i, j]])
        np.testing.assert_allclose(summary["methods"][name]["regret"], np.mean(losses), rtol=0, atol=1e-15)
    archived = read(root / "metrics.json")["102_B8"]["methods"]
    archived["original"] = read(child / "metrics.json")["102_B8"]["models"]["original/siamese"]["spread"]["direct"]
    checked = []
    for name in sorted(archived.keys() & actions.keys()):
        y = summary["methods"][name]
        np.testing.assert_allclose(y["regret"], archived[name]["regret"], rtol=0, atol=1e-15)
        checked.append(name)
    if len(checked) != 25:
        raise ValueError("incomplete archive check")
    a, b = base["primary"]
    delta = archived[a]["regret"] - archived[b]["regret"]
    np.testing.assert_allclose(summary["comparison"]["nominal"]["mean"], delta, rtol=0, atol=1e-15)
    return dict(panel="102_B8", regret_checked=checked, scalar_checks=len(actions), rows=len(rows),
                primary_delta=delta, complete=summary["complete"])


def freeze(config, out):
    cfg = yaml.safe_load(config.read_bytes())
    root = Path(cfg["measurements"])
    lock = root / "lock.json"
    if digest(lock) != cfg["measurement_sha256"]:
        raise ValueError("changed measurement lock")
    if list(root.glob("*_start.json")) or (root / "STOP.json").exists():
        raise ValueError("freeze comparisons before measuring")
    verify(read(lock))
    verify(cfg["locks"])
    base, roster, _, _ = inputs(yaml.safe_load((root / "config.resolved.yaml").read_bytes()))
    if (base["primary"] != ["original", "original/siamese/adaptive68"]
            or base["secondary"] != ["broad", "original"]
            or cfg["bootstrap"]["draws"] != 10000):
        raise ValueError("unexpected contrasts or draws")
    report = regression(base, cfg["bootstrap"])
    out.mkdir(parents=True, exist_ok=False)
    (out / "config.resolved.yaml").write_bytes(config.read_bytes())
    write(out / "regression.json", report)
    write(out / "protocol.json", dict(primary=base["primary"], secondary=base["secondary"],
                                     counts=[row["count"] for row in roster], bootstrap=cfg["bootstrap"]))
    locks = dict(cfg["locks"])
    locks[lock.as_posix()] = cfg["measurement_sha256"]
    for path in (Path(__file__), out / "config.resolved.yaml", out / "regression.json", out / "protocol.json"):
        locks[path.resolve().relative_to(Path.cwd()).as_posix()] = digest(path)
    verify(locks)
    write(out / "lock.json", locks)
    print("PASS 49 scalar checks, 25 archived regrets and paired delta. No 154 labels.", digest(out / "lock.json"))


if __name__ == "__main__":
    freeze(Path(sys.argv[1]), Path(sys.argv[2]))

"""Score the complete 154 panel only after independent dense and sparse checks."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

from . import fresh_dense_run as runner
from . import fresh_measurements as meter
from .direction_transfer import combine
from .fresh_comparisons import evaluate
from .fresh_reference import digest, load, read, settings, verify, write


RUNNER = "88093d0adf1a28cf64c92c2dd2301687539b7c84559e1cd74f4452c01185cbaf"


def dense_panel(roster, rows, clean):
    """Map randomized batches back to family/action order, with no imputed edits."""
    counts = np.array([r["count"] for r in roster])
    valid = np.arange(5) < counts[:, None]
    if (counts.shape != (32,) or not np.isin(counts, [3, 5]).all()
            or np.flatnonzero(counts == 3).tolist() != [16, 22]
            or len(rows) != 156 or clean.shape != (156,) or clean.dtype.kind != "b"):
        raise ValueError("incomplete action pool")
    seen = np.zeros_like(valid)
    edges = np.full((32, 5, 2), np.nan)
    radius = np.full((32, 5), np.nan)
    converged = np.zeros_like(valid)
    screened = np.zeros_like(valid)
    for rec in rows:
        e, result = rec["input"], rec["output"]
        i, a = e["family"], e["arm"]
        if (i not in range(32) or a not in range(counts[i]) or seen[i, a]
                or e["index"] != roster[i]["first"] + a or e["sha256"] != roster[i]["sha256"][a]):
            raise ValueError("duplicate or mismatched dense observation")
        edges[i, a] = result["edges"]
        radius[i, a] = result["error"]
        converged[i, a] = result["converged"]
        screened[i, a] = clean[e["index"]]
        seen[i, a] = True
    np.testing.assert_array_equal(seen, valid)
    return dict(counts=counts, edges=edges, error=radius, converged=converged, clean=screened)


def phase_cost(root, phase, names):
    """Count measured points and worker CPU separately from elapsed wall time."""
    record = read(root / f"{phase}_cost.json")
    data = record["records"]
    controls = [f"control_{phase}_{i}.npz" for i in range(4)]
    if set(data) != set(names + controls):
        raise ValueError("unexpected measurement ledger")

    def total(files):
        for name in files:
            path = root / name
            rec = data[name]
            z = load(path)
            if (digest(path) != rec["sha256"] or len(z["ids"]) != rec["points"]
                    or not np.isfinite([rec["seconds"], rec["cpu"]]).all()
                    or min(rec["seconds"], rec["cpu"]) < 0
                    or sum(z["wall"].tolist()) != rec["seconds"] or sum(z["cpu"].tolist()) != rec["cpu"]):
                raise ValueError("changed timing record")
        return {k: sum(data[name][k] for name in files) for k in ("points", "seconds", "cpu")}

    new, repeat = total(names), total(controls)
    worst = max(data[name]["max_control_error"] for name in controls)
    if (repeat["points"] != record["control_points"] or repeat["points"] != 32
            or new["points"] != record["new_points"] or not 0 <= worst <= 5e-6
            or not np.isfinite(record["wall"]) or record["wall"] < new["seconds"] + repeat["seconds"]):
        raise ValueError("invalid acquisition totals")
    return dict(wall=record["wall"], new=new, controls=repeat, max_control_error=worst)


def replay(root, base, roster, masks, prior):
    """Recompute the four paths, child locations and all direct choices from raw observations."""
    pred = load(root / "predictions.npz")
    direct = load(root / "decisions.npz")
    costs = read(root / "costs.json")
    controls = meter.samplers(base, prior["k"], prior["history"])
    records, original, reverse, available = [], [], [], []
    parents, children = [], []
    for i, r in enumerate(roster):
        parents.append(f"cell_{i}_0.npz")
        records.append(meter.parent_record(load(root / parents[-1]), masks[r["first"]],
                                           prior["solve_k"], controls))
        obs = []
        for a in range(1, r["count"]):
            children.append(f"cell_{i}_{a}.npz")
            obs.append(load(root / children[-1])["bands"][:, 7:9])
        original.append(obs[:2])
        if len(obs) == 4:
            available.append(i)
            reverse.append(obs[2:])
    ids, values, child = meter.assemble(records, base, prior["k"])
    np.testing.assert_array_equal(child, pred["child_ids"])
    for key in ids:
        np.testing.assert_array_equal(ids[key], pred["plan/" + key])
        np.testing.assert_array_equal(values[key], pred["values/" + key])
    b = dict(parent=values["adaptive52"], original=np.array(original),
             targets=np.tile(base["targets"][8], (32, 1)), add=np.array([r["add"] for r in roster]))
    actions, margins, charges, *_ = combine(b, available, np.array(reverse))
    if costs != charges:
        raise ValueError("changed policy costs")
    for name, a in actions.items():
        np.testing.assert_array_equal(a, direct["action/" + name])
        np.testing.assert_array_equal(margins[name], direct["margin/" + name])
    measured = dict(parents=phase_cost(root, "parents", parents),
                    children=phase_cost(root, "children", children))
    return pred, direct, costs, measured


def score_panel(root, base, roster, masks, prior, bootstrap, rows, state):
    if not state["complete"] or state["verified"] != 156 or state["batches"] != 16:
        raise ValueError("cannot score an incomplete panel")
    panel = dense_panel(roster, rows, load(root / "design.npz")["clean"])
    pred, direct, costs, measured = replay(root, base, roster, masks, prior)
    checked = sum(r["output"]["checked"] for r in rows)
    if checked != sum(v["new"]["points"] for v in measured.values()):
        raise ValueError("missing same-point comparison")
    metrics, history = evaluate(base, bootstrap, predictions=pred, decisions=direct, costs=costs, **panel)
    if len(history) != 64 * (49 + 10):
        raise ValueError("missing per-request decisions")
    for scope in ("primary", "secondary"):
        item = metrics[scope]
        if any(row["hits"] + row["misses"] + row["unresolved"] != 64 for row in item["methods"].values()):
            raise ValueError("lost unresolved outcomes")
        if item["complete"]:
            a, b = (item["methods"][key]["regret"] for key in item["pair"])
            np.testing.assert_allclose(a - b, item["comparison"]["nominal"]["mean"], rtol=0, atol=1e-15)
    metrics["sparse_collection"] = measured
    metrics["dense_reference"] = dict(
        structures=len(rows), wall_seconds=state["seconds"], observations_checked=checked,
        points=sum(r["output"]["points"] for r in rows),
        max_difference=max(r["output"]["max_difference"] for r in rows))
    return metrics, history, panel


def prepare(out):
    _, root, *_ = runner.plan(out)
    if list(root.glob("*_start.json")) or digest(out / "runner.json") != RUNNER:
        raise ValueError("expected unchanged protocol before measurements")
    pin = out / "analysis_lock.json"
    write(pin, {Path(__file__).resolve().relative_to(Path.cwd()).as_posix(): digest(Path(__file__)),
                (out / "runner.json").as_posix(): RUNNER, (out / "lock.json").as_posix(): runner.REFERENCE})
    print("Prepared scoring. No measurements or scores.", digest(pin))


def finalize(out, analysis_pin, bound_pin):
    path = out / "analysis_lock.json"
    if digest(path) != analysis_pin:
        raise ValueError("unknown scoring lock")
    verify(read(path))
    if (out / "analysis").exists():
        raise FileExistsError("existing 154 analysis")
    context, rows, state = runner.reconcile(out, bound_pin, True)
    if not state["complete"]:
        raise ValueError("incomplete dense validation")
    cfg, root, _, masks, locks = context
    _, base, roster, _, prior = settings(cfg)
    protocol = read(Path(cfg["comparisons"]) / "protocol.json")
    metrics, history, panel = score_panel(root, base, roster, masks, prior, protocol["bootstrap"], rows, state)
    verify(locks)
    verify(read(path))
    runner.active(out)
    runner.active(root)
    directory = out / "analysis"
    directory.mkdir(exist_ok=False)
    meter.save(directory / "reference.npz", **panel)
    with (directory / "history.csv").open("x", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(history[0]))
        writer.writeheader()
        writer.writerows(history)
    with (directory / "metrics.json").open("x") as f:
        json.dump(metrics, f, indent=2, allow_nan=False)
    files = [directory / name for name in ("reference.npz", "history.csv", "metrics.json")]
    files += [out / f"done_{i}.json" for i in range(16)]
    manifest = directory / "results.json"
    write(manifest, dict(experiment_id=cfg["experiment_id"], analysis=analysis_pin, bound=bound_pin,
                         hashes={p.as_posix(): digest(p) for p in files}))
    print("PASS 156 spectra, 64 requests in each comparison.", digest(manifest))


if __name__ == "__main__":
    if sys.platform != "linux" or Path(sys.prefix).name != "meep_env" or not __debug__:
        raise RuntimeError("expected Ubuntu meep_env")
    if sys.argv[1] == "prepare":
        prepare(Path(sys.argv[2]))
    elif sys.argv[1] == "final":
        finalize(Path(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        raise ValueError("unknown phase")

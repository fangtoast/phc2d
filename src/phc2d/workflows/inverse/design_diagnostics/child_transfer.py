"""Locked child queries on previously seen B2/B3 common grids, without dense labels."""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .child_locations import choose
from .child_measurements import margins, reorder
from .edit_pairs import aligned_pair
from .online_parent import read, write
from .query_budget import paired
from .spectral_replay import digest


def placement(z, cfg, band):
    """Only consume archived parent observations, geometry indices and parent-model scores."""
    ids, grid = z["ids"], z["k"]
    plan, values = z["plan/adaptive52"], z["values/adaptive52"]
    np.testing.assert_array_equal(ids, np.arange(32))
    np.testing.assert_array_equal(z["targets"], cfg["targets"][band])
    np.testing.assert_array_equal(z["plan/adaptive68"][:, :52], plan)
    np.testing.assert_array_equal(z["values/adaptive68"][:, :52], values)
    if (not z["valid"].all() or grid.shape != (2076, 2) or plan.min() < 0
            or plan.max() >= len(grid) or (np.diff(np.sort(plan, axis=1)) == 0).any()):
        raise ValueError("unexpected panel")
    data = dict(ids=ids, targets=z["targets"], k=grid, plan=plan, parent=values,
                plan68=z["plan/adaptive68"], values68=z["values/adaptive68"])
    for rule in cfg["conditions"]:
        if rule not in ("spread", "parent"):
            raise ValueError("unfrozen rule")
        loc = choose(values, grid[plan], np.zeros((1, len(ids), 2, 52, 2)), rule, cfg["queries"])
        np.testing.assert_array_equal(loc[0, :, 0], loc[0, :, 1])
        data["points/"+rule] = np.take_along_axis(plan, loc[0, :, 0], axis=1)
    for fit in cfg["fits"]:
        for model in cfg["models"]:
            for kind in ("adaptive52", "adaptive68", "known"):
                key = f"{fit}/{model}/{kind}"
                scores = z["scores/"+key]
                if scores.shape != (1, 32, 3, 2) or not np.isfinite(scores).all():
                    raise ValueError("invalid stored predictions")
                data["initial/"+key] = scores[0].argmax(1)
    return data


def load_grid(root, bands, hashes):
    """Restore only the exact common coordinates, by mask identity, never refined extrema."""
    masks, grid = np.load(root/"choices.npy"), np.load(root/"k.npy")
    if masks.shape != (96, 64, 64) or grid.shape != (2076, 2):
        raise ValueError("unexpected archive")
    raw = {b:[] for b in bands}
    for i, mask in enumerate(masks):
        kind, j = ("parents", i//3) if i % 3 == 0 else ("children", 2*(i//3)+i%3-1)
        folder = root/f"{kind}{j//16}"/"mpb"/"out"/f"cell_{j%16}"
        ident = folder/"identity.json"
        if read(ident)["mask_sha256"] != hashlib.sha256(mask.tobytes()).hexdigest():
            raise ValueError("mask changed")
        path = folder/"refined_spectrum.npz"
        buf = path.read_bytes()
        hashes[str(path)] = hashlib.sha256(buf).hexdigest()
        hashes[str(ident)] = digest(ident)
        for b in bands:
            pair, _ = aligned_pair(buf, grid, b)
            if pair.shape != (2076, 2) or not np.isfinite(pair).all():
                raise ValueError("missing frequency")
            raw[b].append(pair)
    return grid, {b:np.asarray(arr).reshape(32, 3, 2076, 2) for b, arr in raw.items()}


def decide(plan, measured, rules):
    """No full spectra or reference edges are needed once observations have been made."""
    parent = margins(plan["parent"], plan["targets"])
    result = {key[8:]:plan[key] for key in plan if key.startswith("initial/")}
    for rule in rules:
        child = margins(measured[rule], plan["targets"])
        scores = np.concatenate((parent[:, None], child), axis=1)
        result["direct/"+rule] = scores.argmax(1)
        result["values/"+rule] = measured[rule]
        for name in list(result):
            if name.endswith("/adaptive52"):
                result[name.rsplit("/", 1)[0]+"/"+rule] = reorder(result[name][None], scores)[0]
    return result


def evaluate(truth, action):
    chosen = np.take_along_axis(truth, action[:, None], axis=1)[:, 0]
    best = truth.max(1)
    base = truth[:, 0]
    loss = best-chosen
    keep = action == 0
    # Classify ties by value, never by which index argmax returned.
    mistake = loss > 0
    rejected = mistake & keep
    edited = mistake & ~keep & (best == base)
    ranked = mistake & ~keep & (best > base)
    row = dict(regret=float(loss.mean()), retained=int(((base > 0) & (chosen > 0)).sum()),
               repaired=int(((base <= 0) & (chosen > 0)).sum()),
               wrong_keep=int(rejected.sum()), wrong_edit=int(edited.sum()), wrong_rank=int(ranked.sum()))
    return row, loss


def contrast(test, ref, samples):
    stat, loss, action = test
    other, control, original = ref
    diff = loss-control
    result = paired(diff[None], samples)
    family = diff.mean(1)
    index = int(np.argmax(np.abs(family)))
    result.update(changed=int((action != original).sum()), better=int((diff < 0).sum()),
                  worse=int((diff > 0).sum()), largest_parent=index,
                  without_largest=float(np.delete(family, index).mean()),
                  eligible=bool(result["passes"] and all(stat[k] >= other[k] for k in ("retained", "repaired"))))
    return result

def assess(plan, actions, edges, cfg):
    t = plan["targets"]
    truth = np.minimum(t-edges[..., :1], edges[..., 1:]-t)
    boot = cfg["bootstrap"]
    samples = np.random.default_rng(boot["seed"]).integers(len(truth), size=(boot["draws"], len(truth)))
    rows = {k:(*evaluate(truth, actions[k]), actions[k]) for k in actions if not k.startswith("values/")}
    compares = {}
    for rule in cfg["conditions"]:
        direct = "direct/"+rule
        for fit in cfg["fits"]:
            for model in cfg["models"]:
                tag = f"{fit}/{model}/"
                for arm, control in [(direct, tag+"adaptive68"), (tag+rule, tag+"adaptive68"),
                                     (tag+rule, direct), (tag+"adaptive52", tag+"adaptive68")]:
                    compares[arm+" vs "+control] = contrast(rows[arm], rows[control], samples)
    compares["direct/spread vs direct/parent"] = contrast(rows["direct/spread"], rows["direct/parent"], samples)
    return dict(original_hits=int((truth[:, 0] > 0).sum()),
                repairable=int(((truth[:, 0] <= 0) & (truth.max(1) > 0)).sum()),
                metrics={key:v[0] for key, v in rows.items()}, paired=compares)


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    root, old, prev = map(Path, [cfg["archive"], cfg["parent"], cfg["previous"]])
    bands, rules = cfg["targets"], cfg["conditions"]
    paths = [out/"config.resolved.yaml", Path(__file__), root/"freeze.json", old/"lock.json",
             prev/"lock.json", prev/"config.resolved.yaml", root/"transfer_lock.json"]
    paths.extend(Path(__file__).with_name(m+".py") for m in
                 ["child_locations", "child_measurements", "edit_pairs", "query_budget", "band_sampling"])
    files = {str(f):digest(f) for f in paths}
    if (yaml.safe_load((prev/"config.resolved.yaml").read_text())["queries"] != cfg["queries"]
            or files[str(prev/"config.resolved.yaml")] != read(prev/"lock.json")[str(prev/"config.resolved.yaml")]):
        raise ValueError("location budget changed")
    for f in (root/"choices.npy", root/"k.npy"):
        files[str(f)] = digest(f)
        if files[str(f)] != read(root/"freeze.json")[str(f)]:
            raise ValueError("frozen panel changed")
    for b in bands:
        src = old/f"102_B{b}.npz"
        files[str(src)] = digest(src)
        with np.load(src) as z:
            np.savez_compressed(out/f"B{b}_plans.npz", **placement(z, cfg, b))
    write(out/"plans.json", {b:digest(out/f"B{b}_plans.npz") for b in bands})
    print("locked both panels", flush=True)
    grid, raw = load_grid(root, bands, files)
    write(out/"lock.json", files)
    for b in bands:
        path = out/f"B{b}_plans.npz"
        if digest(path) != read(out/"plans.json")[str(b)]:
            raise ValueError("changed plan")
        plan = np.load(path)
        np.testing.assert_array_equal(grid.astype(np.float32), plan["k"])
        for key in ("", "68"):
            stored = plan["parent" if not key else "values68"]
            observed = np.take_along_axis(raw[b][:, 0], plan["plan"+key][..., None], axis=1)
            np.testing.assert_array_equal(stored, observed)
        values = {r:np.take_along_axis(raw[b][:, 1:], plan["points/"+r][:, None, :, None], axis=2)
                  for r in rules}
        np.savez_compressed(out/f"B{b}_actions.npz", **decide(plan, values, rules))
    write(out/"decisions.json", {b:digest(out/f"B{b}_actions.npz") for b in bands})
    print("locked all decisions", flush=True)
    metrics, results = {}, {}
    for b in bands:
        path = out/f"B{b}_actions.npz"
        if digest(path) != read(out/"decisions.json")[str(b)]:
            raise ValueError("changed actions")
        src = old/f"102_B{b}.npz"
        if digest(src) != files[str(src)]:
            raise ValueError("reference changed")
        e = np.stack([raw[b][..., 0].max(2), raw[b][..., 1].min(2)], -1).astype(float)
        np.testing.assert_array_equal(e, np.load(src)["edges"])
        np.savez_compressed(out/f"B{b}_reference.npz", omega=raw[b], edges=e)
        plan = np.load(out/f"B{b}_plans.npz")
        metrics[b] = assess(plan, np.load(path), e, cfg)
        key = cfg["primary"]["arm"]+" vs "+cfg["primary"]["control"]
        results[b] = metrics[b]["paired"][key]
    write(out/"metrics.json", metrics)
    write(out/"results.json", results)
    with (out/"history.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["lower_band", "arm", "regret", "retained", "repaired"])
        for b, panel in metrics.items():
            for name, row in panel["metrics"].items():
                writer.writerow([b, name, row["regret"], row["retained"], row["repaired"]])
    write(out/"run.meta.json", dict(seconds=perf_counter()-start, python=sys.executable, numpy=np.__version__,
                                    scope=cfg["scope"], solver_calls=0))
    print("PASS replay", results, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

"""Evaluate frozen sparse parent and two-child measurements on generated B8 panels."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .child_locations import choose, observe
from .child_transfer import decide
from .generated_spectra import noise_contrast
from .online_parent import read, write
from .query_budget import interpolate, select
from .sampling_transfer import score_archive
from .spectral_replay import digest, support_index


def acquire(omega, k, sampler, cfg):
    indices = select(sampler, omega, "adaptive")
    values = np.take_along_axis(omega, indices[..., None], axis=1)
    n = cfg["queries"]["parent"]
    prefix, measured = indices[:, :n], values[:, :n]
    data = dict(plan=prefix, parent=measured, plan68=indices, values68=values, k=k)
    if indices.shape[1] != 68:
        raise ValueError("unexpected cost")
    for rule in cfg["rules"]:
        if rule not in ("parent", "spread"):
            raise ValueError("unknown child rule")
        locations = choose(measured, k[prefix], np.zeros((1, len(measured), 2, n, 2)),
                           rule, cfg["queries"])[0]
        np.testing.assert_array_equal(locations[:, 0], locations[:, 1])
        data["points/"+rule] = np.take_along_axis(prefix, locations[:, 0], axis=1)
    return data


def predict(out, cfg, seed, sampler, files):
    import torch

    folder = Path(cfg["generated"])/str(seed)
    labels = Path(cfg["labels"])
    source = labels/f"generated_{seed}.npz"
    data = out/f"{seed}_grid.npz"
    grid = read(out/f"{seed}_grid.json")
    for f in (source, data, folder/"pool.npy", folder/"lock.json", out/f"{seed}_inputs.json"):
        files[str(f)] = digest(f)
    inputs = read(out/f"{seed}_inputs.json")
    for f in (folder/"pool.npy", folder/"lock.json"):
        if inputs[str(f)] != files[str(f)]:
            raise ValueError("panel changed")
    if files[str(source)] != grid["labels"] or files[str(data)] != grid["sha"]:
        raise ValueError("staged grid changed")
    z = np.load(data)
    main = yaml.safe_load((labels/"config.resolved.yaml").read_text())
    network = read(Path(main["development"])/"network.json")
    params = dict(fits=main["fits"], methods=main["models"])
    k = z["k"]
    np.testing.assert_array_equal(k, np.load(Path(main["development"])/"pairs.npz")["k"])
    mother = z["omega"][:, 0]
    plan = acquire(mother, k, sampler, cfg)
    plan.update(targets=np.array(main["targets"][8]), target=z["target"], matched=z["matched"])
    spectra = {"known":torch.as_tensor(mother, dtype=torch.float32, device="cuda")}
    for key in ("", "68"):
        spectra["adaptive"+(key or "52")] = interpolate(
            sampler, plan["plan"+key], plan["values68" if key else "parent"], k)
    scores = score_archive(main, network, params, np.load(folder/"pool.npy"), 8, k, spectra, source)
    for name, v in scores.items():
        plan["initial/"+name] = v.mean(0).argmax(1)
        plan["scores/"+name] = v
    np.savez_compressed(out/f"{seed}_plans.npz", **plan)
    print("locked", seed, flush=True)


def actions(plan, children, rules):
    observed = {}
    for rule in rules:
        points = plan["points/"+rule]
        queries = np.broadcast_to(points[None, :, None], (1, len(points), 2, points.shape[1]))
        measured = observe(children, queries)
        masked = np.full_like(children, np.nan)
        np.put_along_axis(masked, queries[0, ..., None], measured[0], axis=2)
        np.testing.assert_array_equal(observe(masked, queries), measured)
        observed[rule] = measured[0]
    raw = decide(plan, observed, rules)
    result = {}
    for name, value in raw.items():
        if name.startswith("values/"):
            result[name] = value
            continue
        final = value[np.arange(len(value)), plan["target"]].copy()
        if name.rsplit("/", 1)[-1] in rules:
            final[~plan["matched"]] = 0
        result[name] = final
    return result


def screen(cfg, seed, files):
    root = Path(cfg["generated"])
    folder = root/str(seed)
    spec = yaml.safe_load((root/"config.resolved.yaml").read_text())
    first = seed == spec["training_seeds"][0]
    run = Path(spec["parent_run"])
    if not first:
        run = run/f"seed_{seed}"
    base = run/"cumulative_23.json"
    children = (root if first else folder)/"block08/results.json"
    rows = read(folder/"lock.json")["rows"]
    for f in [base, children]:
        files[str(f)] = digest(f)
    parents = {(arm, r["frequency"], r["noise_offset"], r["sha256"]):r["clean"]
               for arm, group in read(base).items() for r in group["rows"] if r["lower_band"] == 8}
    edits = {rows[r["index"]]["sha256"][r["action"]]:r["clean"] for r in read(children)["endpoints"]}
    clean = []
    for row in rows:
        mask = row["sha256"]
        keep = parents[row["arm"], row["frequency"], row["noise_offset"], mask[0]]
        clean.append([keep] + [edits[h] if row["matched"] else keep for h in mask[1:]])
    return np.asarray(clean, dtype=bool)


def evaluate(status, margin, clean, complete, action):
    index = np.arange(len(status))
    chosen = status[index, action]
    hit = chosen == "hit"
    original = status[:, 0]
    regret = margin.max(1)-margin[index, action]
    row = dict(hits=int(hit.sum()), unresolved=int((chosen == "unresolved").sum()),
               screened=int((hit & clean[index, action]).sum()),
               retained=int((hit & (original == "hit")).sum()), repaired=int((hit & (original == "miss")).sum()),
               loss=int(((original == "hit") & (chosen == "miss")).sum()),
               regret=float(regret[complete].mean()))
    return row, regret


def assess(z, clean, selected, cfg):
    status, margin, noise = z["status"], z["margin"], z["noise"]
    complete = z["converged"].all(1)
    hit = status[:, 0] == "hit"
    repair = (status[:, 0] == "miss") & (status[:, 1:] == "hit").any(1)
    rows, losses = {}, {}
    cases = np.flatnonzero(hit | repair)
    for key in selected:
        if key.startswith("values/"):
            continue
        act = selected[key]
        rows[key], losses[key] = evaluate(status, margin, clean, complete, act)
        rows[key]["cases"] = act[cases].tolist()
    contrasts = {}
    for key, loss in losses.items():
        if key == "direct/spread":
            continue
        delta = losses["direct/spread"]-loss
        comp = noise_contrast(delta, noise, complete, **cfg["bootstrap"])
        safe = all(rows["direct/spread"][k] >= rows[key][k] for k in ("retained", "repaired"))
        comp.update(eligible=bool(safe and comp["interval"][1] < 0), better=int((delta[complete] < 0).sum()),
                    worse=int((delta[complete] > 0).sum()))
        contrasts[key] = comp
    return dict(n=len(noise), matched=int(z["matched"].sum()), complete=int(complete.sum()),
                original_hits=int(hit.sum()), repairable=int(repair.sum()), cases=cases.tolist(),
                covered=complete[cases].tolist(), metrics=rows, vs=contrasts)

def run(out):
    import torch

    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    torch.set_num_threads(2)
    if cfg["budget"]["device"] not in torch.cuda.get_device_name():
        raise ValueError("unexpected device")
    folder, sampling, labels = map(Path, [cfg["history"], cfg["sampling"], cfg["labels"]])
    seeds = cfg["seeds"]
    freeze = read(folder/"freeze.json")
    files = {}
    for lock in [freeze["hashes"], read(sampling/"transfer.lock.json"), read(sampling/"lock.json")]:
        for path, previous in lock.items():
            if path not in files:
                files[path] = digest(Path(path))
            if files[path] != previous:
                raise ValueError(f"input differs {path}")
    for f in (out/"config.resolved.yaml", Path(__file__), Path(__file__).with_name("generated_grid.py"),
              sampling/"config.resolved.yaml", folder/"freeze.json", labels/"config.resolved.yaml"):
        files[str(f)] = digest(f)
    main = yaml.safe_load((sampling/"config.resolved.yaml").read_text())
    pairs = Path(yaml.safe_load((folder/"config.resolved.yaml").read_text())["training"])
    if files[str(pairs)] != digest(pairs):
        raise ValueError("history mismatch")
    with np.load(pairs) as data:
        keep = np.asarray(freeze["keep"])
        train = data["omega"][keep[data["band"][keep] == 7], 0]
        k = data["k"]
    sampler = BandSampler(k, support_index(k, parent_grid(9, boundary=True)), train,
                          dict(main["acquisition"], extra=24))
    with torch.no_grad():
        for seed in seeds:
            predict(out, cfg, seed, sampler, files)
    write(out/"plans.json", {s:digest(out/f"{s}_plans.npz") for s in seeds})
    for seed in seeds:
        src, path = out/f"{seed}_grid.npz", out/f"{seed}_plans.npz"
        if digest(src) != files[str(src)] or digest(path) != read(out/"plans.json")[str(seed)]:
            raise ValueError("changed measurement inputs")
        selected = actions(np.load(path), np.load(src)["omega"][:, 1:], cfg["rules"])
        np.savez_compressed(out/f"{seed}_actions.npz", **selected)
    write(out/"decisions.json", {s:digest(out/f"{s}_actions.npz") for s in seeds})
    metrics, primary = {}, {}
    for seed in seeds:
        path = out/f"{seed}_actions.npz"
        if digest(path) != read(out/"decisions.json")[str(seed)]:
            raise ValueError("changed decision")
        clean = screen(cfg, seed, files)
        grid = np.load(out/f"{seed}_grid.npz")
        np.savez_compressed(out/f"{seed}_reference.npz", clean=clean, **{
            key:grid[key] for key in grid if key not in ("omega", "k")})
        metrics[seed] = assess(grid, clean, np.load(path), cfg)
        primary[seed] = metrics[seed]["vs"][cfg["primary"]["control"]]
    write(out/"lock.json", files)
    write(out/"metrics.json", metrics)
    write(out/"results.json", primary)
    with (out/"history.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["seed", "arm", "regret", "retained", "repaired", "unresolved"])
        for seed, panel in metrics.items():
            for name, row in panel["metrics"].items():
                writer.writerow([seed, name, row["regret"], row["retained"], row["repaired"], row["unresolved"]])
    write(out/"run.meta.json", dict(seconds=perf_counter()-start, python=sys.executable, numpy=np.__version__,
                                    device=torch.cuda.get_device_name(), solver_calls=0))
    print("PASS", primary, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

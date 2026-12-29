"""Replay locked scores and separate interpolation from network evaluation."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from time import perf_counter
from types import SimpleNamespace

import numpy as np
import yaml

from .band_sampling import partners
from .frozen_control import contrast, interpolate_cpu
from .native_decisions import partial_decisions
from .online_parent import read, write
from .query_budget import interpolate
from .sampling_transfer import score_archive
from .spectral_replay import digest


def comparison(left, right, assigned, matched, tol):
    if (assigned.shape != matched.shape or matched.dtype != bool or left.ndim != 4
            or left.shape[2] != 3 or not np.issubdtype(assigned.dtype, np.integer)):
        raise ValueError("unaligned panel")
    result = contrast(left, right, assigned, tol)
    idx = np.arange(len(assigned))
    differing = (left.argmax(2) != right.argmax(2))[:, idx, assigned]
    result["single"] = np.argwhere(differing & matched[None]).tolist()
    result["executed"] = [i for i in result["assigned_changes"] if matched[i]]
    return result


def reconstruct(q, prior):
    grid = q["k"]
    reps = prior["reps"]
    support = prior["support"]
    opposite = partners(grid)
    np.testing.assert_array_equal(reps, np.flatnonzero(np.arange(len(grid)) <= opposite))
    geom = SimpleNamespace(reps=reps, support=support, opposite=opposite,
                           base=np.flatnonzero(np.isin(reps, support)))
    np.testing.assert_array_equal(q["plan68"][:, :52], q["plan"])
    np.testing.assert_array_equal(q["values68"][:, :52], q["parent"])
    inputs, errors = {}, {}
    for n in (52, 68):
        args = (q["plan68"][:, :n], q["values68"][:, :n])
        a = interpolate(geom, *args, grid)
        b = interpolate_cpu(geom, grid, *args).cuda()
        errors[n] = float((a-b).abs().max().item())
        inputs["adaptive"+str(n)] = a
        inputs["hybrid"+str(n)] = b
    return inputs, errors


def replay(out, name, band, q, parent_masks, prior, measured, frozen, base, net, spec, path, tol, archive):
    inputs, errors = reconstruct(q, prior)
    predicted = score_archive(base, net, spec, parent_masks, band, q["k"], inputs, path)
    data = {k:q[k] for k in ("target", "matched", "targets", "parent")}
    data["measured"] = measured
    plan = q.copy()
    results = {}
    for key, gpu in predicted.items():
        if "/adaptive" not in key:
            continue
        cpu = q["scores/"+key]
        hybrid = predicted[key.replace("/adaptive", "/hybrid")]
        pairs = {"cpu_gpu": (cpu, gpu), "cpu_hybrid": (cpu, hybrid), "hybrid_gpu": (hybrid, gpu)}
        data["cpu/"+key], data["gpu/"+key], data["hybrid/"+key] = cpu, gpu, hybrid
        if archive is not None:
            old = archive["scores/"+key]
            pairs["repeat"] = (old, gpu)
            data["repeat/"+key] = old
        results[key] = {k:comparison(a, b, q["target"], q["matched"], tol)
                        for k, (a, b) in pairs.items()}
        plan["initial/"+key] = gpu.mean(0).argmax(1)
    cpu_actions, _ = partial_decisions(q, measured)
    gpu_actions, _ = partial_decisions(plan, measured)
    changes = {}
    for key, cpu in cpu_actions.items():
        np.testing.assert_array_equal(cpu, frozen[key])
        data["cpu_action/"+key] = cpu
        data["gpu_action/"+key] = gpu_actions[key]
        changes[key] = np.flatnonzero(cpu != gpu_actions[key]).tolist()
    np.savez_compressed(out/f"{name}.npz", **data)
    print(name, errors, "changed actions", sum(map(len, changes.values())), flush=True)
    return dict(interpolation=errors, scores=results, changes=changes)


def run(out):
    import torch

    start = perf_counter()
    torch.set_num_threads(2)
    files = {}

    def check(f, expected=None):
        value = digest(f)
        if expected is not None and expected != value:
            raise ValueError(f"changed input {f}")
        files[str(f)] = value
        return f

    cfg = yaml.safe_load(check(out/"config.resolved.yaml").read_text())
    if (Path(sys.prefix).name != "meep_env" or torch.cuda.device_count() != 1
            or cfg["budget"]["device"] not in torch.cuda.get_device_name()):
        raise ValueError("unexpected device")
    a, b = Path(cfg["cpu"]), Path(cfg["native"])
    old = read(check(a/"lock.json", cfg["cpu_lock"]))
    decision = read(check(b/"decisions.json", cfg["native_lock"]))
    plans = read(check(b/"plans.json", decision["plans.json"]))
    locked = read(check(b/"lock.json", plans["lock.json"]))
    base = yaml.safe_load(check(b/"config.resolved.yaml", plans["config.resolved.yaml"]).read_text())
    archive = Path(base["archive"])
    root = Path(base["development"])
    for f in [Path(__file__), *[Path(__file__).with_name(k+".py") for k in
              ("band_sampling", "frozen_control", "query_budget", "sampling_transfer", "edit_pairs",
               "child_measurements", "child_transfer", "native_decisions")],
              Path("src/phc2d/models/band/edit_response.py"), Path("src/phc2d/models/band/sparse_spectrum.py")]:
        local = f.resolve().relative_to(Path.cwd())
        check(f, old.get(str(f), old.get(str(local), locked.get(str(f)))))
    net = read(check(root/"network.json", locked[str(root/"network.json")]))
    for fit in base["fits"]:
        for method in base["models"]:
            for seed in net["seeds"]:
                f = root/f"{'' if fit == 'original' else 'refit_'}{method}_{seed}.npz"
                check(f, locked[str(f)])
    tol = cfg["tolerance"]
    metrics = {}
    with torch.no_grad():
        for seed in cfg["seeds"]:
            path = a/f"{seed}_plan.npz"
            q = dict(np.load(check(path, old[str(path)])))
            actions = a/f"{seed}_actions.npz"
            frozen = dict(np.load(check(actions, old[str(actions)])))
            ref = archive/f"{seed}_plans.npz"
            orig = np.load(check(ref, old[str(ref)]))
            for k in ("plan68", "values68", "target", "matched", "targets", "k", "points/spread"):
                np.testing.assert_array_equal(q[k], orig[k])
            prior = Path(yaml.safe_load((a/"config.resolved.yaml").read_text())["feedback"])/"prior.npz"
            masks = Path(base["edits"])/str(seed)/"pool.npy"
            spec = dict(fits=["original"], methods=["siamese"])
            metrics[str(seed)] = replay(out, seed, 8, q, np.load(check(masks, old[str(masks)])),
                np.load(check(prior, old[str(prior)])), frozen["values/spread"], frozen,
                dict(base, targets={8:q["targets"]}), net, spec, path, tol, orig)
        pool = np.load(check(b/"masks.npy", plans["masks.npy"]))
        for band in cfg["bands"]:
            name = f"B{band}"
            def load(suffix, hashes):
                key = f"{name}_{suffix}.npz"
                return dict(np.load(check(b/key, hashes[key])))
            q = load("plan", plans)
            np.testing.assert_array_equal(q["targets"], base["targets"][band])
            spec = dict(fits=base["fits"], methods=base["models"])
            metrics[name] = replay(out, name, band, q, pool[q["ids"]], load("prior", plans),
                load("observations", decision)["observed"], load("actions", decision), base, net, spec,
                b/f"{name}_plan.npz", tol, None)
    write(out/"lock.json", files)
    write(out/"metrics.json", metrics)
    with (out/"history.csv").open("x", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(["panel", "method", "pair", "max_error", "above", "scores", "single", "executed"])
        for name, panel in metrics.items():
            for method, pairs in panel["scores"].items():
                for key, r in pairs.items():
                    w.writerow([name, method, key, r["max_error"], r["above"], r["scores"],
                                len(r["single"]), len(r["executed"])])
    write(out/"results.json", {name:dict(sha256=digest(out/f"{name}.npz"),
        changed=sum(map(len, m["changes"].values())), cross=all(v["cpu_gpu"]["passed"] for v in m["scores"].values()),
        repeat=all(v["repeat"]["passed"] for v in m["scores"].values()) if "repeat" in next(iter(m["scores"].values())) else None)
        for name, m in metrics.items()})
    write(out/"run.meta.json", dict(python=sys.executable, torch=torch.__version__, numpy=np.__version__,
        device=torch.cuda.get_device_name(), seconds=perf_counter()-start, solver_calls=0))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
"""Recompute the frozen two-branch control on CPU without modifying its CUDA protocol."""
from __future__ import annotations

import csv
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.models.band.edit_response import build_band_edit
from phc2d.models.band.sparse_spectrum import build_sparse_spectrum
from .band_sampling import BandSampler
from .edit_pairs import edit_scores
from .generated_queries import acquire, actions
from .online_parent import read, write
from .query_budget import expand
from .spectral_replay import digest


def interpolate_cpu(sampler, grid, points, values):
    """Use the archived expansion order and the original interpolation-only model."""
    import torch

    if not np.isfinite(values).all() or points.shape != values.shape[:2]:
        raise ValueError("incomplete measured spectra")
    result = torch.empty((len(points), len(grid), values.shape[-1]), dtype=torch.float32)
    unique, inverse = np.unique(points, axis=0, return_inverse=True)
    for j, ids in enumerate(unique):
        group = np.flatnonzero(inverse.reshape(-1)==j)
        support, cols = expand(sampler, ids)
        layer = build_sparse_spectrum(grid[support], grid, neighbors=8, width=8, scale=.01)
        result[group] = layer(torch.as_tensor(values[group][:,cols], dtype=torch.float32), interpolate_only=True)
    return result


def control_plan(masks, mother, grid, sampler, cfg, network, weights, band, targets):
    """Compute 52/68 ensemble scores and query locations before measuring edits."""
    import torch

    if len(network["seeds"]) != len(weights) or not weights:
        raise ValueError("missing checkpoint")
    plan = acquire(mother, grid, sampler, cfg)
    plan["targets"] = np.asarray(targets)
    def tensor(x):
        return torch.as_tensor(x, dtype=torch.float32)
    x, k, freq = tensor(masks).unsqueeze(2), tensor(grid), tensor(targets)
    lower = torch.full((len(x),), band-1)
    inputs = {n:interpolate_cpu(sampler, grid, plan["plan68"][:,:n], plan["values68"][:,:n])
              for n in (len(plan["plan"][0]),len(plan["plan68"][0]))}
    scores = {n:[] for n in inputs}
    for w in weights:
        model = build_band_edit(bands=network["num_bands"], width=network["width"], antisymmetric=False).eval()
        model.load_state_dict({name:tensor(w[name]) for name in model.state_dict()})
        for n, obs in inputs.items():
            y = edit_scores(model,"siamese",x,lower,k,obs,freq,tensor(w["scale"]),tensor(w["sigma"]))
            if not torch.isfinite(y).all():
                raise ValueError("nonfinite control score")
            scores[n].append(y.detach().numpy())
    for n, values in scores.items():
        key = "original/siamese/adaptive"+str(n)
        plan["scores/"+key] = np.stack(values)
        plan["initial/"+key] = plan["scores/"+key].mean(0).argmax(1)
    return plan


def contrast(cpu, gpu, assigned, tolerance):
    if (cpu.shape != gpu.shape or cpu.ndim != 4 or assigned.shape != (cpu.shape[1],)
            or not np.isfinite(cpu).all() or not np.isfinite(gpu).all()
            or np.any(assigned < 0) or np.any(assigned >= cpu.shape[-1])):
        raise ValueError("unaligned control comparison")
    err = np.abs(cpu.astype(float)-gpu.astype(float))
    idx = np.arange(len(assigned))
    a, b = cpu.mean(0), gpu.mean(0)
    changed = a.argmax(1) != b.argmax(1)
    gap = np.diff(np.sort(b[idx,:,assigned],axis=1)[:,-2:],axis=1).ravel()
    return dict(max_error=float(err.max()), above=int((err>tolerance).sum()), scores=int(err.size),
                changed=np.argwhere(changed).tolist(), assigned_changes=np.flatnonzero(changed[idx,assigned]).tolist(),
                ties=int((gap==0).sum()), smallest_gap=float(gap.min()), smallest_positive=float(gap[gap>0].min())
                if (gap>0).any() else None, passed=bool(not changed.any() and err.max()<=tolerance))


def run(out):
    import torch

    torch.set_num_threads(2)
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    archive, feedback = Path(cfg["archive"]), Path(cfg["feedback"])
    transfer = read(feedback/"transfer_freeze.json")
    if (cfg["device"]!="cpu" or transfer["control"]!=cfg["control"]
            or cfg["diagnostic"] not in transfer["guard_comparators"]):
        raise ValueError("control not frozen")
    files = {str(f):digest(f) for f in [Path(__file__),out/"config.resolved.yaml",feedback/"transfer_freeze.json",
        archive/"lock.json",archive/"plans.json",archive/"decisions.json",Path("src/phc2d/models/band/edit_response.py"),
        Path("src/phc2d/models/band/sparse_spectrum.py"),Path(__file__).with_name("edit_pairs.py")]}
    locked = read(archive/"lock.json")
    locked.update(transfer["digest"])
    def check(f, expected=None):
        files[str(f)] = digest(f)
        if files[str(f)] != (locked[str(f)] if expected is None else expected):
            raise ValueError(f"source changed {f}")
        return f
    for f in transfer["digest"]:
        if f.startswith("src/"):
            check(Path(f))
    old = yaml.safe_load(check(archive/"config.resolved.yaml").read_text())
    main = yaml.safe_load(check(Path(old["labels"])/"config.resolved.yaml").read_text())
    root = Path(main["development"])
    net = read(check(root/"network.json"))
    weights = [dict(np.load(check(root/f"siamese_{seed}.npz"))) for seed in net["seeds"]]
    prior = dict(np.load(check(feedback/"prior.npz")))
    params = {key:prior[key].item() for key in ("batch","noise","length","beta","residual_sd","separation")}
    params["extra"] = 68-old["queries"]["parent"]+int(prior["extra"])
    if cfg["seeds"] != old["seeds"]:
        raise ValueError("wrong panel")
    with torch.no_grad():
        for seed in cfg["seeds"]:
            folder = Path(old["generated"])/str(seed)
            masks = np.load(check(folder/"pool.npy"))
            rows = read(check(folder/"lock.json"))["rows"]
            for cell, row in zip(masks,rows,strict=True):
                if [sha256(x.tobytes()).hexdigest() for x in cell] != row["sha256"]:
                    raise ValueError("changed masks")
            z = np.load(check(archive/f"{seed}_grid.npz"))
            grid, omega = z["k"], z["omega"]
            sampler = BandSampler(grid,prior["support"],prior["history"],params)
            plan = control_plan(masks,omega[:,0],grid,sampler,old,net,weights,net["band"],main["targets"][net["band"]])
            plan.update(target=z["target"],matched=z["matched"])
            np.savez_compressed(out/f"{seed}_plan.npz",**plan)
            print("locked",seed,flush=True)
    write(out/"plans.json",{s:digest(out/f"{s}_plan.npz") for s in cfg["seeds"]})
    for seed in cfg["seeds"]:
        plan = dict(np.load(check(out/f"{seed}_plan.npz",read(out/"plans.json")[str(seed)])))
        z = np.load(check(archive/f"{seed}_grid.npz"))
        chosen = actions(plan,z["omega"][:,1:],["spread"])
        np.savez_compressed(out/f"{seed}_actions.npz",**chosen)
    write(out/"decisions.json",{s:digest(out/f"{s}_actions.npz") for s in cfg["seeds"]})
    metrics = {}
    for seed in cfg["seeds"]:
        key = str(seed)
        original = np.load(check(archive/f"{seed}_plans.npz",read(archive/"plans.json")[key]))
        chosen = np.load(check(archive/f"{seed}_actions.npz",read(archive/"decisions.json")[key]))
        cpu = np.load(check(out/f"{seed}_plan.npz",read(out/"plans.json")[key]))
        now = np.load(check(out/f"{seed}_actions.npz",read(out/"decisions.json")[key]))
        checks = ["plan","plan68","parent","values68","targets","target","matched","points/spread"]
        for name in checks:
            np.testing.assert_array_equal(cpu[name],original[name])
        np.testing.assert_array_equal(now["values/spread"],chosen["values/spread"])
        gpu = {}
        results = {}
        for n in ("52","68"):
            name = "scores/original/siamese/adaptive"+n
            gpu[name] = original[name]
            results[n] = contrast(cpu[name],gpu[name],cpu["target"],cfg["tolerance"])
        diff = {}
        for name in ("original/siamese/adaptive52",cfg["control"],cfg["diagnostic"],"direct/spread"):
            gpu[name] = chosen[name]
            diff[name] = np.flatnonzero(now[name]!=gpu[name]).tolist()
        np.savez_compressed(out/f"{seed}_gpu.npz",**gpu)
        metrics[seed] = dict(comparisons=results, changed=diff, rows=len(cpu["target"]),
                             passed=all(v["passed"] for v in results.values()) and not any(diff.values()))
    write(out/"lock.json",files)
    write(out/"metrics.json",metrics)
    write(out/"results.json",{s:m["passed"] for s,m in metrics.items()})
    with (out/"history.csv").open("x",newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed","budget","max_error","above","changed","assigned_changes","ties"])
        for s,m in metrics.items():
            for n,v in m["comparisons"].items():
                w.writerow([s,n,v["max_error"],v["above"],len(v["changed"]),len(v["assigned_changes"]),v["ties"]])
    write(out/"run.meta.json",dict(seconds=perf_counter()-start,python=sys.executable,numpy=np.__version__,
                                   torch=torch.__version__,device="cpu",solver_calls=0))
    print("finished",read(out/"results.json"),flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

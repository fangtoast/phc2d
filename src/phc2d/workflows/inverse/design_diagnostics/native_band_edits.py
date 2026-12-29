"""Lock band-conditioned generated edits and measure only selected child locations."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from multiprocessing import get_context
import os
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.inverse.local_edits import matched_boundaries
from phc2d.models.band.edit_response import build_band_edit
from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .edit_pairs import child_endpoint, edit_scores
from .frozen_control import interpolate_cpu
from .generated_queries import acquire
from .online_parent import read, solve_part, write
from .spectral_replay import digest, support_index


def balanced_offsets(total, seed, pairs):
    if not 0 < pairs <= total//2:
        raise ValueError("insufficient noise offsets")
    rng = np.random.default_rng(seed)
    groups = [rng.choice(np.arange(j,total,2), pairs, replace=False) for j in (0,1)]
    return np.stack(groups,axis=1).ravel().tolist()


def mask_id(x):
    return sha256(np.ascontiguousarray(x,dtype=np.uint8).tobytes()).hexdigest()


def build_roster(cfg, protocol, offsets, check):
    rows, masks = [], []
    for arm in cfg["generators"]:
        base = Path(cfg["parents"])/arm
        sample = base/"samples"
        meta = read(check(sample/"manifest.json"))
        if (meta["training_seed"] != cfg["training_seed"] or meta["seed"] != protocol["sampling_seed"]
                or meta["noise_ids"] != list(range(protocol["noise_count"]))):
            raise ValueError("changed sampling manifest")
        lookup = {}
        for folder in [base/"paired", *sorted(base.glob("wave[0-9][0-9]"))]:
            for j, item in enumerate(read(check(folder/"manifest.json"))):
                key = item["lower_band"],item["frequency"],item["noise_offset"]
                if key in lookup:
                    raise ValueError("duplicate generated parent")
                lookup[key] = item["sha256"],folder/f"mpb/out/cell_{j}"
        for band, targets in cfg["targets"].items():
            for col, freq in enumerate(targets):
                item, = [v for v in meta["conditions"] if v["condition"]==dict(lower_band=band,frequency=freq)]
                cells = np.load(check(sample/item["file"],item["sha256"]))["binary_mask"]
                for i in offsets:
                    x = cells[i]
                    expected, folder = lookup[band,freq,i]
                    if x.dtype != np.uint8 or mask_id(x) != expected:
                        raise ValueError("generated cell mismatch")
                    add = (i%2==0)==protocol["add_on_even_offset"]
                    edits = matched_boundaries(x,protocol["pixels"],add=add)
                    triplet = np.stack([x]+([v[0] for v in edits] if edits else [x,x])).astype(np.uint8)
                    if edits and any(np.count_nonzero(x!=v)!=protocol["pixels"] for v in triplet[1:]):
                        raise ValueError("invalid edit size")
                    rows.append(dict(generator=arm,band=band,target=col,frequency=freq,noise=i,add=add,
                                     matched=bool(edits),source=str(folder),sha256=list(map(mask_id,triplet))))
                    masks.append(triplet)
    return rows, np.stack(masks)


def controls(plan, grid, masks, sampler, band, cfg, check):
    """Separate CPU parent-only controls, using only the locked measured spectra."""
    import torch

    root = Path(cfg["development"])
    net = read(check(root/"network.json"))
    def tensor(x):
        return torch.as_tensor(x,dtype=torch.float32)
    obs = {n:interpolate_cpu(sampler,grid,plan["plan68"][:,:n],plan["values68"][:,:n]) for n in (52,68)}
    x = tensor(masks).unsqueeze(2)
    lower = torch.full((len(x),),band-1)
    targets = tensor(cfg["targets"][band])
    for fit in cfg["fits"]:
        prefix = "" if fit=="original" else "refit_"
        for method in cfg["models"]:
            scores = {n:[] for n in obs}
            for seed in net["seeds"]:
                model = build_band_edit(bands=net["num_bands"],width=net["width"],
                                        antisymmetric=method=="response").eval()
                with np.load(check(root/f"{prefix}{method}_{seed}.npz")) as w:
                    model.load_state_dict({key:tensor(w[key]) for key in model.state_dict()})
                    for n,v in obs.items():
                        pred = edit_scores(model,method,x,lower,tensor(grid),v,targets,tensor(w["scale"]),tensor(w["sigma"]))
                        if not torch.isfinite(pred).all():
                            raise ValueError("nonfinite scores")
                        scores[n].append(pred.detach().numpy())
            for n,v in scores.items():
                key = f"{fit}/{method}/adaptive{n}"
                plan["scores/"+key] = np.stack(v)
                plan["initial/"+key] = np.mean(v,axis=0).argmax(1)


def prepare(out,cfg):
    import torch
    torch.set_num_threads(2)
    archive, dev, other = [Path(cfg[k]) for k in ("archive","development","other")]
    expected = read(archive/"lock.json")
    expected.update(read(Path(cfg["transfer"])/"lock.json"))
    expected.update(read(archive/f'{cfg["training_seed"]}_inputs.json'))
    files = {}
    def check(path, sha=None):
        key = str(path)
        saved = expected.get(key) if sha is None else sha
        files[key] = digest(path)
        if saved is not None and files[key] != saved:
            raise ValueError(f"changed file {key}")
        return path
    for f in [out/"config.resolved.yaml",Path(__file__),Path("src/phc2d/inverse/local_edits.py"),
              Path("src/phc2d/solvers/full_cell.py"),archive/"lock.json",Path(cfg["transfer"])/"lock.json"]:
        check(f)
    for mod in ("frozen_control","generated_queries","band_sampling","online_parent","child_locations","edit_pairs"):
        check(Path(__file__).with_name(mod+".py"))
    old = yaml.safe_load(check(archive/"config.resolved.yaml").read_text())
    spec = yaml.safe_load(check(Path(cfg["edits"])/"config.resolved.yaml").read_text())
    if spec["parent_run"] != cfg["parents"] or spec["training_seeds"][0] != cfg["training_seed"]:
        raise ValueError("unexpected parent cohort")
    offsets = balanced_offsets(spec["noise_count"], **cfg["sample"])
    write(out/"sample.json",dict(offsets=offsets,seed=cfg["training_seed"]))
    rows,masks = build_roster(cfg,spec,offsets,check)
    write(out/"roster.json",rows)
    np.save(out/"masks.npy",masks)
    print("roster",len(rows),offsets,flush=True)
    train = np.load(check(dev/"pairs.npz"))
    audit = {}
    for name,bank in [("history_development",train["x"]),("086",np.load(check(dev/"choices.npy"))),
                      ("102",np.load(check(other/"choices.npy"))),
                      *[(str(s),np.load(check(Path(cfg["edits"])/str(s)/"pool.npy"))) for s in old["seeds"]]]:
        known = {mask_id(v) for v in bank.reshape(-1,*masks.shape[-2:])}
        audit[name] = [[i,j] for i,r in enumerate(rows) for j,h in enumerate(r["sha256"]) if h in known]
    write(out/"overlap.json",audit)
    if any(audit.values()):
        raise ValueError("inspect existing solves before acquiring")
    keep = np.array(read(check(Path(old["history"])/"freeze.json"))["keep"])
    grid = train["k"]
    coords = np.load(check(dev/"aligned.npz"))["k"]
    np.testing.assert_array_equal(coords.astype(np.float32),grid)
    np.save(out/"k.npy",coords)
    support = support_index(grid,parent_grid(9,boundary=True))
    params = yaml.safe_load(check(Path(old["sampling"])/"config.resolved.yaml").read_text())["acquisition"]
    for band,targets in cfg["targets"].items():
        ids = np.array([i for i,r in enumerate(rows) if r["band"]==band])
        data = []
        for i in ids:
            folder = Path(rows[i]["source"])
            for name in ("identity.json","refinement.json","refined_spectrum.npz"):
                check(folder/name)
            ident = read(folder/"identity.json")
            if ident["base_resolution"]!=cfg["solver"]["resolution"] or ident["frequency"]!=rows[i]["frequency"]:
                raise ValueError("parent resolution or frequency changed")
            data.append(child_endpoint(folder,masks[i,0],coords,band))
        omega,edges,error,converged = map(np.asarray,zip(*data))
        selected = keep[train["band"][keep]==band-1]
        history = train["omega"][selected,0]
        sampler = BandSampler(grid,support,history,dict(params,extra=24))
        plan = acquire(omega.astype(np.float32),grid,sampler,cfg)
        plan.update(targets=np.array(targets),ids=ids,target=np.array([rows[i]["target"] for i in ids]),
                    matched=np.array([rows[i]["matched"] for i in ids]),noise=np.array([rows[i]["noise"] for i in ids]))
        with torch.no_grad():
            controls(plan,grid,masks[ids],sampler,band,cfg,check)
        np.savez_compressed(out/f"B{band}_prior.npz",history=history,ids=selected,support=support,reps=sampler.reps,**params)
        np.savez_compressed(out/f"B{band}_parent.npz",edges=edges,error=error,converged=converged,omega=omega)
        np.savez_compressed(out/f"B{band}_plan.npz",**plan)
        print("B",band,"planned",len(ids),len(history),flush=True)
    write(out/"lock.json",files)
    write(out/"plans.json",{f.name:digest(f) for f in out.iterdir() if f.suffix in (".npz",".npy",".json",".yaml")})


def tasks(rows,plans):
    """Combine repeated locations only if both mask and absolute grid index agree."""
    jobs = {}
    for band,plan in plans.items():
        for i,pts,matched in zip(plan["ids"],plan["points/spread"],plan["matched"],strict=True):
            row = rows[i]
            if row["band"]!=band or row["matched"]!=matched or len(set(pts))!=len(pts):
                raise ValueError("misaligned query")
            if not matched:
                continue
            for j in (1,2):
                h = row["sha256"][j]
                job = jobs.setdefault(h,dict(row=int(i),arm=j,ids=[]))
                job["ids"].extend(int(k) for k in pts if k not in job["ids"])
    return jobs


def measure(out,cfg):
    for name,v in read(out/"plans.json").items():
        if digest(out/name)!=v:
            raise ValueError(f"changed plan input {name}")
    rows = read(out/"roster.json")
    masks = np.load(out/"masks.npy")
    grid = np.load(out/"k.npy")
    plans = {band:dict(np.load(out/f"B{band}_plan.npz")) for band in cfg["targets"]}
    jobs = tasks(rows,plans)
    settings = cfg["solver"]
    n = sum(len(r["ids"]) for r in jobs.values())
    if n+4>cfg["budget"]["max_points"]:
        raise ValueError("over budget")
    write(out/"jobs.json",jobs)
    print("locked",len(jobs),"children",n,"points",flush=True)
    start = perf_counter()
    with ProcessPoolExecutor(settings["workers"],mp_context=get_context("spawn")) as pool:
        tests = []
        for b,plan in plans.items():
            for j in range(2):
                pos = np.flatnonzero(plan["target"]==j)[0]
                ix = plan["plan"][pos,:1]
                cell = masks[plan["ids"][pos],0]
                tests.append((b,plan["parent"][pos,0],pool.submit(solve_part,cell,grid[ix],settings["resolution"])))
        audit = []
        for b,target,future in tests:
            freq,cpu,_ = future.result()
            diff = float(np.max(abs(freq[0,b-1:b+1]-target)))
            audit.append(dict(band=b,cpu=cpu,error=diff,values=freq[0].tolist()))
        write(out/"calibration.json",audit)
        if not all(np.isfinite(r["error"]) and r["error"]<=settings["tolerance"] for r in audit):
            raise ValueError("failed calibration")
        print("calibration",max(x["error"] for x in audit),flush=True)
        queue = list(jobs.items())
        for start_id in range(0,len(queue),settings["workers"]):
            batch = {}
            for h,r in queue[start_id:start_id+settings["workers"]]:
                x = masks[r["row"],r["arm"]]
                if mask_id(x)!=h or (out/f"{h}.npz").exists():
                    raise ValueError("wrong or already measured mask")
                batch[h] = pool.submit(solve_part,x,grid[r["ids"]],settings["resolution"])
            for h,f in batch.items():
                bands,cpu,info = f.result()
                if not np.isfinite(bands).all() or len(bands)!=len(jobs[h]["ids"]) or info["grid_sha256"]!=h:
                    raise ValueError("incomplete measurement")
                np.savez_compressed(out/f"{h}.npz",ids=jobs[h]["ids"],bands=bands,cpu=cpu,mask=h)
            print(start_id+len(batch),"of",len(queue),round(perf_counter()-start,2),flush=True)
    write(out/"measurements.json",{h:digest(out/f"{h}.npz") for h in jobs})
    write(out/"run.meta.json",dict(python=sys.executable,numpy=np.__version__,points=n,calibration=len(tests),
                                   seconds=perf_counter()-start,workers=settings["workers"]))
    print("PASS sparse measurement",n,flush=True)


if __name__ == "__main__":
    if (not sys.platform.startswith("linux") or Path(sys.prefix).name!="meep_env"
            or any(os.environ.get(k)!="1" for k in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"))):
        raise RuntimeError("expected WSL Ubuntu meep_env single-thread workers")
    folder = Path(sys.argv[1])
    config = yaml.safe_load((folder/"config.resolved.yaml").read_text())
    if sys.argv[2]=="plan":
        prepare(folder,config)
    elif sys.argv[2]=="measure":
        measure(folder,config)
    else:
        raise ValueError("expected plan or measure")

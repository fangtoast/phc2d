"""Local batch validation of all remaining opposite-sign edits from 145."""
import csv
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter, time

import numpy as np
import yaml

from .edit_direction import digest, verify
from .edit_pairs import child_endpoint
from .online_parent import read, write


def batches(ids, seed, size):
    """Randomize intact families once, omitting only the existing 147 spectrum."""
    ids = np.asarray(ids)
    if (ids.ndim != 1 or sorted(ids.tolist()) != [i for i in range(32) if i not in (2,11,18)]
            or not 1 <= size <= 4):
        raise ValueError("unexpected family set or batch size")
    order = np.random.default_rng(seed).permutation(ids)
    return [[(int(i),a) for i in order[j:j+size] for a in (3,4) if (i,a)!=(9,3)]
            for j in range(0,len(order),size)]


def allowance(spent, budget):
    if not np.isfinite(spent) or spent < 0:
        raise ValueError("invalid elapsed time")
    seconds = min(budget["per_mask_minutes"]*60, int(budget["local_minutes"]*60-spent)-20)
    if seconds < 60:
        raise ValueError("local budget exhausted")
    return seconds


def verify_cell(folder, mask, k, observed, cfg):
    identity = read(folder/"identity.json")
    for key in ("base_resolution","resolution_levels","grid_sides","fine_sampling_gate","tolerance"):
        if identity[key] != cfg["solver"][key]:
            raise ValueError(f"unexpected {key}")
    if identity["frequency"] != .8:
        raise ValueError("unexpected check frequency")
    y, edges, error, converged = child_endpoint(folder,mask,k,8)
    if y.shape != (8,2) or not np.isfinite([*edges,error,*y.ravel()]).all() or error<0:
        raise ValueError("incomplete spectrum")
    deviation = float(np.abs(y-observed).max())
    if not np.isfinite(deviation) or deviation > cfg["same_point_tolerance"]:
        raise ValueError("eight-point check failed")
    margins = [min(t-edges[0],edges[1]-t) for t in cfg["targets"]]
    status = ["unresolved" if not converged or abs(m)<=error else "hit" if m>0 else "miss" for m in margins]
    if (status[1]=="hit") != read(folder/"refinement.json")["target_hit"]:
        raise ValueError("target mismatch")
    return dict(edges=list(edges),error=error,converged=converged,margins=margins,status=status,
                max_difference=deviation, hashes={name:digest(folder/name)
                for name in ("identity.json","refinement.json","refined_spectrum.npz")})


def freeze(out, cfg):
    locks = dict(cfg["locks"])
    verify(locks)
    for f in (out/"config.resolved.yaml",Path(__file__),Path(__file__).with_name("edit_pairs.py"),
              Path(__file__).with_name("online_parent.py"),Path(__file__).with_name("edit_direction.py")):
        locks[str(f.resolve().relative_to(Path.cwd()))] = digest(f)
    root = Path(cfg["source"])
    x = dict(np.load(root/"transfer.npz"))
    q = dict(np.load(root/"design.npz"))
    old = dict(np.load(cfg["original"]))
    equal = np.testing.assert_array_equal
    equal(old["edges"], x["edges"])
    equal(old["error"], x["error"])
    equal(old["converged"].all(1), x["valid"])
    equal(x["ids"],q["ids"])
    equal(x["masks"][x["ids"]],q["cells"][:,:3])
    equal(x["new_masks"],q["cells"][:,3:])
    equal(old["k"][x["points"][x["ids"]]],q["k"])
    equal(x["targets"],np.tile(cfg["targets"],(32,1)))
    with (root/"history.csv").open(newline="") as f:
        rows=list(csv.DictReader(f))
    rules=read(root/"results.json")["sparse"]["methods"]
    if len(rows)!=64 or len(rules)!=10:
        raise ValueError("invalid decisions")
    for j,r in enumerate(rows):
        i=j//2
        valid=i in x["ids"]
        if (int(r["family"])!=i or float(r["target"])!=cfg["targets"][j%2]
                or bool(int(r["matched"]))!=valid
                or any(int(r[k]) not in range(5 if valid else 3) for k in rules)):
            raise ValueError("invalid locked action")
    seen={sha256(c.tobytes()).hexdigest() for c in x["masks"].reshape(-1,64,64)}
    if len(seen)!=96:
        raise ValueError("duplicate source cell")
    lookup={int(i):j for j,i in enumerate(x["ids"])}
    j=lookup[9]
    prior=verify_cell(Path(cfg["previous"])/"arm3",x["new_masks"][j,0],q["k"][j],x["reverse"][j,0],cfg)
    seen.add(sha256(x["new_masks"][j,0].tobytes()).hexdigest())
    schedule=[]
    for block in batches(x["ids"],cfg["order_seed"],cfg["budget"]["families_per_batch"]):
        entries=[]
        for i,a in block:
            j=lookup[i]
            cell=x["new_masks"][j,a-3]
            h=sha256(cell.tobytes()).hexdigest()
            change=cell.astype(int)-x["masks"][i,0]
            if (h in seen or abs(change).sum()!=x["sizes"][i]
                    or change.sum()!=x["sizes"][i]*(-1 if x["add"][i] else 1)):
                raise ValueError("repeated or changed edit")
            seen.add(h)
            path=out/f"mask_{i}_{a}.npy"
            with path.open("xb") as f:
                np.save(f,cell)
            locks[str(path)]=digest(path)
            entries.append(dict(family=i,arm=a,row=j,sha256=h))
        schedule.append(entries)
    if len(seen)!=154 or sum(map(len,schedule))!=cfg["budget"]["max_new"]:
        raise ValueError("coverage or budget mismatch")
    write(out/"schedule.json",dict(batches=schedule,reused=prior))
    locks[str(out/"schedule.json")]=digest(out/"schedule.json")
    write(out/"lock.json",locks)
    print("PASS 154 unique cells, 96 prior, 1 reused, 57 new",digest(out/"lock.json"))


def start(out, cfg, number, expected):
    if digest(out/"lock.json") != expected:
        raise ValueError("unrecognized input lock")
    locks=read(out/"lock.json")
    verify(locks)
    schedule=read(out/"schedule.json")["batches"]
    if number not in range(len(schedule)) or (out/"STOP.json").exists() or (out/"PAUSE").exists():
        raise ValueError("unknown batch or stopped")
    spent=0.
    for b in range(number):
        previous=read(out/f"done_{b}.json")
        if previous["lock"]!=expected or len(previous["rows"])!=len(schedule[b]):
            raise ValueError("incomplete predecessor")
        for entry,row in zip(schedule[b],previous["rows"],strict=True):
            i,a=entry["family"],entry["arm"]
            if row["input"]!=entry or read(out/f"check_{i}_{a}.json")!=row:
                raise ValueError("changed predecessor")
            verify({str(out/f"cell_{i}_{a}"/k):v for k,v in row["output"]["hashes"].items()})
            spent+=row["seconds"]
    for b in range(number,len(schedule)):
        if any((out/f"{key}_{b}.json").exists() for key in ("start","done")):
            raise ValueError("already started")
    write(out/f"start_{number}.json",dict(lock=expected,pid=os.getpid(),time=time(),spent=spent))
    try:
        x=dict(np.load(Path(cfg["source"])/"transfer.npz"))
        q=dict(np.load(Path(cfg["source"])/"design.npz"))
        results=[]
        for entry in schedule[number]:
            i,a,j=entry["family"],entry["arm"],entry["row"]
            if (out/"PAUSE").exists() or (out/"STOP.json").exists():
                raise RuntimeError("paused before new cell")
            dest=out/f"cell_{i}_{a}"
            path=out/f"mask_{i}_{a}.npy"
            if dest.exists() or digest(path)!=locks[str(path)] or digest(out/"lock.json")!=expected:
                raise ValueError("existing or changed input")
            verify(locks)
            seconds=allowance(spent,cfg["budget"])
            cmd=["timeout","-k","10s",str(seconds)+"s",sys.executable,"-u","-m",
                 "phc2d.replay.generated_masks","refine","--mask",str(path),"--output",str(dest),
                 "--lower-band","8","--frequency","0.80","--base-resolution","128",
                 "--resolution-levels","160","192","--grid-sides","9","17","25","33",
                 "--fine-sampling-gate","--parallel-grids","--k-workers","4"]
            print("Starting",number,i,a,time(),flush=True)
            tick=perf_counter()
            with (out/f"cell_{i}_{a}.log").open("x") as f:
                subprocess.run(cmd,check=True,stdout=f,stderr=subprocess.STDOUT)
            info=verify_cell(dest,np.load(path),q["k"][j],x["reverse"][j,a-3],cfg)
            row=dict(input=entry,output=info,seconds=perf_counter()-tick)
            spent+=row["seconds"]
            write(out/f"check_{i}_{a}.json",row)
            results.append(row)
            print("Verified",i,a,info["status"],spent,flush=True)
        verify(locks)
        write(out/f"done_{number}.json",dict(lock=expected,spent=spent,rows=results))
        print("PASS batch",number,len(results),"cells",flush=True)
    except BaseException as exc:
        write(out/"STOP.json",dict(batch=number,reason=repr(exc),time=time()))
        raise


if __name__=="__main__":
    if Path(sys.prefix).name!="meep_env" or not __debug__:
        raise RuntimeError("use Ubuntu meep_env with assertions")
    out=Path(sys.argv[1])
    cfg=yaml.safe_load((out/"config.resolved.yaml").read_bytes())
    if sys.argv[2]=="freeze":
        freeze(out,cfg)
    elif sys.argv[2]=="start":
        start(out,cfg,int(sys.argv[3]),sys.argv[4])
    else:
        raise ValueError("unknown phase")

"""Local-only selection of paired checks before accessing dense child endpoints."""
from pathlib import Path
import sys

import numpy as np
import yaml

from .native_band_edits import mask_id
from .online_parent import read, write
from .spectral_replay import digest


def select(ids, matched, status, skip, scores, direct, control):
    if not np.isfinite(scores).all() or len(np.unique(ids)) != len(ids):
        raise ValueError("bad candidates")
    delta = scores[:,0]-scores[:,1:].max(1)
    if (skip & (~matched | (delta < 0) | (direct != 0))).any():
        raise ValueError("skip rule did not reproduce direct decision")

    def first(valid, key):
        if not valid.any():
            raise ValueError("empty diagnostic group")
        return min(np.flatnonzero(valid), key=lambda i: (key[i], ids[i]))

    candidates = matched & (status=="miss") & (scores[:,1:].max(1)>0)
    skipped = first(skip, delta)
    disputed = matched & (status=="hit") & (direct>0) & (control>0) & (direct!=control)
    different = first(disputed, -np.abs(scores[:,1]-scores[:,2]))
    result = [(int(ids[j]),"repair") for j in np.flatnonzero(candidates)]
    result += [(int(ids[skipped]),"skip"),(int(ids[different]),"ranking")]
    if len({i for i,_ in result}) != len(result):
        raise ValueError("overlapping selection")
    return result


def stage(out):
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    src = Path(cfg["source"])
    def check(path, want):
        if digest(path)!=want:
            raise ValueError(f"input changed: {path}")
    for f,h in cfg["locks"].items():
        check(src/f,h)
    template = Path(cfg["template"])
    check(template,cfg["template_sha"])
    check(Path("src/phc2d/replay/generated_masks.py"),cfg["solver_sha"])
    source = read(src/"skip_results.json")
    for name,key in (("decisions","decisions"),("freeze","freeze"),("skip_metrics","metrics")):
        check(src/(name+".json"),source[key])
    for lock in ("decisions","plans"):
        for f,h in read(src/(lock+".json")).items():
            check(src/f,h)
    masks, roster = np.load(src/"masks.npy"),read(src/"roster.json")
    groups = []
    for b in (2,3):
        prefix = f"B{b}_"
        def load(name):
            return dict(np.load(src/(prefix+name+".npz")))
        check(src/(prefix+"gate.npz"),read(src/"freeze.json")[(src/(prefix+"gate.npz")).as_posix()])
        q,act,ref,obs,gate = map(load, ("plan","actions","parent","observations","gate"))
        margin = np.minimum(obs["targets"]-ref["edges"][:,0],ref["edges"][:,1]-obs["targets"])
        valid = ref["converged"] & (np.abs(margin)>ref["error"])
        status = np.where(valid,np.where(margin>0,"hit","miss"),"unresolved")
        picks = select(q["ids"],q["matched"],status,gate["skip"],obs["scores"],
                       act["direct/spread"],act[cfg["control"]])
        for i,reason in picks:
            j, = np.flatnonzero(q["ids"]==i)
            if roster[i]["band"]!=b or not roster[i]["matched"]:
                raise ValueError("inconsistent band or invalid pair")
            groups.append(dict(index=i,reason=reason,band=b,status=str(status[j]),
                               scores=obs["scores"][j].tolist(),direct=int(act["direct/spread"][j]),
                               control=int(act[cfg["control"]][j])))
    if len(groups)!=8 or len({g["index"] for g in groups})!=8:
        raise ValueError("unexpected size or repeated row")
    entries, cells = [], []
    for group in groups:
        i = group["index"]
        row = roster[i]
        for action in (1,2):
            x = masks[i,action]
            h = mask_id(x)
            if h!=row["sha256"][action] or h not in read(src/"measurements.json"):
                raise ValueError("changed cell")
            cells.append(x)
            entries.append(dict(index=i,action=action,lower_band=row["band"],frequency=row["frequency"],
                                noise=row["noise"],sha256=h))
    if len({r["sha256"] for r in entries})!=16:
        raise ValueError("nonunique masks")
    dest = out/"paired"
    dest.mkdir()
    write(out/"selection.json",groups)
    write(dest/"manifest.json",entries)
    np.save(dest/"masks.npy",np.stack(cells))
    (dest/"batch.py").write_bytes(template.read_bytes())
    (dest/"config.resolved.yaml").write_bytes((out/"config.resolved.yaml").read_bytes())
    for r,x in zip(read(dest/"manifest.json"),np.load(dest/"masks.npy"),strict=True):
        if mask_id(x)!=r["sha256"]:
            raise ValueError("serialization mismatch")
    write(out/"preflight.json",dict(stage="prepared_locally",submitted=False, budget=cfg["budget"],
        hashes={p.relative_to(out).as_posix():digest(p) for p in [out/"selection.json",*sorted(dest.iterdir())]},
        code=digest(Path(__file__)),source_lock=digest(src/"skip_results.json")))
    print("Prepared locally", [(r["index"],r["reason"]) for r in groups])


if __name__=="__main__":
    stage(Path(sys.argv[1]))

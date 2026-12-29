"""Prospective test on new sparse child queries of previously generated B2/B3 parents."""
from pathlib import Path
import os
import sys

import numpy as np
import yaml

from . import native_band_edits as native
from . import native_decisions
from .first_child_point import measure, orders
from .online_parent import read, write
from .parent_skip import evaluate, gate
from .spectral_replay import digest


def signatures(masks):
    """Necessary condition for square dihedral equivalence under pixel translations."""
    x = masks.reshape(-1, 64, 64)
    if not np.isin(x, [0,1]).all():
        raise ValueError("non-binary masks")
    a, b = np.sort(x.sum(1), axis=1), np.sort(x.sum(2), axis=1)
    return [np.concatenate(sorted((u,v), key=tuple)).astype(np.uint8).tobytes()
            for u,v in zip(a,b,strict=True)]


def exclude_overlap(masks, matched, banks):
    active = np.column_stack([np.ones(len(matched), bool), matched, matched])
    keys = signatures(masks[active])
    unique = set(keys)
    if len(keys) != len(unique):
        raise ValueError("inspect repeated panel signatures")
    result = {}
    for name, bank in banks.items():
        if unique.intersection(bank):
            raise ValueError(f"check possible symmetry with {name}")
        result[name] = len(bank)
    return dict(checked=len(keys), banks=result)


def freeze_panel(q, masks):
    n = len(masks)
    x = dict(plan=q["plan"], points=q["points/spread"], parent=q["parent"],
             targets=q["targets"][q["target"]][:,None], matched=q["matched"])
    decision = gate(masks, **x)
    delta = masks[:,1:].astype(int)-masks[:,:1].astype(int)
    expected = np.repeat((8*x["matched"])[:,None], 2, axis=1)
    np.testing.assert_array_equal(abs(delta).sum((2,3)), expected)
    np.testing.assert_array_equal(decision["add"], x["matched"] & (q["noise"]%2==0))
    np.testing.assert_array_equal(decision["remove"], x["matched"] & (q["noise"]%2==1))
    first = orders(x["plan"], x["parent"], x["targets"], x["points"], decision["add"])
    return dict(**x, **decision, first=first["direction"], noise=q["noise"], clean=np.ones((n,3),bool))


def freeze(out, cfg):
    old = Path(cfg["previous"])
    extra = {old/name:h for name,h in cfg["locks"].items()}
    third = Path(cfg["edits"])/"20262383/pool.npy"
    extra[third] = cfg["third_pool"]
    for path,h in extra.items():
        if digest(path)!=h:
            raise ValueError(f"changed bank: {path}")
    prev = set(read(old/"sample.json")["offsets"])
    sample = native.balanced_offsets(64, **cfg["sample"])
    if prev.intersection(sample) or len(set(sample)) != 16:
        raise ValueError("expected sixteen new offsets")
    native.prepare(out,cfg)
    roster = read(out/"roster.json")
    masks = np.load(out/"masks.npy")
    if len(roster)!=128 or masks.shape!=(128,3,64,64):
        raise ValueError("expected 128 requests")
    with np.load(old/"bank_signatures.npz") as f:
        banks = {k:list(map(bytes,f[k])) for k in f.files}
    if len(banks)!=5:
        raise ValueError("incomplete historical audit")
    banks.update(previous=signatures(np.load(old/"masks.npy")),third=signatures(np.load(third)))
    audit = exclude_overlap(masks,np.array([r["matched"] for r in roster]),banks)
    write(out/"symmetry.json",audit)
    files = [out/"symmetry.json", out/"plans.json", Path(__file__)]
    for name in ("native_decisions","parent_skip","first_child_point","child_stopping","generated_spectra",
                 "child_transfer","child_measurements","screen_decisions"):
        files.append(Path(__file__).with_name(name+".py"))
    for b in cfg["targets"]:
        q = dict(np.load(out/f"B{b}_plan.npz"))
        np.testing.assert_array_equal(q["noise"], np.tile(sample,4))
        panel = freeze_panel(q,masks[q["ids"]])
        path = out/f"B{b}_gate.npz"
        with path.open("xb") as f:
            np.savez_compressed(f, **panel)
        files.append(path)
    write(out/"freeze.json",{str(p):digest(p) for p in [*files,*extra]})
    print("frozen",audit["checked"],"unique triplet members")


def verify(out):
    for path,h in read(out/"freeze.json").items():
        if digest(Path(path))!=h:
            raise ValueError(f"freeze changed: {path}")
    for name,h in read(out/"plans.json").items():
        if digest(out/name)!=h:
            raise ValueError(f"plan changed: {name}")
    for path,h in read(out/"lock.json").items():
        if digest(Path(path))!=h:
            raise ValueError(f"source changed: {path}")


def assess(out,cfg):
    native_decisions.run(out)
    results,files = {},{}
    for b in cfg["targets"]:
        data = dict(np.load(out/f"B{b}_gate.npz"))
        observed = dict(np.load(out/f"B{b}_observations.npz"))
        np.testing.assert_array_equal(observed["targets"],data["targets"][:,0])
        orig = np.load(out/f"B{b}_actions.npz")["direct/spread"]
        n = len(orig)
        values = observed["observed"]
        def reference(i,j,k):
            return values[i[:,None],j[:,None],k]
        _, counts, _ = measure(data, data["first"], [1,8], reference)
        saved = {"values":values,"original":orig,"counts/direction":counts,
                 "counts/full":np.repeat((data["matched"]*8)[:,None],2,axis=1)}
        log, record = evaluate(dict(cfg, primary=cfg["skip_comparison"]), data, saved)
        if n!=64:
            raise ValueError("changed evaluation denominator")
        path = out/f"B{b}_trace.npz"
        with path.open("xb") as stream:
            np.savez_compressed(stream, **log)
        files[path.name] = digest(path)
        results[b] = record
    verify(out)
    write(out/"skip_metrics.json",results)
    write(out/"skip_results.json",dict(traces=files, freeze=digest(out/"freeze.json"),
          decisions=digest(out/"decisions.json"), metrics=digest(out/"skip_metrics.json"),
          passed={b:r["passed"] for b,r in results.items()}))


if __name__=="__main__":
    if (not sys.platform.startswith("linux") or Path(sys.prefix).name!="meep_env"
            or any(os.environ.get(v)!="1" for v in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"))):
        raise RuntimeError("WSL meep_env single-thread workers required")
    out = Path(sys.argv[1])
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    if sys.argv[2]=="freeze":
        freeze(out,cfg)
    elif sys.argv[2]=="measure":
        verify(out)
        native.measure(out,cfg)
        verify(out)
    elif sys.argv[2]=="assess":
        verify(out)
        assess(out,cfg)
    else:
        raise ValueError("expected freeze, measure or assess")

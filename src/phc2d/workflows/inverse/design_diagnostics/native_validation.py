"""Evaluate all frozen native edit comparisons after independent dense verification."""
from pathlib import Path
import sys

import numpy as np
import yaml

from .native_decisions import partial_decisions
from .online_parent import read, write
from .single_edit import evaluate
from .spectral_replay import digest


def ordering(ref, scores):
    margin, error = ref["margin"], ref["error"]
    delta = margin[:, 1]-margin[:, 2]
    usable = ref["matched"] & ref["converged"][:, 1:].all(1)
    separated = usable & (abs(delta) > error[:, 1:].sum(1))
    out = dict(comparable=int(usable.sum()), separated=int(separated.sum()), methods={})
    for name, value in scores.items():
        if value.shape != (len(delta), 2) or not np.isfinite(value).all():
            raise ValueError(name)
        product = (value[:, 0]-value[:, 1])*delta
        out["methods"][name] = dict(correct=int((separated & (product > 0)).sum()),
                                    tied=int((separated & (product == 0)).sum()),
                                    wrong=np.flatnonzero(separated & (product < 0)).tolist())
    return out


def verdict(summary, control):
    c = summary["comparisons"][control]
    a, b = summary["methods"]["direct/spread"], summary["methods"][control]
    gates = {k:a[k] >= b[k] for k in ("retained", "clean_hits")}
    gates.update(repaired=len(a["repaired"]) >= len(b["repaired"]),
                 unresolved=a["unresolved"] <= b["unresolved"],
                 regret=c["nominal"]["interval"][1] < 0)
    return dict(gates=gates, passed=all(gates.values()), upper_sensitivity=c["supported"])


def assemble(rows, records):
    if len(records) != len(rows)+2*sum(r["matched"] for r in rows):
        raise ValueError("missing records")
    pairs = []
    for i, r in enumerate(rows):
        triplet = [records[i, j if r["matched"] else 0] for j in range(3)]
        for j, x in enumerate(triplet):
            if x["sha256"] != r["sha256"][j]:
                raise ValueError("identity changed")
            v = min(r["frequency"]-x["lower"], x["upper"]-r["frequency"])
            status = ("unresolved" if not x["converged"] or abs(v) <= x["error"]
                      else "hit" if v > 0 else "miss")
            if v != x["margin"] or status != x["status"]:
                raise ValueError("reference outcome inconsistent")
        pairs.append(triplet)
    data = {k:np.array([[x[k] for x in trio] for trio in pairs])
            for k in ("lower", "upper", "margin", "status", "error", "converged", "same_k_error")}
    data.update(clean=np.array([r[0]["clean"] for r in pairs]),
                matched=np.array([r["matched"] for r in rows]),
                noise=np.array([r["noise"] for r in rows]))
    return data


def run(root, native, shifts):
    out = root/"full"
    locked = {}
    def check(f, h=None):
        actual = digest(f)
        if h is not None and h != actual:
            raise ValueError(f"changed {f}")
        locked[str(f)] = actual
        return f
    for name in ("native_validation", "single_edit", "native_decisions", "regret_sensitivity",
                 "generated_spectra", "child_transfer", "child_measurements"):
        check(Path(__file__).with_name(name+".py"))
    final = read(check(out/"final.json"))
    if len(final["done"]) != 8 or not 0 < final["accounting"]["used"] <= 307.2:
        raise ValueError("incomplete or invalid allocation")
    auth = read(check(out/"authorization.json"))
    check(out/"controller.py", auth["controller"])
    check(out/"one.py", auth["runner"])
    stage = read(check(out/"updated_preflight.json", "41dd2ba7a21265a068f75ce585522eeea13761d6d92b8e0f6498b6df4805e331"))
    check(root/"decisions.json", stage["cohort"])
    for index in ("decisions.json", "plans.json"):
        for f, h in read(check(root/index)).items():
            check(root/f, h)
    check(native/"actions.npz", stage["actions"])
    queries = read(check(native/"plans.json", "cfd60bc3f67bc42a649cfcf8ecd9e6db7f7eb3be6f9a63f4b6c9d77032bbbd5d"))
    shift = read(check(shifts/"freeze.json", "a28d4a2c53535d1ea08179e665b36237690283efabb31a43cf6e3474de292ab9"))
    rows = read(root/"roster.json")
    cfg = yaml.safe_load((root/"config.resolved.yaml").read_bytes())
    parent_hash = "1aa5c19defe86b556e39e3261cfdeb7cdc49f29c6749ced3f93bad52ce7cb544"
    records = {}
    for shard in ["parents", *auth["names"]]:
        parents = shard == "parents"
        item = {} if parents else final["done"][shard]
        h = parent_hash if parents else item["verified"]
        data = read(check(out/(shard+"_verified.json"), h))
        check(out/"verify.py", data["script"])
        if not parents:
            check(out/shard/"mpb/response.tar", item["sha"])
            if data["job"] != item["job"] or data["job"] not in final["accounting"]["jobs"]:
                raise ValueError("job mismatch")
        for f, v in data["files"].items():
            check(Path(f), v)
        for r in data["records"]:
            k = r["index"], r["action"]
            if k in records:
                raise ValueError("duplicate endpoint")
            records[k] = r
    data = assemble(rows, records)
    primary = cfg["primary"]["candidate"]
    control = cfg["primary"]["control"]
    results, traces = {}, {}
    for b in cfg["targets"]:
        prefix = f"B{b}"
        key = "126_"+prefix
        q, saved, obs = [dict(np.load(root/f"{prefix}_{name}.npz"))
                         for name in ("plan", "actions", "observations")]
        idx = q["ids"]
        np.testing.assert_array_equal(idx, [i for i, r in enumerate(rows) if r["band"] == b])
        ref = {k:v[idx] for k, v in data.items()}
        for field in ("noise", "matched"):
            np.testing.assert_array_equal(ref[field], q[field])
        acts, sparse = partial_decisions(q, obs["observed"])
        if set(acts) != set(saved):
            raise ValueError("control list changed")
        for k in acts:
            np.testing.assert_array_equal(acts[k], saved[k])
        np.testing.assert_array_equal(sparse["scores"], obs["scores"])
        matched = q["matched"]
        scores = {primary:obs["scores"][:, 1:]}
        costs = {}
        for label in acts:
            if label.endswith("/spread"):
                costs[label] = 52+16*matched.astype(int)
            else:
                costs[label] = np.full(len(idx), int(label[-2:]))
                pred = q["scores/"+label].mean(0)
                scores[label] = pred[np.arange(len(idx)), 1:, q["target"]]
        for j, name in enumerate(("keep", "thin", "broad")):
            acts[name] = j*matched.astype(int)
            costs[name] = np.zeros(len(idx), int)
        plan = dict(np.load(check(native/(key+".npz"), queries[key+".npz"])))
        np.testing.assert_array_equal(plan["ids"], idx)
        with np.load(native/"actions.npz") as table:
            for name in ("both8", "broad16", "thin16", "model16"):
                acts["skip/"+name] = table[key+"/"+name]
                costs["skip/"+name] = 52+plan["count/"+name].sum(1)
                if name != "both8":
                    acts["skip/"+name[:-2]+"8"] = plan["first/"+name]
                    costs["skip/"+name[:-2]+"8"] = 52+8*plan["enabled"].astype(int)
        np.testing.assert_array_equal(acts[primary], acts["skip/both8"])
        with np.load(check(shifts/(key+".npz"), shift["files"][key+".npz"])) as table:
            np.testing.assert_array_equal(table["direct"], acts[primary])
            for k in ("ordinary", "constant", "shift"):
                acts[k] = table[k]
                costs[k] = 52+8*table["enabled"].sum(1)
        stats = evaluate(ref, ref["clean"], acts, costs, dict(primary=primary, bootstrap=cfg["bootstrap"]))
        stats["verdict"] = verdict(stats, control)
        stats["ordering"] = ordering(ref, scores)
        status = ref["status"]
        miss = status[:, 0] == "miss"
        opportunity = miss & (status[:, 1:] == "hit").any(1)
        stats["repairable"] = idx[opportunity].tolist()
        stats["uncertain_opportunity"] = idx[miss & ~opportunity & (status[:, 1:] == "unresolved").any(1)].tolist()
        stats["ids"] = idx.tolist()
        stats["max_frequency_difference"] = float(ref["same_k_error"].max())
        results[prefix] = stats
        print(prefix, stats["verdict"], stats["methods"][primary], stats["methods"][control])
        for kind, table in (("ref", ref), ("action", acts), ("cost", costs), ("scores", scores)):
            traces.update({f"{prefix}/{kind}/{k}":v for k, v in table.items()})
    if any(digest(Path(k)) != v for k, v in locked.items()):
        raise ValueError("input changed")
    with (out/"traces.npz").open("xb") as stream:
        np.savez_compressed(stream, **traces)
    write(out/"validation_inputs.json", locked)
    write(out/"metrics.json", results)
    write(out/"results.json", dict(primary=primary, control=control, supported=all(
        v["verdict"]["passed"] for v in results.values()), hours=final["accounting"]["used"],
        hashes={k:digest(out/k) for k in ("metrics.json", "traces.npz", "validation_inputs.json")}))


if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))

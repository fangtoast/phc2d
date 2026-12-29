"""Locked third-seed transfer. Keep calibration, archive restoration and evaluation separate."""
from __future__ import annotations

from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from . import child_stopping, generated_grid, generated_queries, generated_spectra
from . import measurement_feedback as feedback
from . import query_allocation as allocation
from . import screen_decisions as screening
from .band_sampling import BandSampler
from .child_locations import observe
from .native_decisions import partial_decisions
from .online_parent import read, write
from .query_budget import interpolate
from .sampling_transfer import score_archive
from .spectral_replay import digest


def checked(file, expected):
    if digest(file) != expected:
        raise ValueError(f"changed input: {file}")
    return file


def config(folder):
    return yaml.safe_load((folder/"config.resolved.yaml").read_text())


def locks(out):
    cfg = config(out)
    h = cfg["hashes"]
    r, c, a, d = (Path(cfg[k]) for k in ("feedback", "cost", "allocation", "controls"))
    transfer = read(checked(r/"transfer_freeze.json", h["transfer"]))
    cost = read(checked(c/"cost_freeze.json", h["cost"]))
    extra = read(checked(a/"supplement_freeze.json", h["supplement"]))
    for obj, key in [(transfer, "digest"), (cost, "inputs"), (extra, "inputs")]:
        if obj["seed"] != cfg["seed"]:
            raise ValueError("different frozen seed")
        for file, value in obj[key].items():
            checked(Path(file.replace("\\", "/")), value)
    prior = read(checked(d/"lock.json", h["controls"]))
    additional = read(checked(a/"lock.json", h["allocation"]))
    for file, value in additional.items():
        if file.endswith(".py") or file.endswith("config.resolved.yaml"):
            checked(Path(file), value)
    rules = config(r)
    archive = config(Path(rules["archive"]))
    for file, value in prior.items():
        if file.endswith((".py", "/network.json")) or "/siamese_" in file:
            checked(Path(file), value)
    return cfg, transfer, cost, extra, prior, rules, archive


def validate_rows(rows, masks, targets):
    if (len(rows) != 256 or masks.shape != (256, 3, 64, 64)
            or not np.isin(masks, [0, 1]).all()):
        raise ValueError("incomplete roster")
    keys = {(r["arm"], r["target"], r["noise_offset"]) for r in rows}
    expected = {(a, t, i) for a in ("unet_flow", "unet_ddpm") for t in range(2) for i in range(64)}
    if keys != expected:
        raise ValueError("invalid generator, target or noise group")
    children = {}
    for i, (row, triplet) in enumerate(zip(rows, masks, strict=True)):
        ids = [sha256(x.tobytes()).hexdigest() for x in triplet]
        if ids != row["sha256"] or row["frequency"] != targets[row["target"]] or row["lower_band"] != 8:
            raise ValueError("changed roster")
        if not row["matched"]:
            if len(set(ids)) != 1:
                raise ValueError("nontrivial unmatched arm")
        else:
            for j in (1, 2):
                if ids[j] in children or ids[j] == ids[0]:
                    raise ValueError("duplicate child")
                children[ids[j]] = (i, j)
    return children


def audit(out, ctx):
    cfg, _, _, _, _, _, archive = ctx
    root = Path(archive["generated"])
    d = root/str(cfg["seed"])
    rows = read(d/"lock.json")["rows"]
    expected = validate_rows(rows, np.load(d/"pool.npy"), config(root)["targets"])
    inputs, found = {}, {}
    hours = 0.
    for n in range(1, 9):
        block = d/f"block{n:02}"
        budget = read(block/"budget.json")
        cost = read(block/"cost.json")["hours"]
        if not 0 < cost <= budget["additional_cap"] or budget["lock"] != digest(d/"lock.json"):
            raise ValueError("unverified block")
        hours += cost
        for folder in sorted(block.glob("b*part*")):
            path = folder/"mpb/out"
            if int((path/"exit_code").read_text()) != 0:
                raise ValueError("incomplete child batch")
            manifest = folder/"manifest.json"
            inputs[str(manifest)] = digest(manifest)
            for j, item in enumerate(read(manifest)):
                cell = path/f"cell_{j}"
                ident = cell/"identity.json"
                h = item["sha256"]
                x = read(ident)
                if (x["mask_sha256"] != h or h in found or x["lower_band"] != 8
                        or x["frequency"] != rows[item["index"]]["frequency"]):
                    raise ValueError("child identity mismatch")
                for f in (ident, cell/"refined_spectrum.npz", cell/"refinement.json"):
                    inputs[str(f)] = digest(f)
                found[h] = (item["index"], item["action"])
    if expected != found:
        raise ValueError("incomplete or reassigned child set")
    write(out/"child_inputs.json", inputs)
    write(out/"audit.json", dict(children=len(found), matched=len(found)//2, hours=hours,
          sha=digest(out/"child_inputs.json"), seed=cfg["seed"], stage="identities only"))
    print("Verified", len(found), "child identities", hours, "allocated core hours", flush=True)


def stage(out, ctx):
    cfg, _, _, _, _, _, archive = ctx
    seed = cfg["seed"]
    src = Path(archive["generated"])
    d = src/str(seed)
    root = Path(config(src)["parent_run"])/f"seed_{seed}"
    required = [root/"cumulative_23.json", d/"block08/metrics.json", d/"block08/results.json",
                d/"parent84_actions.json"]
    if not all(f.is_file() for f in required):
        raise ValueError("waiting for complete parent and edit panels")
    metrics = read(required[1])
    if (metrics["training_seed"], metrics["parent_wave"], metrics["noise_count"]) != (seed, 23, 64):
        raise ValueError("wrong final panel")
    for f, v in read(checked(out/"child_inputs.json", read(out/"audit.json")["sha"])).items():
        checked(Path(f), v)
    hashes = {str(f):digest(f) for f in required}
    data, labels, _, band = generated_spectra.panel(src, seed, config(Path(archive["labels"])))
    if band != 8 or len(labels["target"]) != 256:
        raise ValueError("incomplete parent archive")
    np.savez_compressed(out/f"generated_{seed}.npz", **labels)
    generated_grid.restore(out, dict(archive, labels=str(out)), seed)
    grid = out/f"{seed}_grid.npz"
    np.testing.assert_array_equal(data[2].astype(np.float32), np.load(grid)["omega"][:, 0])
    for name, value in hashes.items():
        checked(Path(name), value)
    hashes[str(grid)] = digest(grid)
    write(out/"stage.json", hashes)


def groups(noise, ranges):
    if Counter(noise.tolist()) != Counter({i:4 for i in range(64)}):
        raise ValueError("missing or unbalanced noise groups")
    coverage = np.zeros(len(noise), int)
    result = {}
    for label, (lo, hi) in ranges.items():
        mask = (noise >= lo) & (noise <= hi)
        if lo < 0 or hi >= 64 or not mask.any():
            raise ValueError("invalid stratum")
        coverage += mask
        result[label] = mask
    if not np.all(coverage == 1):
        raise ValueError("overlap or omitted stratum")
    return result


def prepare(mother, k, masks, prior, rules, screen, archived, extra, matched, target, directory):
    import torch

    params = {key:prior[key].item() for key in ("noise", "beta", "separation", "batch", "length", "residual_sd")}
    samplers = {key:BandSampler(k, prior["support"], hist, dict(params, extra=8))
                for key, hist in [("adaptive", prior["history"]), ("kernel", np.zeros((2, len(k), 2)))]}
    q = feedback.queries(mother, k, samplers, rules)
    base = config(Path(archived["labels"]))
    q.update(clean=screening.geometry(masks, screen["geometry"])[1], matched=matched,
             targets=np.array(base["targets"][8])[target, None])
    long = BandSampler(k, prior["support"], prior["history"], dict(params, extra=24))
    control = generated_queries.acquire(mother, k, long, archived)
    control.update(matched=matched, target=target, targets=np.array(base["targets"][8]))
    np.testing.assert_array_equal(q["plan/adaptive"], control["plan"])
    np.testing.assert_array_equal(q["points/adaptive/spread"], control["points/spread"])
    for name, arm in extra["arms"].items():
        q["extra/"+name] = allocation.positions(k, control["plan68"], control["values68"], arm, 68)
    np.savez_compressed(directory/"queries.npz", **q)
    with torch.no_grad():
        estimates = {"adaptive"+str(n):interpolate(long, control["plan68"][:, :n], control["values68"][:, :n], k)
                     for n in (52, 68)}
        scores = score_archive(base, read(Path(base["development"])/"network.json"),
                               dict(fits=["original"], methods=["siamese"]), masks, 8, k,
                               estimates, directory/"queries.npz")
    for name, v in scores.items():
        control["scores/"+name] = v
        control["initial/"+name] = v.mean(0).argmax(1)
    np.savez_compressed(directory/"control.npz", **control)
    write(directory/"plans.json", {n:digest(directory/n) for n in ("queries.npz", "control.npz")})

def actions(directory, children, rules, screen, cost, extra):
    # Reference edges and convergence flags are unavailable to every decision function.
    q, control = [dict(np.load(checked(directory/k, v))) for k, v in read(directory/"plans.json").items()]
    data = feedback.act(q, children, rules, screen)
    measured = data["values/adaptive/spread"]
    gpu, partial = partial_decisions(control, measured)
    for method in screen["methods"]:
        data[method] = screening.decide(partial["scores"], q["clean"], q["matched"], method, screen["tolerance"])
    for method in ("original/siamese/adaptive68", "original/siamese/spread"):
        data[method] = gpu[method]
    np.testing.assert_array_equal(data["screen_positive"], data["adaptive/spread"])
    np.testing.assert_array_equal(data["direct"], gpu["direct/spread"])
    costs, counts, alloc = {}, {}, {}
    for name, stages in cost["methods"].items():
        key = "spread/"+name
        costs[key], counts[key] = child_stopping.replay(q, q["points/adaptive/spread"], stages, children)
        np.testing.assert_array_equal(costs[key], data["adaptive/spread"])
    for name, (score, _, size) in extra["arms"].items():
        pts = np.broadcast_to(q["extra/"+name][None, :, None], (1, len(children), 2, size))
        obs = observe(children, pts)[0]
        alloc[name], alloc["active/"+name] = allocation.policy(control["values68"][:, :score], obs,
            q["clean"], q["matched"], q["targets"], rules["decision"])
        alloc["child/"+name] = obs
    np.testing.assert_array_equal(alloc["balanced"], data["adaptive/spread"])
    decisions = {}
    for name, values in [("actions", data), ("stopping", costs), ("counts", counts), ("allocation", alloc)]:
        file = directory/(name+".npz")
        np.savez_compressed(file, **values)
        decisions[file.name] = digest(file)
    write(directory/"decisions.json", decisions)


def calibration(directory, ctx, seed):
    cfg, transfer, cost, _, locked, rules, _ = ctx
    q = np.load(directory/"queries.npz")
    control = np.load(directory/"control.npz")
    ref = Path(rules["archive"])/f"{seed}_plans.npz"
    old = np.load(checked(ref, locked[str(ref)]))
    for k in ("plan68", "values68", "target", "targets", "matched", "points/spread"):
        np.testing.assert_array_equal(control[k], old[k])
    errors = {}
    for k in control.files:
        if k.startswith("scores/"):
            np.testing.assert_allclose(control[k], old[k], atol=cfg["tolerance"], rtol=0)
            errors[k] = float(np.abs(control[k]-old[k]).max())
        if k.startswith("initial/"):
            np.testing.assert_array_equal(control[k], old[k])
    if len(errors) != 2:
        raise ValueError("incomplete scores")
    r = Path(cfg["feedback"])
    def reference(root, flag, suffix):
        key = f"{seed}_{suffix}.npz"
        lock = read(root/(flag+".json"))
        return np.load(checked(root/key, lock[key] if key in lock else lock[str(seed)]))
    src = reference(r, "queries", "queries")
    for k in src.files:
        np.testing.assert_array_equal(q[k], src[k])
    a = np.load(directory/"actions.npz")
    old_actions = reference(r, "decisions", "actions")
    for k in old_actions.files:
        np.testing.assert_array_equal(a[k], old_actions[k])
    guards = reference(Path(rules["screen"]), "decisions", "actions")
    for k in ("direct", "small_gain", "screen_positive", "screen_all", "combined"):
        np.testing.assert_array_equal(a[k], guards[k])
    for key, alias in (("control", transfer["control"]), ("diagnostic_control", "original/siamese/spread")):
        np.testing.assert_array_equal(a[alias], guards[key])
    for key in ("stopping", "counts"):
        hist = reference(Path(cfg["cost"]), "decisions", "actions" if key == "stopping" else key)
        current = np.load(directory/(key+".npz"))
        for k in current.files:
            if k in hist:
                np.testing.assert_array_equal(current[k], hist[k])
            elif k != "spread/two_then_six":
                raise ValueError("unknown timing arm")
    hist = reference(Path(cfg["allocation"]), "decisions", "actions")
    current = np.load(directory/"allocation.npz")
    for k in hist.files:
        np.testing.assert_array_equal(current[k], hist[k])
    return dict(score_error=errors, seed=seed, observed_counts=["full", "split", "staged"],
                additional_schedule=cost["methods"]["two_then_six"])


def report(directory, ctx, z):
    cfg, transfer, cost, supplement, _, rules, _ = ctx
    extra = config(Path(cfg["allocation"]))
    q = np.load(checked(directory/"queries.npz", read(directory/"plans.json")["queries.npz"]))
    z["clean"] = q["clean"]
    data = {Path(k).stem:dict(np.load(checked(directory/k, v))) for k, v in read(directory/"decisions.json").items()}
    total = np.ones(len(z["noise"]), dtype=bool)
    strata = groups(z["noise"], transfer["strata"])
    other = groups(z["noise"], {f"{i}-{j}":(i, j) for i, j in supplement["extra_strata"]})
    cost_cfg = dict(control="spread/full", schedules=cost["methods"], bootstrap=rules["bootstrap"])
    output = {}
    for key, subset in {"all":total, **strata, **other}.items():
        ref = {k:z[k][subset] for k in ("clean", "margin", "converged", "noise", "status")}
        select = {name:{k:v[subset] for k, v in block.items()} for name, block in data.items()}
        complete = ref["converged"].all(1)
        result = dict(requests=int(subset.sum()), complete=int(complete.sum()))
        if not complete.any():
            result["reason"] = "no complete triplets"
            output[key] = result
            continue
        if key not in other:
            primary = {k:v for k, v in select["actions"].items() if k in
                       [*transfer["methods"], transfer["control"], *transfer["guard_comparators"]]}
            if len(primary) != 14:
                raise ValueError("missing guard")
            result["feedback"] = feedback.assess(ref, primary, rules)
            result["cost"] = child_stopping.assess(ref, select["stopping"], select["counts"], cost_cfg, 52)
        if key not in strata:
            acts = select["allocation"]
            result["allocation"] = allocation.assess(ref, acts, extra)
            margin = ref["margin"]
            loss = {k:margin.max(1)-margin[np.arange(len(margin)), acts[k]] for k in extra["arms"]}
            effect = loss["balanced"]-loss["score52"]-loss["locate52"]+loss["base44"]
            result["interaction"] = generated_spectra.noise_contrast(effect, ref["noise"], complete, **rules["bootstrap"])
        output[key] = result
    write(directory/"metrics.json", output)
    main = output["all"]
    with (directory/"history.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        methods = list(main["feedback"]["methods"])
        writer.writerow(["index", "noise", "complete", *methods])
        for i, noise in enumerate(z["noise"]):
            writer.writerow([i, noise, z["converged"][i].all(), *[data["actions"][k][i] for k in methods]])
    write(directory/"results.json", dict(history=main["feedback"]["comparisons"][transfer["primary"]]["eligible"],
        cost=main["cost"]["comparisons"]["spread/split"]["exact_saving"],
        allocation=main["allocation"]["comparisons"][supplement["primary"]]["passed"]))
    return output


def run(out, mode):
    start = perf_counter()
    if Path(sys.prefix).name != "meep_env" or not sys.platform.startswith("linux"):
        raise ValueError("use WSL Ubuntu meep_env")
    ctx = locks(out)
    cfg, _, cost, _, locked, rules, archived = ctx
    if mode == "audit":
        return audit(out, ctx)
    if mode not in ("stage", "calibrate", "evaluate"):
        raise ValueError("unknown stage")
    if mode != "calibrate":
        ready = read(out/"calibrate/ready.json")
        checked(Path(__file__), ready["source"])
        checked(out/"config.resolved.yaml", ready["config"])
        if mode == "stage":
            return stage(out, ctx)
    import torch
    torch.set_num_threads(2)
    if torch.cuda.device_count() != 1 or cfg["budget"]["device"] not in torch.cuda.get_device_name():
        raise ValueError("unexpected GPU")
    historical = mode == "calibrate"
    seed = cfg["calibration" if historical else "seed"]
    root = Path(archived["generated"])
    pool = root/str(seed)/"pool.npy"
    if historical:
        file = Path(rules["archive"])/f"{seed}_grid.npz"
        checked(file, locked[str(file)])
        checked(pool, locked[str(pool)])
    else:
        file = out/f"{seed}_grid.npz"
        for k, h in read(out/"stage.json").items():
            checked(Path(k), h)
    masks = np.load(pool)
    rows = read(root/str(seed)/"lock.json")["rows"]
    validate_rows(rows, masks, config(root)["targets"])
    z = np.load(file)
    for field, key in [("matched", "matched"), ("noise", "noise_offset"), ("target", "target")]:
        np.testing.assert_array_equal(z[field], [r[key] for r in rows])
    directory = out/mode
    directory.mkdir()
    archive = z["omega"]
    prepare(archive[:, 0], z["k"], masks, np.load(Path(cfg["feedback"])/"prior.npz"),
            rules, config(Path(rules["screen"])), archived, config(Path(cfg["allocation"])),
            z["matched"], z["target"], directory)
    print("Queries locked", seed, flush=True)
    actions(directory, archive[:, 1:], rules, config(Path(rules["screen"])), cost, config(Path(cfg["allocation"])))
    print("Actions locked", seed, flush=True)
    audit_result = calibration(directory, ctx, seed) if historical else {}
    result = report(directory, ctx, {k:z[k] for k in z.files if k != "omega"})
    if historical:
        for folder, field in (("feedback", "feedback"), ("allocation", "allocation")):
            reference = read(Path(cfg[folder])/"metrics.json")[str(seed)]
            for k, v in reference["methods"].items():
                if result["all"][field]["methods"][k] != v:
                    raise ValueError(f"baseline changed: {k}")
    write(directory/"run.meta.json", dict(seconds=perf_counter()-start, seed=seed, device=torch.cuda.get_device_name(),
          torch=torch.__version__, python=sys.executable, numpy=np.__version__, solver_calls=0, mode=mode))
    write(directory/"ready.json", dict(source=digest(Path(__file__)), config=digest(out/"config.resolved.yaml"),
          decisions=digest(directory/"decisions.json"), plans=digest(directory/"plans.json"),
          metrics=digest(directory/"metrics.json"), grid=digest(file), audit=audit_result))
    print("PASS", mode, seed, result["all"]["complete"], flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2])
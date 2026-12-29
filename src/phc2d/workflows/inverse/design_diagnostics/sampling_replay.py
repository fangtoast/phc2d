"""Replay fixed and adaptive measured supports with frozen held-out edit networks."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.models.band.edit_response import build_band_edit
from phc2d.models.band.sparse_spectrum import build_sparse_spectrum
from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .edit_pairs import edit_scores
from .grouped_order import load_arrays
from .matched_differences import request_classes
from .seed_mixture import contrast, measure
from .spectral_replay import digest, support_index


def read(path):
    return json.loads(path.read_text())


def acquire(sampler, arm, rows, k, neighbors):
    """The acquisition rule only sees the selected indices, never the complete target row."""
    import torch

    plans, expanded, spectra, times = [], [], [], []
    start = perf_counter()
    for row in rows:
        tick = perf_counter()
        ids, full, values = sampler.query(arm, lambda indices: row[indices])
        times.append(perf_counter()-tick)
        if len(ids) != (44 if arm == "mirror" else 84):
            raise ValueError("unexpected query count")
        masked = np.full_like(row, np.nan)
        masked[ids] = row[ids]
        repeat = sampler.query(arm, lambda indices: masked[indices])
        for a, b in zip((ids, full, values), repeat, strict=True):
            np.testing.assert_array_equal(a, b)
        plans.append(ids)
        expanded.append(full)
        spectra.append(values)
    plans, expanded, spectra = map(np.stack, (plans, expanded, spectra))
    setup = perf_counter()-start
    estimates = torch.empty((len(rows), len(k), 2), dtype=torch.float32, device="cuda")
    unique, inverse = np.unique(expanded, axis=0, return_inverse=True)
    torch.cuda.synchronize()
    tick = perf_counter()
    for index, support in enumerate(unique):
        batch = np.flatnonzero(inverse.reshape(-1) == index)
        interp = build_sparse_spectrum(k[support], k, neighbors=neighbors, width=8, scale=.01).cuda()
        x = torch.as_tensor(spectra[batch], device="cuda", dtype=torch.float32)
        estimates[batch] = interp(x, interpolate_only=True)
    torch.cuda.synchronize()
    timing = dict(query_ms=(np.array(times)*1000).tolist(), acquisition_with_checks_s=setup,
                  interpolation_s=perf_counter()-tick)
    return plans, estimates, timing


def predict(cfg, base, freeze, masks, k, inputs):
    import torch

    ids = np.array(freeze["eligible"])
    x = torch.as_tensor(masks[ids], dtype=torch.float32, device="cuda").unsqueeze(2)
    band = torch.full((len(ids),), base["band"]-1, device="cuda")
    grid = torch.as_tensor(k, device="cuda")
    freq = torch.as_tensor(base["targets"], device="cuda")
    scores = {}
    for method in cfg["methods"]:
        path = Path(cfg["reference" if method == "siamese" else "response"])
        meta = read(path/"run.meta.json")
        for arm in cfg["arms"]:
            scores[method+"/"+arm] = np.full((9, len(ids), 3, 2), np.nan, np.float32)
        for fold, split in enumerate(freeze["folds"]):
            val = np.searchsorted(ids, split["valid"])
            np.testing.assert_array_equal(ids[val], split["valid"])
            for j, seed in enumerate(base["seeds"]):
                name = f"f{fold}_30_{seed}_{method}"
                file = path/(name+".pt")
                if digest(file) != meta["fits"][name]["weights"]:
                    raise ValueError(f"changed checkpoint {name}")
                ck = torch.load(file, weights_only=True)
                if ck["fit"] != name or ck["model"]["antisymmetric"] != (method == "paired"):
                    raise ValueError("model identity mismatch")
                model = build_band_edit(**ck["model"]).cuda()
                model.load_state_dict(ck["state"])
                model.eval()
                mode = "siamese" if method == "siamese" else "response"
                for arm, interpolated in inputs.items():
                    pred = edit_scores(model, mode, x[val], band[val], grid, interpolated[val],
                                       freq, ck["scale"], None)
                    scores[method+"/"+arm][j, val] = pred.cpu().numpy()
    if not all(np.isfinite(s).all() for s in scores.values()):
        raise ValueError("invalid or missing predictions")
    return scores


def summarize(scores, labels, folds, cfg):
    margin, error = labels["margin"], labels["error"]
    strata = request_classes(margin, error)
    rng = np.random.default_rng(cfg["bootstrap"]["seed"])
    samples = rng.integers(len(folds), size=(cfg["bootstrap"]["draws"], len(folds)))
    methods, actions, losses, contrasts = {}, {}, {}, {}
    for key, predictions in scores.items():
        act = predictions.reshape(3, 3, *margin.shape).mean(1).argmax(2)
        row, loss = measure(act, margin, error)
        row["strata"] = {s: float(loss[:, ix].mean()) if ix.any() else None for s, ix in strata.items()}
        row["wrong_keep"] = ((act == 0) & (loss > 0)).sum((1, 2)).tolist()
        row["missed_repair_keep"] = ((act == 0) & strata["repairable"]).sum((1, 2)).tolist()
        methods[key], actions[key] = row, act.tolist()
        losses[key] = loss
    for method in cfg["methods"]:
        prefix = method+"/"
        for candidate, control in (("adaptive", "farthest"), ("adaptive", "original"),
                                   ("adaptive", "historical"), ("mirror", "original"),
                                   ("farthest", "original"), ("historical", "original")):
            a, b = prefix+candidate, prefix+control
            diff = contrast(np.repeat(losses[a], 3, 0), np.repeat(losses[b], 3, 0), folds, samples)
            diff.pop("by_assignment")
            diff["changed"] = (np.array(actions[a]) != np.array(actions[b])).sum((1, 2)).tolist()
            contrasts[a+"_minus_"+control] = diff
    return dict(primary=contrasts[cfg["primary"]], contrasts=contrasts, methods=methods), actions


def edges(spectrum):
    return np.stack([spectrum[..., 0].max(-1), spectrum[..., 1].min(-1)], axis=-1)


def diagnostic(estimate, labels):
    target = labels["targets"]
    predicted = np.minimum(target-estimate[:, :1], estimate[:, 1:]-target)
    margin, err = labels["margin"][:, 0], labels["error"][:, :1]
    diff = estimate-labels["edges"][:, 0]
    return dict(edge_mae=np.abs(diff).mean(0).tolist(), bias=diff.mean(0).tolist(),
                margin_mae=float(np.abs(predicted-margin).mean()),
                positive_on_miss=int(((predicted > 0) & (margin < -err)).sum()),
                negative_on_hit=int(((predicted < 0) & (margin > err)).sum()))


def run(out):
    import torch

    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    ref, other = Path(cfg["reference"]), Path(cfg["response"])
    base = yaml.safe_load((ref/"config.resolved.yaml").read_text())
    freeze = read(ref/"freeze.json")
    for path in (ref, other):
        if digest(path/"freeze.json") != read(path/"run.meta.json")["freeze"]:
            raise ValueError("invalid fold lock")
        for key in ("keep", "folds", "eligible", "families"):
            if freeze[key] != read(path/"freeze.json")[key]:
                raise ValueError("different reference folds")
    for name, expected in freeze["hashes"].items():
        if digest(Path(name)) != expected:
            raise ValueError(f"changed training input {name}")
    if cfg["budget"]["device"] not in torch.cuda.get_device_name():
        raise RuntimeError("unexpected GPU")
    torch.set_num_threads(2)
    files = [out/"config.resolved.yaml", ref/"held_out.npz", ref/"results.json",
             ref/"freeze.json", ref/"run.meta.json", other/"run.meta.json", other/"freeze.json",
             Path(__file__), Path(__file__).with_name("band_sampling.py")]
    with (out/"lock.json").open("x") as f:
        json.dump({str(v): digest(v) for v in files}, f, indent=2)
    history, masks, k, raw = load_arrays(base)
    ids = np.asarray(freeze["eligible"])
    keep = np.array(freeze["keep"])
    train = keep[history["band"][keep] == base["band"]-1]
    if len(train) != 57 or len(ids) != 46:
        raise ValueError("training or replay population changed")
    support = support_index(k, parent_grid(**base["support"]))
    tick = perf_counter()
    sampler = BandSampler(k, support, history["omega"][train, 0], cfg["acquisition"])
    prior_s = perf_counter()-tick
    inputs, plans, timing = {}, {}, {}
    for arm in cfg["arms"]:
        plans[arm], inputs[arm], timing[arm] = acquire(
            sampler, arm, raw["omega"][ids, 0], k, base["neighbors"])
        print(arm, plans[arm].shape, flush=True)
    with torch.no_grad():
        scores = predict(cfg, base, freeze, masks, k, inputs)
    with np.load(ref/"held_out.npz") as z:
        np.testing.assert_array_equal(z["ids"], ids)
        labels = {name: z[name] for name in ("margin", "edges", "targets", "error", "converged")}
        folds = z["folds"]
        for method in cfg["methods"]:
            np.testing.assert_allclose(scores[method+"/original"], z[f"idw/30/{method}"],
                                       atol=1e-7, rtol=0)
    metrics, actions = summarize(scores, labels, folds, cfg)
    previous = read(ref/"results.json")
    for method in cfg["methods"]:
        np.testing.assert_array_equal(actions[method+"/original"], previous["idw/"+method][::3])
    estimates = {arm: edges(values.cpu().numpy()) for arm, values in inputs.items()}
    metrics["diagnostic"] = {arm: diagnostic(e, labels) for arm, e in estimates.items()}
    original = raw["omega"][ids, 0]
    mirror_error = abs(original[:, support] - original[:, sampler.opposite[support]])
    metrics["max_mirror_error"] = float(mirror_error.max())
    np.savez_compressed(out/"held_out.npz", ids=ids, folds=folds, **scores, **labels)
    np.savez_compressed(out/"queries.npz", k=k, ids=ids, support=support, opposite=sampler.opposite,
                        **plans, **{"edges/"+a: e for a, e in estimates.items()})
    with (out/"history.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(["arm", "family", "queries", "query_ms"])
        for arm, data in timing.items():
            writer.writerows((arm, i, plans[arm].shape[1], t) for i, t in zip(ids, data["query_ms"]))
    meta = dict(device=torch.cuda.get_device_name(), torch=torch.__version__, seconds=perf_counter()-start,
                prior_s=prior_s, timing=timing)
    for name, value in (("metrics", metrics), ("results", actions), ("run.meta", meta)):
        (out/(name+".json")).write_text(json.dumps(value, indent=2))
    print("PASS baseline, masked replay and locked weights", metrics["primary"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))

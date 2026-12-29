"""Fixed-epoch development ablations for paired edit training."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import yaml

from phc2d.models.band.edit_response import build_band_edit, response_edges
from phc2d.models.band.sparse_spectrum import build_sparse_spectrum
from phc2d.replay.sparse_parent import parent_grid
from .edit_pairs import edit_scores
from .grouped_order import load_arrays
from .spectral_replay import digest, support_index


def supervision(arm, predicted, grid, dense, error, scale):
    """Supervise the signed margin difference between the first and second edit."""
    import torch
    from torch.nn import functional as F

    if arm == "paired":
        return predicted.sum() * 0
    if arm == "interval":
        distance = ((predicted - dense).abs() - error).clamp_min(0) / scale
        return F.smooth_l1_loss(distance, torch.zeros_like(distance))
    if arm not in ("ranked", "clear"):
        raise ValueError(arm)
    target = grid if arm == "ranked" else dense
    keep = target != 0 if arm == "ranked" else target.abs() > error
    cost = F.softplus(-target.sign() * predicted / scale)
    return (cost * keep).sum() / keep.sum().clamp_min(1)


def batches(count, families, draws, batch, rng):
    """Share historical order and balance sibling exposure across all ablations."""
    if draws % len(families):
        raise ValueError("draws must be a multiple of the training size")
    steps = (count + 2*draws + batch-1) // batch
    if steps > min(draws, count):
        raise ValueError("insufficient samples per step")
    h = np.array_split(rng.permutation(count), steps)
    ids = rng.permutation(np.tile(families, draws//len(families)))
    return zip(h, np.array_split(ids, steps), strict=True)


def tensor_data(cfg, freeze):
    import torch

    h, masks, k, labels = load_arrays(cfg)
    keep = freeze["keep"]
    def gpu(x):
        return torch.as_tensor(x, device="cuda", dtype=torch.float32)
    history = (gpu(h["x"][keep]), gpu(h["omega"][keep]),
               torch.as_tensor(h["band"][keep], device="cuda"))
    x = gpu(masks).unsqueeze(2)
    w = gpu(labels["omega"])
    support = parent_grid(**cfg["support"])
    idx = support_index(k, support)
    interp = build_sparse_spectrum(support, k, neighbors=cfg["neighbors"], width=8, scale=.01).cuda()
    with torch.no_grad():
        idw = interp(w[:, 0, idx], interpolate_only=True)
    freq = gpu(cfg["targets"])
    edges = labels["edges"]
    margins = np.minimum(cfg["targets"] - edges[..., :1], edges[..., 1:] - cfg["targets"])
    delta = gpu(margins[:, 1] - margins[:, 2])
    error = gpu(labels["error"][:, 1:].sum(1)[:, None])
    stats = {}
    if "forward" in cfg["arms"]:
        stats = forward_stats(history[1], history[2], cfg["model"]["bands"]-1)
    return dict(history=history, x=x, w=w, idw=idw, k=gpu(k), freq=freq, **stats,
                band=torch.full((len(x),), cfg["band"]-1, device="cuda"),
                scale=(history[1][:, 1]-history[1][:, 0]).std(), delta=delta, error=error)


def forward_stats(spectra, bands, count):
    """Fit a shared reference spectrum per band on the isolated history only."""
    import torch

    means = torch.stack([spectra[bands == i].mean((0, 1)) for i in range(count)])
    sigma = (spectra - means[bands, None]).std()
    if not torch.isfinite(means).all() or not torch.isfinite(sigma) or sigma <= 0:
        raise ValueError("invalid forward reference spectra")
    return dict(means=means, sigma=sigma)


def batch_loss(model, data, old, ids, arm):
    import torch
    from torch.nn.functional import smooth_l1_loss as loss

    scale, f = data["scale"], data["freq"]
    def margin(e):
        return torch.minimum(f - e[..., :1], e[..., 1:] - f)
    def mix(z, historical):
        group = z[ids]
        pairs = torch.stack((group[:, [0, 0]], group[:, 1:]), 2).flatten(0, 1)
        return torch.cat([pairs, historical[old]])
    hx, hw, hb = data["history"]
    x, w = mix(data["x"], hx), mix(data["w"], hw)
    bands = torch.cat([data["band"][ids].repeat_interleave(2), hb[old]])
    if arm in ("forward", "siamese"):
        both = torch.cat([x[:, 0], x[:, 1]])
        scores = model(both, torch.zeros_like(both), bands.repeat(2), data["k"])
        if arm == "forward":
            ref = data["means"][bands]
            target = torch.cat([w[:, 0]-ref, w[:, 1]-ref]) / data["sigma"]
            return loss(scores, target), scores.new_zeros(())
        parent, child = scores.chunk(2)
        d = child - parent
    else:
        d = model(x[:, 0], x[:, 1], bands, data["k"])
    pred = torch.stack(response_edges(w[:, 0], d*scale), -1)
    truth = torch.stack(response_edges(w[:, 1], 0), -1)
    p, t = margin(pred), margin(truth)
    base = (loss(d, (w[:, 1]-w[:, 0])/scale) + loss(pred/scale, truth/scale)
            + loss(p/scale, t/scale))
    if arm == "siamese":
        return base, base.new_zeros(())

    def diff(values):
        pairs = values[:len(ids)*2].reshape(len(ids), 2, -1)
        return pairs[:, 0] - pairs[:, 1]
    extra = supervision(arm, diff(p), diff(t), data["delta"][ids], data["error"][ids], scale)
    return base + extra, extra


def fit(cfg, data, ids, seed, arm):
    import torch

    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = build_band_edit(**cfg["model"]).cuda()
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"])
    trace = []
    for epoch in range(cfg["epochs"]):
        values = []
        for old, siblings in batches(len(data["history"][0]), ids, cfg["draws"], cfg["batch"], rng):
            total, extra = batch_loss(model, data, old, siblings, arm)
            opt.zero_grad(set_to_none=True)
            total.backward()
            opt.step()
            values.append(torch.stack([total, extra]).detach())
        losses = torch.stack(values).mean(0).tolist()
        if not np.isfinite(losses).all():
            raise ValueError("non-finite training objective")
        trace.append([epoch+1, *losses])
    return model.eval(), trace


def evaluate(model, data, valid, arm="paired"):
    import torch

    with torch.no_grad():
        method = arm if arm in ("forward", "siamese") else "response"
        scores = {}
        for key, parent in (("known", data["w"][:, 0]), ("idw", data["idw"])):
            pred = edit_scores(model, method, data["x"][valid], data["band"][valid],
                               data["k"], parent[valid], data["freq"], data["scale"], data.get("sigma"))
            if not torch.isfinite(pred).all():
                raise ValueError("invalid scores")
            scores[key] = pred.cpu().numpy()
    return scores


def run(out):
    import torch

    start = perf_counter()
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_text())
    freeze = json.loads((out / "freeze.json").read_text())
    for path, sha in freeze["hashes"].items():
        if digest(Path(path)) != sha:
            raise ValueError(f"input changed: {path}")
    torch.set_num_threads(3)
    device = torch.cuda.get_device_name(0)
    if cfg["budget"]["device"] not in device:
        raise RuntimeError(device)
    if any((arm in ("forward", "siamese")) == cfg["model"]["antisymmetric"]
           for arm in cfg["arms"]):
        raise ValueError("architecture does not match training arms")
    data = tensor_data(cfg, freeze)
    print(device, len(freeze["eligible"]), "scale", data["scale"].item(), flush=True)
    meta = dict(device=device, torch=torch.__version__, freeze=digest(out / "freeze.json"), fits={})
    with (out / "history.csv").open("x") as file:
        writer = csv.writer(file)
        writer.writerow(["name", "epoch", "loss", "sibling_loss"])
        for fold, split in enumerate(freeze["folds"]):
            for seed in cfg["seeds"]:
                for size, ids in split["train"].items():
                    for arm in cfg["arms"]:
                        tick = perf_counter()
                        name = f"f{fold}_{size}_{seed}_{arm}"
                        model, trace = fit(cfg, data, ids, seed, arm)
                        scores = evaluate(model, data, split["valid"], arm)
                        np.savez_compressed(out / f"{name}.npz", valid=split["valid"], **scores)
                        path = out / f"{name}.pt"
                        torch.save(dict(state=model.state_dict(), scale=data["scale"],
                                        model=cfg["model"], fit=name, sigma=data.get("sigma")), path)
                        writer.writerows([[name, *row] for row in trace])
                        file.flush()
                        meta["fits"][name] = dict(seconds=perf_counter()-tick, weights=digest(path),
                                                  scores=digest(out / f"{name}.npz"))
                        print(name, round(perf_counter()-tick, 2), round(perf_counter()-start, 2), flush=True)
    meta.update(seconds=perf_counter()-start, peak_bytes=torch.cuda.max_memory_allocated())
    (out / "run.meta.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    run(Path(sys.argv[1]))

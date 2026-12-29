"""Fit a sparse spectrum estimator using only development training parents."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import yaml

from phc2d.models.band.edit_response import response_edges
from phc2d.models.band.sparse_spectrum import build_sparse_spectrum
from phc2d.replay.sparse_parent import parent_grid


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def training_rows(x, band, n):
    """Deduplicate the training parents without crossing into validation."""
    if not 0 < n < len(x) or len(x) != len(band):
        raise ValueError("invalid split")
    validation = {mask.tobytes() for pair in x[n:] for mask in pair}
    unique = {}
    for i, mask in enumerate(x[:n, 0]):
        if mask.tobytes() in validation:
            raise ValueError("training parent in validation")
        unique.setdefault((mask.tobytes(), int(band[i])), i)
    return np.asarray(list(unique.values()))


def support_index(k, support):
    distance = np.abs(k[None] - support[:, None]).max(-1)
    if not ((distance < 1e-7).sum(1) == 1).all():
        raise ValueError("missing or duplicated measured coordinates")
    return distance.argmin(1)


def estimator(cfg, k):
    support = parent_grid(cfg["side"], boundary=cfg["boundary"])
    return build_sparse_spectrum(support, k, **{key: cfg[key] for key in
                                               ("neighbors", "width", "scale")})


def train_one(cfg, k, truth, idx, seed, writer):
    import torch
    from torch.nn.functional import smooth_l1_loss

    torch.manual_seed(seed)
    model = estimator(cfg, k).to(truth.device)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"])
    scale = cfg["scale"]
    observed = truth[:, idx]
    targets = torch.stack(response_edges(truth, 0), -1)
    for epoch in range(1, cfg["epochs"] + 1):
        losses = []
        for rows in torch.randperm(len(truth), device=truth.device).split(cfg["batch"]):
            pred = model(observed[rows])
            edge = torch.stack(response_edges(pred, 0), -1)
            spectral = smooth_l1_loss(pred / scale, truth[rows] / scale)
            extrema = smooth_l1_loss(edge / scale, targets[rows] / scale)
            loss = spectral + cfg["edge_weight"] * extrema
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            losses.append(torch.stack([loss, spectral, extrema]).detach() * len(rows))
        stats = (torch.stack(losses).sum(0) / len(truth)).tolist()
        if not np.isfinite(stats).all():
            raise ValueError("non-finite training loss")
        writer.writerow([seed, epoch, *stats])
        if epoch in (1, cfg["epochs"]) or epoch % 10 == 0:
            print(seed, epoch, stats, flush=True)
    return model


def train(out):
    import torch

    start = perf_counter()
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_text())
    source = Path(cfg["development"]) / "pairs.npz"
    torch.set_num_threads(3)
    device = torch.cuda.get_device_name(0)
    if cfg["device"] not in device:
        raise RuntimeError(device)
    with np.load(source) as data:
        k, n, band = data["k"], int(data["n"]), data["band"]
        rows = training_rows(data["x"], band, n)
        truth = torch.as_tensor(data["omega"][rows, 0], device="cuda")
    idx = support_index(k, parent_grid(cfg["side"], boundary=cfg["boundary"]))
    if not torch.isfinite(truth).all():
        raise ValueError("invalid training spectrum")
    meta = dict(device=device, torch=torch.__version__, input_sha256=digest(source),
                config_sha256=digest(out / "config.resolved.yaml"), rows=rows.tolist(),
                by_band=np.bincount(band[rows]).tolist(), n=n, checkpoints={})
    print(device, "parents", len(rows), meta["by_band"], flush=True)
    with (out / "history.csv").open("x") as f:
        writer = csv.writer(f)
        writer.writerow(["seed", "epoch", "loss", "spectrum", "edges"])
        for seed in cfg["seeds"]:
            model = train_one(cfg, k, truth, idx, seed, writer)
            path = out / f"spectrum_{seed}.pt"
            torch.save(model.state_dict(), path)
            meta["checkpoints"][path.name] = digest(path)
            f.flush()
    elapsed = perf_counter() - start
    meta.update(seconds=elapsed, parents_per_second=len(rows)*len(cfg["seeds"])*cfg["epochs"]/elapsed,
                peak_allocated_bytes=torch.cuda.max_memory_allocated())
    (out / "run.meta.json").write_text(json.dumps(meta, indent=2))
    print("completed", elapsed, flush=True)


if __name__ == "__main__":
    train(Path(sys.argv[1]))

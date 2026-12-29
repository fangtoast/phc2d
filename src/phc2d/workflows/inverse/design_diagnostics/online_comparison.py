"""Compare the measured prefixes with identical frozen-network archive replays."""
from __future__ import annotations

import csv
from pathlib import Path
import sys

import numpy as np
import yaml

from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .online_parent import read, summary, write
from .query_budget import interpolate
from .sampling_replay import acquire, edges
from .sampling_transfer import score_archive
from .spectral_replay import digest, support_index


def verify_trace(sampler, arm, ids, bands):
    """Replay feedback using measured locations only. Unobserved values are inaccessible."""
    if ids.shape != (84,) or bands.shape != (84, 10) or not np.isfinite(bands).all():
        raise ValueError("invalid physical measurement")
    masked = np.full((len(sampler.opposite), 2), np.nan, np.float32)
    masked[ids] = bands[:, 7:9]
    replay = sampler.query(arm, lambda ix: masked[ix])[0]
    np.testing.assert_array_equal(replay, ids)
    return masked


def compare(scores, archive, replay, ids, arm):
    rows = {}
    for method in sorted(key.rsplit("/", 1)[0] for key in scores if key.endswith("/"+arm)):
        key = method+"/"+arm
        current = scores[key].mean(0)
        control = scores[key+"_control"].mean(0)
        expected = (archive[method+"/original"].mean(0)[ids] if arm == "original"
                    else replay["scores/"+key][0, ids])
        np.testing.assert_allclose(control, expected, rtol=0, atol=1e-6)
        choice = current.argmax(1)
        ref = control.argmax(1)
        np.testing.assert_array_equal(ref, expected.argmax(1))
        full = replay["scores/"+method+"/known"][0, ids].argmax(1)
        rows[method] = dict(vs_archive=int((choice != ref).sum()),
                            vs_full=int((choice != full).sum()), count=int(choice.size),
                            actions=choice.tolist(), reference=ref.tolist(), full=full.tolist())
    if len(rows) != 6:
        raise ValueError("missing network or fit")
    return rows


def evaluate(out, cfg, data):
    import torch

    if "5090" not in torch.cuda.get_device_name():
        raise ValueError("expected local RTX 5090")
    torch.set_num_threads(2)
    old = Path(cfg["sampler"])
    main = yaml.safe_load((old/"config.resolved.yaml").read_text())
    transfer = yaml.safe_load((old/"transfer.resolved.yaml").read_text())
    root = Path(transfer["archive"])
    base = yaml.safe_load((root/"config.resolved.yaml").read_text())
    dev = Path(base["development"])
    for lock in [out/"lock.json", old/"transfer.lock.json", old/"lock.json"]:
        for name, expected in read(lock).items():
            if digest(Path(name)) != expected:
                raise ValueError(f"input changed: {name}")
    ids = np.array(cfg["ids"])
    replay = np.load(Path(cfg["reference"])/"102_B8.npz")
    archive = np.load(old/"102_B8.npz")
    if not replay["valid"][ids].all():
        raise ValueError("incomplete reference triple")
    k = replay["k"]
    np.testing.assert_array_equal(k, np.load(out/"k.npy").astype(k.dtype))
    keep = np.array(read(Path(main["reference"])/"freeze.json")["keep"])
    with np.load(dev/"pairs.npz") as z:
        train = z["omega"][keep[z["band"][keep] == 7], 0]
    sampler = BandSampler(k, support_index(k, parent_grid(9, boundary=True)),
                          train, main["acquisition"])
    cells = np.load(Path(cfg["parents"])/"choices.npy")
    masks = cells.reshape(-1, 3, *cells.shape[1:])[ids]
    inputs, stats = {}, {}
    for arm in ("original", "adaptive"):
        samples = [data[f"{i}_{arm}"] for i in ids]
        masked = np.stack([verify_trace(sampler, arm, z["plan"], z["bands"]) for z in samples])
        plan = np.stack([z["plan"] for z in samples])
        values = np.stack([z["bands"][:, 7:9] for z in samples])
        for n in ([84] if arm == "original" else cfg["prefixes"]):
            if arm == "original":
                label = arm
                ref = archive["queries/original"][ids]
                _, inputs[label], _ = acquire(sampler, arm, masked, k, 8)
                _, inputs[label+"_control"], _ = acquire(sampler, arm, archive["parent"][ids], k, 8)
            else:
                label = arm+str(n)
                ref = replay["plan/"+label][ids]
                inputs[label] = interpolate(sampler, plan[:, :n], values[:, :n], k)
                inputs[label+"_control"] = interpolate(sampler, ref, replay["values/"+label][ids], k)
            unchanged = (plan[:, :n] == ref).all(1)
            measured = edges(values[:, :n])
            stored = edges(np.take_along_axis(archive["parent"][ids], ref[..., None], axis=1))
            dense = replay["edges"][ids, 0]
            stats[label] = dict(same_order=unchanged.tolist(), measured=measured.tolist(),
                                stored=stored.tolist(), dense=dense.tolist(),
                                max_delta=float(abs(measured-stored).max()),
                                mae=float(abs(measured-dense).mean()))
    scores = score_archive(base, read(dev/"network.json"), transfer, masks, 8, k,
                           inputs, root/"102_B8.npz")
    for arm, row in stats.items():
        row["models"] = compare(scores, archive, replay, ids, arm)
    return stats, scores


def collect(out):
    import torch

    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    keys = [f"{i}_{arm}" for i in cfg["ids"] for arm in ("original", "adaptive")]
    records = {key: read(out/(key+".json")) for key in keys}
    if any(not row["max_abs"] <= cfg["solver"]["tolerance"] for row in records.values()):
        raise ValueError("failed common-point check")
    ratios = summary(records, cfg["ids"], cfg["prefixes"])
    if {str(k): v for k, v in ratios.items()} != read(out/"results.json"):
        raise ValueError("paired timings changed")
    data = {key: np.load(out/(key+".npz")) for key in keys}
    files = [out/(key+ext) for key in keys for ext in (".json", ".npz")]
    files += [out/"k.npy", out/"lock.json", out/"results.json", Path(__file__)]
    write(out/"measurement.lock.json", {str(f): digest(f) for f in files})
    with torch.no_grad():
        stats, scores = evaluate(out, cfg, data)
    with (out/"history.csv").open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["parent_arm", "points", "wall", "solve_wall", "cpu"])
        for key, r in records.items():
            for b in r["batches"]:
                writer.writerow([key, b["points"], b["wall"], b["solve_wall"], b["cpu"]])
    np.savez_compressed(out/"scores.npz", **scores)
    write(out/"metrics.json", stats)
    write(out/"run.meta.json", dict(device=torch.cuda.get_device_name(), config=cfg,
                                    solver=records[keys[0]]["solver"], controller=read(out/"started.json")))
    print("PASS", flush=True)


if __name__ == "__main__":
    collect(Path(sys.argv[1]))

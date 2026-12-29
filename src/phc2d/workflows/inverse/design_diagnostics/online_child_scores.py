"""Score measured parent and child branches after both MPB strategies are complete."""
from __future__ import annotations

import csv
from pathlib import Path
import sys

import numpy as np
import yaml

from .child_measurements import margins, positions, reorder
from .online_parent import read, write
from .query_budget import BandSampler, interpolate, parent_grid, support_index
from .sampling_transfer import score_archive
from .spectral_replay import digest


def measured_inputs(sampler, z):
    """Check that the acquisition order can be recovered with all other values hidden."""
    plan, bands = z["parent_ids"], z["parent_bands"]
    if len(set(plan)) != 68 or bands.shape != (68, 10) or z["child_bands"].shape != (2, 8, 10):
        raise ValueError("wrong branch size")
    masked = np.full((len(sampler.opposite), 2), np.nan, np.float32)
    masked[plan] = bands[:, 7:9]
    replay = sampler.query("adaptive", lambda ix: masked[ix])[0]
    np.testing.assert_array_equal(plan, replay)
    ix = positions(bands[None, :52, 7:9], 8)[0]
    np.testing.assert_array_equal(plan[ix], z["child_ids"])
    return np.vstack((bands[None, ix, 7:9], z["child_bands"][:, :, 7:9]))


def decisions(scores, physical):
    selected = {}
    for key, raw in scores.items():
        method, arm = key.rsplit("/", 1)
        if arm not in ("live52", "live68"):
            continue
        a = raw.mean(0).argmax(1)[None]
        selected[method+"/parent"+arm[4:]] = a
        if arm == "live52":
            selected[method+"/reorder8"] = reorder(a, physical)
    selected["direct8"] = physical.argmax(1)[None]
    return selected


def score(out, cfg, ids, data):
    import torch

    if "5090" not in torch.cuda.get_device_name():
        raise ValueError("expected RTX 5090")
    torch.set_num_threads(2)
    old = Path(cfg["sampler"])
    main = yaml.safe_load((old/"config.resolved.yaml").read_text())
    extra = yaml.safe_load((old/"transfer.resolved.yaml").read_text())
    root = Path(extra["archive"])
    base = yaml.safe_load((root/"config.resolved.yaml").read_text())
    dev = Path(base["development"])
    z = np.load(Path(cfg["reference"])/"102_B8.npz")
    k = z["k"]
    np.testing.assert_array_equal(k, np.load(out/"k.npy").astype(k.dtype))
    keep = np.array(read(Path(main["reference"])/"freeze.json")["keep"])
    with np.load(dev/"pairs.npz") as archive:
        train = archive["omega"][keep[archive["band"][keep] == 7], 0]
    sampler = BandSampler(k, support_index(k, parent_grid(9, boundary=True)), train,
                          dict(main["acquisition"], extra=24))
    triple = np.stack([measured_inputs(sampler, item) for item in data])
    physical = margins(triple, np.array(cfg["targets"]))
    cells = np.load(Path(cfg["parents"])/"choices.npy")
    masks = cells.reshape(-1, 3, *cells.shape[1:])[ids]
    plans = np.stack([item["parent_ids"] for item in data])
    values = np.stack([item["parent_bands"][:, 7:9] for item in data])
    inputs = {}
    for n in (52, 68):
        inputs[f"live{n}"] = interpolate(sampler, plans[:, :n], values[:, :n], k)
        inputs[f"control{n}"] = interpolate(sampler, z[f"plan/adaptive{n}"][ids],
                                          z[f"values/adaptive{n}"][ids], k)
    raw = score_archive(base, read(dev/"network.json"), extra, masks, 8, k,
                        inputs, root/"102_B8.npz")
    selected = decisions(raw, physical)
    np.savez_compressed(out/"live.npz", ids=ids, physical=physical, **selected)
    write(out/"decision.lock.json", {"live.npz": digest(out/"live.npz")})
    ref = np.load(Path(cfg["children"])/"102_B8.npz")
    if not z["valid"][ids].all() or len(selected) != 19:
        raise ValueError("missing reference or fit")
    for key, scores in raw.items():
        if "/control" not in key:
            continue
        method, mark = key.rsplit("/", 1)
        control = scores.mean(0)
        np.testing.assert_allclose(control, z[f"scores/{method}/adaptive{mark[-2:]}"][0, ids],
                                   rtol=0, atol=1e-6)
        np.testing.assert_array_equal(control.argmax(1), ref[method+"/parent"+mark[-2:]][0, ids])
    truth = z["edges"][ids]
    targets = z["targets"]
    true = np.minimum(targets-truth[..., :1], truth[..., 1:]-targets)
    result = dict(same_parent=(plans == z["plan/adaptive68"][ids]).all(1).tolist(),
                  same_child=(np.stack([d["child_ids"] for d in data]) ==
                              ref["indices8"][ids]).all(1).tolist(), decisions={})
    frozen = {}
    for name, action in selected.items():
        reference = ref[name][0, ids]
        chosen = np.take_along_axis(true, action[0, :, None], axis=1)[:, 0]
        result["decisions"][name] = dict(different=int((action[0] != reference).sum()),
                                          total=int(reference.size), loss=(true.max(1)-chosen).tolist())
        frozen[name] = reference
    np.savez_compressed(out/"reference.npz", truth=truth, targets=targets, **frozen)
    np.savez_compressed(out/"scores.npz", **raw)
    return result


def run(out):
    import torch

    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    ids = np.array(cfg["ids"]+cfg["stress"])
    if not (out/"results.json").exists():
        raise RuntimeError("incomplete measurement")
    previous = Path(cfg["children"])
    for lock in (out/"lock.json", out/"branch.lock.json", Path(cfg["sampler"])/"transfer.lock.json"):
        for name, expected in read(lock).items():
            if digest(Path(name)) != expected:
                raise ValueError(f"changed file {name}")
    if digest(previous/"102_B8.npz") != read(previous/"decisions.json")["102_B8"]:
        raise ValueError("changed reference choices")
    files = [out/f"case{i}.{ext}" for i in ids for ext in ("json", "npz")]
    files += [Path(__file__), out/"results.json", out/"k.npy", out/"branch.lock.json"]
    write(out/"measurement.lock.json", {str(f): digest(f) for f in files})
    data = [np.load(out/f"case{i}.npz") for i in ids]
    with torch.no_grad():
        result = score(out, cfg, ids, data)
    write(out/"metrics.json", result)
    with (out/"history.csv").open("x", newline="") as f:
        fields = ("first", "shared", "parent", "children", "total_ratio", "cpu_ratio",
                  "parent_error", "child_error")
        writer = csv.writer(f)
        writer.writerow(["id", "stress", *fields])
        for i in ids:
            row = read(out/f"case{i}.json")
            writer.writerow([i, i in cfg["stress"], *[row[k] for k in fields]])
    write(out/"run.meta.json", dict(device=torch.cuda.get_device_name(), torch=str(torch.__version__),
                                    controller=read(out/"started.json"), numpy=np.__version__))
    print("PASS", sum(row["different"] for row in result["decisions"].values()), "different")


if __name__ == "__main__":
    run(Path(sys.argv[1]))

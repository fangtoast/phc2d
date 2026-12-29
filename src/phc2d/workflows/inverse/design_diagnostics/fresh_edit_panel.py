"""Select new B8 edit families using only geometry and frozen surrogate scores."""
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import sys

import numpy as np
import yaml

from phc2d.data.periodic_geometry import (
    independent_periodic_field, periodic_d4_matches, periodic_d4_reference_index,
)
from phc2d.inverse.local_edits import matched_boundaries
from .direction_transfer import make_cells
from .edit_direction import digest, verify
from .online_parent import read, write


def ordered(edges, target, label):
    lo, hi = edges.T
    if not np.isfinite(edges).all():
        raise ValueError("nonfinite proxy edge")
    m = np.minimum(target - lo, hi - target)
    eligible = {"hit": m > 0, "near": np.ones_like(m, bool),
                "outside": (lo < hi) & (m < 0), "closed": lo >= hi}[label]
    ids = np.flatnonzero(eligible)
    key = -m if label == "hit" else abs(m)
    return ids[np.argsort(key[ids], kind="stable")]


def reference_bank(cfg):
    """Load geometry only. Never load a physical label or class for selection."""
    import h5py

    dataset = yaml.safe_load(Path(cfg["selector"]).read_bytes())["dataset"]
    bank, sources = [], []

    def append(path, key, x):
        if (x.shape[-2:] != (64, 64) or not np.isfinite(x).all()
                or x.min() < 0 or x.max() > 1):
            raise ValueError(f"invalid reference {path}")
        masks = (x >= .5).astype(np.uint8).reshape(-1, 64, 64)
        sources.append(dict(path=path, array=key, count=len(masks),
                            sha256=sha256(masks.tobytes()).hexdigest()))
        bank.append(masks)

    with h5py.File(dataset["path"], "r") as data:
        append(dataset["path"], dataset["grid_field"], data[dataset["grid_field"]][:])
    for path, key in cfg["reference_masks"]:
        if key is None:
            append(path, key, np.load(path))
        else:
            with np.load(path) as data:
                append(path, key, data[key])
    return np.concatenate(bank), sources


def candidates(mask, size, add):
    pair = matched_boundaries(mask, size, add=add, require_neck=True)
    if not pair:
        return None
    cells = np.stack([mask, pair[0][0], pair[1][0]]).astype(np.uint8)
    extended = make_cells(cells, add, size)
    return cells if extended is None else extended.astype(np.uint8)


def choose(pool, edges, cfg, refs):
    threshold = int(cfg["exclusion_fraction"] * pool[0].size)
    prior = periodic_d4_reference_index(refs)
    new, members, roster, used = None, [], [], set()
    for j in range(4):
        for label in ("hit", "near", "outside", "closed"):
            for t, target in enumerate(cfg["targets"]):
                size, add = (8, 16, 32)[(j+t) % 3], bool((j+t) % 2)
                rejected = dict(no_pair=0, duplicate=0)
                for i in ordered(edges, target, label):
                    if i in used:
                        continue
                    cells = candidates(pool[i], size, add)
                    if cells is None:
                        rejected["no_pair"] += 1
                        continue
                    if any(periodic_d4_matches(x, *index, max_pixels=threshold)
                           for index in (new, prior) if index is not None for x in cells):
                        rejected["duplicate"] += 1
                        continue
                    lo, hi = map(float, edges[i])
                    roster.append(dict(index=int(i), seed=int(cfg["pool_seed"]+i), target=target,
                                       selection=label, pixels=size, add=add, lower=lo, upper=hi,
                                       predicted_margin=min(target-lo, hi-target), rejected=rejected,
                                       first=len(members), count=len(cells),
                                       sha256=[sha256(x.tobytes()).hexdigest() for x in cells]))
                    used.add(i)
                    members.extend(cells)
                    new = periodic_d4_reference_index(np.stack(members))
                    break
                else:
                    raise ValueError(f"insufficient {label} families at {target}")
        print("Geometry groups selected", len(roster), flush=True)
    return np.stack(members), roster


def audit(cells, roster, cfg, refs):
    if len(roster) != cfg["sample_count"] or len({r["seed"] for r in roster}) != len(roster):
        raise ValueError("unexpected number of independent seeds")
    threshold = int(cfg["exclusion_fraction"] * cells[0].size)
    index = periodic_d4_reference_index(np.concatenate([refs, cells]))
    k = 0
    for j, r in enumerate(roster):
        cell, _ = independent_periodic_field(r["seed"], 64)
        group = candidates(cell.astype(np.uint8), r["pixels"], r["add"])
        if group is None or r["first"] != k or r["count"] != len(group):
            raise ValueError("changed group")
        np.testing.assert_array_equal(group, cells[k:k+len(group)])
        if r["sha256"] != [sha256(x.tobytes()).hexdigest() for x in group]:
            raise ValueError("geometry checksum mismatch")
        for x in group:
            hits = periodic_d4_matches(x, *index, max_pixels=threshold)
            if not hits or any(not k <= y["reference_index"]-len(refs) < k+len(group) for y in hits):
                raise ValueError(f"cross-group match in family {j}")
        k += len(group)
    if k != len(cells):
        raise ValueError("unassigned masks")
    return dict(reference_entries=len(refs), families=len(roster), masks=k,
                reverse_pairs=sum(r["count"] == 5 for r in roster),
                max_pixels=threshold, cross_group_matches=0)


def score(out, cfg):
    import torch
    from phc2d.surrogates.full_cell import FrozenBandAdapter

    spec = yaml.safe_load(Path(cfg["selector"]).read_bytes())
    if torch.cuda.device_count() != 1 or torch.cuda.get_device_name(0) != spec["gpu_name"]:
        raise ValueError("expected the designated RTX 5090 only")
    torch.set_num_threads(cfg["budget"]["threads"])
    model = FrozenBandAdapter(spec["checkpoint"], sha256=spec["checkpoint_sha256"], device="cuda")
    n, b = cfg["pool_size"], cfg["lower_band"] - 1
    step = cfg["budget"]["inference_batch"]
    masks = np.empty((n, 64, 64), dtype=np.uint8)
    edges = np.empty((n, 2))
    started = perf_counter()
    for i in range(0, n, step):
        batch = masks[i:i+step]
        for j in range(len(batch)):
            batch[j] = independent_periodic_field(cfg["pool_seed"] + i + j, 64)[0]
        pred = model.predict(batch)
        edges[i:i+step] = np.stack([pred[:, :, b].max(1), pred[:, :, b+1].min(1)], 1)
    if not np.isfinite(edges).all():
        raise ValueError("nonfinite surrogate")
    with (out / "pool.npz").open("xb") as f:
        np.savez_compressed(f, masks=masks, edges=edges)
    write(out / "scores.json", dict(pool=digest(out / "pool.npz"), config=digest(out / "config.resolved.yaml"),
                                    gpu=torch.cuda.get_device_name(0), checkpoint=spec["checkpoint_sha256"],
                                    model=spec["model_name"], seconds=perf_counter()-started))
    print("Scored", n, "fresh fields. No MPB.", flush=True)


def run(config, out, mode):
    cfg = yaml.safe_load(config.read_bytes())
    verify(cfg["locks"])
    resolved = out / "config.resolved.yaml"
    if mode == "score":
        out.mkdir(parents=True, exist_ok=True)
        with resolved.open("xb") as f:
            f.write(config.read_bytes())
        score(out, cfg)
        return
    if mode != "select":
        raise ValueError("use score or select")
    scores = read(out / "scores.json")
    if not (digest(resolved) == digest(config) == scores["config"]
            and digest(out / "pool.npz") == scores["pool"]):
        raise ValueError("changed pool or configuration")
    refs, sources = reference_bank(cfg)
    with np.load(out / "pool.npz") as pool:
        cells, roster = choose(pool["masks"], pool["edges"], cfg, refs)
    summary = audit(cells, roster, cfg, refs)
    with (out / "choices.npy").open("xb") as f:
        np.save(f, cells)
    write(out / "roster.json", roster)
    write(out / "references.json", sources)
    write(out / "split_check.json", summary)
    locks = dict(cfg["locks"])
    for p in (resolved, Path(__file__), out / "scores.json", out / "pool.npz", out / "choices.npy",
              out / "roster.json", out / "references.json", out / "split_check.json"):
        locks[p.resolve().relative_to(Path.cwd()).as_posix()] = digest(p)
    verify(locks)
    write(out / "geometry_lock.json", locks)
    print(summary, digest(out / "geometry_lock.json"), flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])

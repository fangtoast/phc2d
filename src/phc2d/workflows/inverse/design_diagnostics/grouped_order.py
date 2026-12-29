"""Controlled sibling supervision on grouped development folds."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import yaml

from phc2d.data.periodic_geometry import periodic_d4_matches, periodic_d4_reference_index

from .spectral_replay import digest


def fold_plan(eligible, sources, *, folds, sizes, seed, **_):
    """Round-robin by source, with nested training sets in every fold."""
    rng = np.random.default_rng(seed)
    ids = np.flatnonzero(eligible)
    strata = np.asarray(sources)
    order = np.concatenate([rng.permutation(ids[strata[ids] == source])
                            for source in np.unique(strata[ids])])
    result = []
    for fold in range(folds):
        valid = order[fold::folds]
        pool = np.setdiff1d(ids, valid)
        if len(pool) < max(sizes):
            raise ValueError("insufficient training families")
        shuffled = rng.permutation(pool)
        result.append(dict(valid=valid.tolist(),
                           train={str(n): shuffled[:n].tolist() for n in sizes}))
    return result


def history_groups(path, pairs, band):
    lookup = {}
    with open(path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["state"] == "usable":
                key = (row["parent_sha256"], row["child_sha256"], int(row["band"]))
                lookup.setdefault(key, set()).add(row["group"])
    groups = []
    for pair, index in zip(pairs, band, strict=True):
        a, b = [hashlib.sha256(x.tobytes()).hexdigest() for x in pair]
        group, = lookup[a, b, int(index)+1]
        groups.append(group)
    return np.array(groups)


def isolate(history, groups, masks, families, fraction):
    """Purge full historical lineages matching any parent or either child."""
    flat = history.reshape(-1, *history.shape[-2:])
    current = masks.reshape(-1, *masks.shape[-2:])
    if len(set(families)) != len(families):
        raise ValueError("repeated development family")
    ref = periodic_d4_reference_index(np.concatenate([flat, current]))
    excluded = set(families)
    matches = []
    for i, mask in enumerate(current):
        for match in periodic_d4_matches(mask, *ref, max_pixels=int(mask.size * fraction)):
            j = match["reference_index"]
            if j < len(flat):
                excluded.add(groups[j//2])
                matches.append([i, j, match["distance_pixels"]])
            elif (j-len(flat))//masks.shape[1] != i//masks.shape[1]:
                raise ValueError(f"development families overlap at {i}, {j-len(flat)}")
    keep = np.flatnonzero(~np.isin(groups, list(excluded)))
    return keep, matches


def load_arrays(cfg):
    dev = Path(cfg["development"])
    with np.load(cfg["training"]) as z:
        h = int(z["h"])
        history = {k: z[k][:h] for k in ("x", "omega", "band")}
        k = z["k"]
    with np.load(dev / "development.npz") as masks:
        parent, children = masks["parents"], masks["children"]
        x = np.concatenate([parent[:, None], children.reshape(len(parent), 2, *parent.shape[1:])], 1)
    with np.load(dev / "aligned_64.npz") as z:
        np.testing.assert_array_equal(k, z["k"].astype(k.dtype))
        data = {key: z[key] for key in ("omega", "edges", "error", "converged", "split")}
    return history, x, k, data


def prepare(out, cfg):
    dev = Path(cfg["development"])
    paths = [Path(cfg["training"]), Path(cfg["historical"]), out / "config.resolved.yaml",
             dev / "development.npz", dev / "aligned_64.npz", dev / "development.json"]
    history, x, _, data = load_arrays(cfg)
    rows = json.loads((dev / "development.json").read_text())
    for i, masks in enumerate(x):
        for j, row in enumerate(rows[2*i:2*i+2]):
            if (row["split"] != data["split"][i] or row["group"] != rows[2*i]["group"]
                    or row["parent_sha256"] != hashlib.sha256(masks[0].tobytes()).hexdigest()
                    or row["sha256"] != hashlib.sha256(masks[j+1].tobytes()).hexdigest()):
                raise ValueError("mismatched development identity")
    families = [r["group"] for r in rows[::2]]
    groups = history_groups(cfg["historical"], history["x"], history["band"])
    keep, hits = isolate(history["x"], groups, x, families, cfg["partition"]["exclude_fraction"])
    eligible = (data["split"] == "train") & data["converged"].all(1)
    folds = fold_plan(eligible, [r["source"] for r in rows[::2]], **cfg["partition"])
    result = dict(hashes={p.as_posix(): digest(p) for p in paths}, folds=folds,
                  keep=keep.tolist(), original_history=len(groups), matches=hits,
                  families=families, eligible=np.flatnonzero(eligible).tolist())
    with (out / "freeze.json").open("x") as f:
        json.dump(result, f, indent=2)
    print("retained history", len(keep), "qualifying families", int(eligible.sum()), flush=True)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    prepare(root, yaml.safe_load((root / "config.resolved.yaml").read_text()))

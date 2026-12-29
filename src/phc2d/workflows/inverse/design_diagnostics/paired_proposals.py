"""Propose a shared pair of localized boundary edits from parent measurements only."""
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.inverse.local_edits import matched_boundaries
from .edit_direction import digest, verify
from .edit_pairs import edit_scores
from .online_parent import read, write


def distance(points, center, shape):
    d = np.abs(points - center)
    return (np.minimum(d, np.asarray(shape) - d)**2).sum(axis=-1)


def patches(parent, size, add, extra):
    """Keep the original anchors and cover other sites on the periodic boundary."""
    from scipy.ndimage import minimum_filter

    if parent.shape != (64, 64) or not np.isin(parent, [0, 1]).all() or size not in (8, 16, 32):
        raise ValueError("invalid cell or dose")
    anchors = matched_boundaries(parent, size, add=add)
    if anchors is None:
        raise ValueError("missing original anchors")
    masks = [item[0] for item in reversed(anchors)]
    centers = [item[1] for item in reversed(anchors)]
    phase = parent == (0 if add else 1)
    sites = np.argwhere(phase & ~minimum_filter(phase, size=3, mode="wrap"))
    nearest = np.minimum.reduce([distance(sites, p, parent.shape) for p in centers])
    pixels = np.argwhere(phase)
    seen = {x.tobytes() for x in masks}
    while len(masks) < extra + 2:
        j = int(nearest.argmax())
        if nearest[j] <= 0:
            raise ValueError("too few distinct boundary sites")
        p = sites[j]
        nearest[j] = -1
        d = distance(pixels, p, parent.shape)
        ids = np.argsort(d, kind="stable")[:size]
        if d[ids[-1]] >= 64:
            continue
        child = parent.copy()
        child[tuple(pixels[ids].T)] = int(add)
        if child.tobytes() in seen:
            continue
        seen.add(child.tobytes())
        masks.append(child)
        centers.append(tuple(p))
        nearest = np.minimum(nearest, distance(sites, p, parent.shape))
    result = np.stack(masks)
    change = result.astype(int) - parent
    if (len(seen) != len(masks) or not np.all(change.sum((1, 2)) == (size if add else -size))
            or not np.all(abs(change).sum((1, 2)) == size)):
        raise ValueError("changed area or direction")
    return result, np.asarray(centers)


def pool(row, size, sign, extra):
    blocks, sites = [], []
    for add in (True, False):
        masks, centers = patches(row[0], size, add, extra)
        start = 1 if add == sign else 3
        np.testing.assert_array_equal(masks[:2], row[start:start+2][::-1])
        blocks.append(masks)
        sites.append(centers)
    return np.stack(blocks), np.stack(sites)


def choose(scores):
    """Per-seed gain for each pair, retaining the option to leave the parent unchanged."""
    if (scores.ndim != 3 or scores.shape[0] != 3 or scores.shape[-1] != 2
            or scores.shape[1] < 5 or scores.shape[1] % 2 != 1 or not np.isfinite(scores).all()):
        raise ValueError("expected parent and equally sized directional pools")
    parent = scores[:, :1, None, :]
    positive, negative = np.split(scores[:, 1:], 2, axis=1)
    best = np.maximum(positive[:, :, None, :], negative[:, None, :, :])
    gain = np.maximum(best - parent, 0.).mean(-1)

    def pick(v):
        return np.asarray(np.unravel_index(v.argmax(), v.shape))

    return pick(gain.min(0)), pick(gain.mean(0)), gain


def development(cfg):
    # Do not read the child spectra, previous outcomes or dense reference arrays.
    with np.load(cfg["source"]) as z, np.load(cfg["plan"]) as q:
        x = {key: z[key] for key in ("cells", "ids", "sizes", "add", "parent", "plan", "points", "targets")}
        for key in ("ids", "plan", "parent", "targets"):
            np.testing.assert_array_equal(x[key], q[key])
        np.testing.assert_array_equal(x["points"], q["spread"])
        x["k"] = q["k"][x["plan"]]
    if (x["cells"].shape != (46, 5, 64, 64) or x["k"].shape != (46, 52, 2)
            or x["parent"].shape != x["k"].shape or not np.isfinite(x["parent"]).all()):
        raise ValueError("changed development panel")
    np.testing.assert_array_equal(x["targets"], np.tile(cfg["targets"], (46, 1)))
    banks, centers = zip(*(pool(row, n, add, cfg["new_per_direction"])
                           for row, n, add in zip(x["cells"], x["sizes"], x["add"], strict=True)))
    return x, np.stack(banks), np.stack(centers)


def infer(cfg, x, banks):
    import torch
    from phc2d.models.band.edit_response import build_band_edit

    torch.set_num_threads(cfg["budget"]["threads"])
    if torch.cuda.device_count() != 1 or cfg["budget"]["device"] not in torch.cuda.get_device_name():
        raise ValueError("expected designated GPU")
    root = Path(cfg["weights"])
    net = read(root / "network.json")
    if cfg["seeds"] != net["seeds"] or cfg["band"] != net["band"] or cfg["method"] != "siamese":
        raise ValueError("changed proposal model")

    def tensor(v):
        return torch.as_tensor(v, device="cuda", dtype=torch.float32)

    forecasts = []
    with torch.no_grad():
        lower = torch.tensor([cfg["band"] - 1], device="cuda")
        for seed in cfg["seeds"]:
            model = build_band_edit(bands=net["num_bands"], width=net["width"], antisymmetric=False).cuda().eval()
            with np.load(root / f"siamese_{seed}.npz") as w:
                model.load_state_dict({k: tensor(w[k]) for k in model.state_dict()})
                scale, sigma = tensor(w["scale"]), tensor(w["sigma"])
            batch = []
            for i, bank in enumerate(banks):
                masks = np.concatenate([x["cells"][i, :1], bank.reshape(-1, 64, 64)])
                score = edit_scores(model, cfg["method"], tensor(masks)[None, :, None], lower,
                                    tensor(x["k"][i]), tensor(x["parent"][i:i+1]),
                                    tensor(cfg["targets"]), scale, sigma)
                batch.append(score[0].cpu().numpy())
            forecasts.append(batch)
    result = np.array(forecasts)
    if result.shape != (3, 46, 1 + 2 * banks.shape[2], 2):
        raise ValueError("wrong batch shape")
    np.testing.assert_array_equal(result[1:, :, 0], np.repeat(result[:1, :, 0], 2, axis=0))
    return result


def run(config, out):
    start = perf_counter()
    cfg = yaml.safe_load(config.read_bytes())
    verify(cfg["locks"])
    out.mkdir(parents=True, exist_ok=False)
    resolved = out / "config.resolved.yaml"
    resolved.write_bytes(config.read_bytes())
    x, banks, centers = development(cfg)
    scores = infer(cfg, x, banks)
    robust, avg, gains = (np.stack(seq) for seq in zip(*(choose(s) for s in scores.transpose(1, 0, 2, 3))))
    rng = np.random.default_rng(cfg["random_seed"])
    choices = dict(worst_seed=robust, average=avg, broad=np.zeros_like(avg), thin=np.ones_like(avg),
                   random=rng.integers(2, banks.shape[2], size=avg.shape))
    data = out / "proposals.npz"
    with data.open("xb") as f:
        np.savez_compressed(f, banks=banks, centers=centers, scores=scores, gains=gains,
                            ids=x["ids"], sizes=x["sizes"], points=x["points"], **choices)
    verify(cfg["locks"])
    summary = dict(families=len(banks), proposals_per_direction=banks.shape[2],
                   new_sites=int((robust >= 2).sum()), families_with_new_sites=int((robust >= 2).any(1).sum()),
                   changed_from_average=int((robust != avg).any(1).sum()),
                   seconds=perf_counter()-start, mpb_points=0, physical_result=None)
    if summary["seconds"] > 60 * cfg["budget"]["minutes"]:
        raise TimeoutError("proposal budget exceeded")
    write(out / "preflight.json", summary)
    locks = dict(cfg["locks"])
    for path in (resolved, data, out / "preflight.json", Path(__file__)):
        locks[path.resolve().relative_to(Path.cwd()).as_posix()] = digest(path)
    write(out / "lock.json", locks)
    print(summary, digest(out / "lock.json"))


if __name__ == "__main__":
    if Path(sys.prefix).name != "meep_env" or not __debug__:
        raise RuntimeError("expected Ubuntu meep_env")
    run(Path(sys.argv[1]), Path(sys.argv[2]))

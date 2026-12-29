"""Post-hoc comparison of paired and sibling-ranked edit response checkpoints."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import yaml

from phc2d.models.band.edit_response import build_band_edit
from phc2d.replay.sparse_parent import calibrate_parent
from .edit_pairs import edit_scores
from .generated_spectra import noise_contrast, panel
from .spectral_decisions import center, cohort, read, reconstruct
from .spectral_replay import digest


def check_training(root, net, reference):
    with np.load(reference / "pairs.npz") as data:
        if digest(reference / "pairs.npz") != net["pairs_sha256"]:
            raise ValueError("training data changed")
        pairs = np.load(root / "siblings.npy")
        if (pairs.shape != (net["complete_train_families"], 2)
                or len(np.unique(pairs)) != pairs.size
                or pairs.min() < int(data["h"]) or pairs.max() >= int(data["n"])):
            raise ValueError("invalid paired training indices")
        masks = data["x"][pairs]
        np.testing.assert_array_equal(masks[:, 0, 0], masks[:, 1, 0])
        np.testing.assert_array_equal(data["band"][pairs], net["band"] - 1)
        if not (masks[:, 0, 1] != masks[:, 1, 1]).reshape(len(pairs), -1).any(1).all():
            raise ValueError("identical sibling edits")


def load_weights(root, net, seed, arm):
    import torch

    path = root / f"{arm}_{seed}.pt"
    allowed = [np._core.multiarray.scalar, np.dtype, type(np.dtype("float64"))]
    with torch.serialization.safe_globals(allowed):
        weights = torch.load(path, map_location="cpu", weights_only=True)
    log = read(path.with_suffix(".json"))
    if (weights["config"] != net or weights["seed"] != seed or weights["method"] != arm
            or weights["epoch"] != log["epoch"] or log["epoch"] != np.argmin(log["history"])):
        raise ValueError("wrong checkpoint or epoch")
    model = build_band_edit(bands=net["num_bands"], width=net["width"], antisymmetric=True)
    model.load_state_dict(weights["state"])
    return model.cuda().eval(), weights["scale"].cuda(), weights["sigma"].cuda()


def inputs(cfg, source, name):
    if name.startswith("generated_"):
        seed = int(name.split("_")[1])
        generated = yaml.safe_load((source / "generated.resolved.yaml").read_text())
        data, labels, _, band = panel(Path(generated["source"]), seed, cfg)
        with np.load(source / f"{name}.npz") as ref:
            for key, v in labels.items():
                np.testing.assert_array_equal(ref[key], v)
        return data, band, labels
    label, idx = name.split("_B")
    band = int(idx)
    data = cohort(cfg, label, band)
    edges, errors, conv = data[-1]
    with np.load(source / f"{name}.npz") as ref:
        np.testing.assert_array_equal(ref["edges"], edges)
        if conv is not None:
            np.testing.assert_array_equal(ref["converged"], conv)
            np.testing.assert_array_equal(ref["error"], errors)
    targets = np.asarray(cfg["targets"][band])
    m = np.minimum(targets - edges[..., :1], edges[..., 1:] - targets)
    labels = dict(margin=m, noise=np.arange(len(m)))
    if conv is not None:
        labels.update(converged=conv, error=errors)
    return data, band, labels


def predictions(spec, cfg, net, models, name, data, band):
    import torch

    root, source = Path(spec["ranking"]), Path(spec["spectrum"])
    dev = Path(cfg["development"])
    def t(x):
        return torch.as_tensor(x, device="cuda", dtype=torch.float32)
    masks, k, parent, sparse, _ = data
    x, obs = t(masks).unsqueeze(2), t(sparse)
    lo = torch.full((len(x),), band - 1, device="cuda")
    freq = t(cfg["targets"][band])
    bases = reconstruct(cfg, source, k, obs, t(parent))
    scores = {}
    for seed in net["seeds"]:
        fw = build_band_edit(bands=net["num_bands"], width=net["width"], antisymmetric=False)
        with np.load(dev / f"forward_{seed}.npz") as w:
            fw.load_state_dict({key: t(w[key]) for key in fw.state_dict()})
            proxy = fw.cuda().eval()(x[:, 0], torch.zeros_like(x[:, 0]), lo, t(k))
            bases["center84"] = calibrate_parent(proxy * t(w["sigma"]) + t(w["means"])[lo], center(obs))
        for arm in net["methods"]:
            model, scale, sigma = models[seed, arm]
            for label in spec["inputs"]:
                s = edit_scores(model, "response", x, lo, t(k), bases[label], freq, scale, sigma)
                result = s.cpu().numpy()
                if not np.isfinite(result).all():
                    raise ValueError("non-finite prediction")
                if name == "dev_B8" and label == "known":
                    old = np.load(root / f"{arm}_{seed}.npy")
                    np.testing.assert_allclose(result, old, rtol=0, atol=2e-6)
                    np.testing.assert_array_equal(result.argmax(1), old.argmax(1))
                scores.setdefault(f"{label}/{arm}", []).append(result)
    with np.load(source / f"{name}.npz") as ref:
        for label in spec["inputs"]:
            for arm in spec["comparators"]:
                scores[f"{label}/{arm}"] = ref[f"original/{arm}/{label}"]
    return {key: np.asarray(v) for key, v in scores.items()}


def training_order(out, root, net, dev, models):
    """Replay the actual paired training rows and validation rows on the common grid."""
    import torch

    with np.load(dev / "pairs.npz") as data:
        validation = np.arange(int(data["n"]), len(data["band"])).reshape(-1, 2)
        index = np.concatenate([np.load(root / "siblings.npy"), validation])
        p, w = data["x"][index], data["omega"][index]
        lo = torch.as_tensor(data["band"][index[:, 0]], device="cuda")
        k = torch.as_tensor(data["k"], device="cuda")
    np.testing.assert_array_equal(p[:, 0, 0], p[:, 1, 0])
    np.testing.assert_array_equal(w[:, 0, 0], w[:, 1, 0])
    x = torch.as_tensor(np.concatenate([p[:, :1, 0], p[:, :, 1]], axis=1),
                        device="cuda", dtype=torch.float32)
    truth = np.concatenate([w[:, :1, 0], w[:, :, 1]], axis=1).astype(float)
    parent = torch.as_tensor(w[:, 0, 0], device="cuda")
    freq = torch.tensor(net["targets"], device="cuda")
    targets = np.asarray(net["targets"])
    margin = np.minimum(targets - truth[..., 0].max(2)[..., None],
                        truth[..., 1].min(2)[..., None] - targets)
    scores = {}
    for arm in net["methods"]:
        rows = []
        for seed in net["seeds"]:
            model, scale, sigma = models[seed, arm]
            pred = edit_scores(model, "response", x, lo, k, parent, freq, scale, sigma).cpu().numpy()
            original = np.load(root / f"{arm}_{seed}.npy")
            np.testing.assert_allclose(pred[-len(validation):], original, atol=2e-6, rtol=0)
            rows.append(pred)
        scores[arm] = np.stack(rows)
    np.savez_compressed(out / "training_order.npz", **scores, margin=margin, index=index)
    return len(validation)


def infer(out):
    import torch

    start = perf_counter()
    spec = yaml.safe_load((out / "config.resolved.yaml").read_text())
    root, source = Path(spec["ranking"]), Path(spec["spectrum"])
    net = yaml.safe_load((root / "config.resolved.yaml").read_text())
    cfg = yaml.safe_load((source / "config.resolved.yaml").read_text())
    dev = Path(cfg["development"])
    meta = read(source / "run.meta.json")
    for file, expected in {**meta["checkpoints"], "config.resolved.yaml": meta["config_sha256"]}.items():
        if digest(source / file) != expected:
            raise ValueError("103 estimator changed")
    if (read(dev / "network.json")["seeds"] != net["seeds"]
            or cfg["targets"][net["band"]] != net["targets"]):
        raise ValueError("seed or frequency mismatch")
    check_training(root, net, dev)
    device = torch.cuda.get_device_name(0)
    if spec["budget"]["gpu"] not in device:
        raise RuntimeError(device)
    torch.set_num_threads(3)
    models = {(s, arm): load_weights(root, net, s, arm)
              for s in net["seeds"] for arm in net["methods"]}
    paths = [root / f"{arm}_{s}.pt" for s, arm in models]
    paths += [root / "config.resolved.yaml", root / "siblings.npy", dev / "pairs.npz",
              out / "config.resolved.yaml", source / "run.meta.json"]
    paths += [source / f"{name}.npz" for name in spec["panels"]]
    paths += [source / "residual.json"]
    paths += [dev / f"forward_{s}.npz" for s in net["seeds"]]
    hashes = {p.as_posix(): digest(p) for p in paths}
    with (out / "freeze.json").open("x") as f:
        json.dump(hashes, f, indent=2)
    with torch.no_grad():
        validation_count = training_order(out, root, net, dev, models)
    elapsed = {}
    for name in spec["panels"]:
        tick = perf_counter()
        data, band, labels = inputs(cfg, source, name)
        with torch.no_grad():
            scores = predictions(spec, cfg, net, models, name, data, band)
        np.savez_compressed(out / f"{name}.npz", **labels, **scores)
        elapsed[name] = perf_counter() - tick
        print(name, len(data[0]), elapsed[name], flush=True)
    info = dict(seconds=perf_counter()-start, device=device, torch=torch.__version__,
                panels=elapsed, development_actions_checked=len(net["targets"])*len(models)*validation_count,
                inputs=digest(out / "freeze.json"))
    (out / "run.meta.json").write_text(json.dumps(info, indent=2))


if __name__ == "__main__":
    infer(Path(sys.argv[1]))

"""Recover frozen edits' frequency shifts, checking the original margin predictions."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from phc2d.models.band.edit_response import build_band_edit, response_edges
from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .online_parent import read
from .query_budget import interpolate
from .spectral_replay import digest, support_index


def shifts(model, method, x, k, scale, sigma):
    """Return signed changes [parent, edit, wave vector, band] before edge reduction."""
    import torch

    a = x[:, :1].expand_as(x)[:, 1:].flatten(0, 1)
    b = x[:, 1:].flatten(0, 1)
    band = torch.full((len(a),), 7, device=x.device)
    if method in ("forward", "siamese"):
        both = torch.cat([a, b])
        u, v = model(both, torch.zeros_like(both), band.repeat(2), k).chunk(2)
        delta = (v-u)*(sigma if method == "forward" else scale)
    elif method in ("paired", "response"):
        delta = model(a, b, band, k)*scale
    else:
        raise ValueError("unexpected model")
    return delta.reshape(len(x), 2, len(k), 2)


def scores(parent, change, freq):
    import torch

    original = torch.stack(response_edges(parent, 0), dim=-1)
    child = torch.stack(response_edges(parent[:, None], change), dim=-1)
    edge = torch.cat((original[:, None], child), 1)
    return torch.minimum(freq-edge[..., :1], edge[..., 1:]-freq)


def weights(panel, main, transfer, ids):
    """Yield each original checkpoint with its exact validation indices."""
    import torch

    if panel == "dev":
        root = Path(main["reference"])
        freeze = read(root/"freeze.json")
        base = yaml.safe_load((root/"config.resolved.yaml").read_text())
        np.testing.assert_array_equal(ids, freeze["eligible"])
        for method in main["methods"]:
            folder = Path(main["reference" if method == "siamese" else "response"])
            meta = read(folder/"run.meta.json")
            for fold, split in enumerate(freeze["folds"]):
                val = np.searchsorted(ids, split["valid"])
                np.testing.assert_array_equal(ids[val], split["valid"])
                for j, seed in enumerate(base["seeds"]):
                    name = f"f{fold}_30_{seed}_{method}"
                    file = folder/(name+".pt")
                    if digest(file) != meta["fits"][name]["weights"]:
                        raise ValueError("checkpoint changed")
                    ck = torch.load(file, weights_only=True)
                    if ck["fit"] != name or ck["model"]["antisymmetric"] != (method == "paired"):
                        raise ValueError("invalid fit")
                    model = build_band_edit(**ck["model"]).cuda()
                    model.load_state_dict(ck["state"])
                    yield method, j, val, model.eval(), ck["scale"], None, file
    else:
        cfg = yaml.safe_load((Path(transfer["archive"])/"config.resolved.yaml").read_text())
        folder = Path(cfg["development"])
        net = read(folder/"network.json")
        for fit in transfer["fits"]:
            prefix = "" if fit == "original" else "refit_"
            for method in transfer["methods"]:
                for j, seed in enumerate(net["seeds"]):
                    file = folder/f"{prefix}{method}_{seed}.npz"
                    model = build_band_edit(bands=net["num_bands"], width=net["width"],
                                            antisymmetric=method == "response").cuda()
                    with np.load(file) as w:
                        def tensor(key):
                            return torch.as_tensor(w[key], dtype=torch.float32, device="cuda")
                        model.load_state_dict({k:tensor(k) for k in model.state_dict()})
                        scale, sigma = tensor("scale"), tensor("sigma")
                    yield f"{fit}/{method}", j, np.arange(len(ids)), model.eval(), scale, sigma, file


def predict(panel, z, root, hashes):
    import torch

    main = yaml.safe_load((root/"config.resolved.yaml").read_text())
    transfer = yaml.safe_load((root/"transfer.resolved.yaml").read_text())
    ids, k = z["ids"], z["k"]
    if panel == "dev":
        base = yaml.safe_load((Path(main["reference"])/"config.resolved.yaml").read_text())
        with np.load(Path(base["development"])/"development.npz") as raw:
            cells = np.concatenate([raw["parents"][:, None], raw["children"].reshape(-1, 2, 64, 64)], 1)
    else:
        base = yaml.safe_load((Path(transfer["archive"])/"config.resolved.yaml").read_text())
        path = Path(base["development" if panel=="086_B8" else "replay"])
        cells = np.load(path/"choices.npy").reshape(-1, 3, 64, 64)
    x = torch.as_tensor(cells[ids], dtype=torch.float32, device="cuda").unsqueeze(2)
    grid = torch.as_tensor(k, device="cuda")
    freq = torch.as_tensor(z["targets"], dtype=torch.float32, device="cuda")
    support = support_index(k, parent_grid(9, boundary=True))
    sampler = BandSampler(k, support, np.zeros((2, len(k), 2)), main["acquisition"])
    plan, values = z["plan/adaptive52"], z["values/adaptive52"]
    parent = interpolate(sampler, plan, values, k)
    n = 9 if panel == "dev" else 3
    delta, check = {}, {}
    for name, j, val, model, scale, sigma, file in weights(panel, main, transfer, ids):
        hashes[str(file)] = digest(file)
        if name not in delta:
            delta[name] = np.full((n, len(ids), 2, 52, 2), np.nan, np.float32)
            check[name] = np.full((n, len(ids), 3, 2), np.nan, np.float32)
        if np.isfinite(check[name][j, val]).any():
            raise ValueError("duplicate assignment")
        d = shifts(model, name.split("/")[-1], x[val], grid, scale, sigma)
        check[name][j, val] = scores(parent[val], d, freq).cpu().numpy()
        delta[name][j, val] = np.take_along_axis(d.cpu().numpy(), plan[val, None, :, None], axis=2)
    for name, d in delta.items():
        if not np.isfinite(d).all():
            raise ValueError("missing assignment")
        means = check[name].reshape(-1, 3, len(ids), 3, 2).mean(1)
        old = z["scores/"+name+"/adaptive52"]
        np.testing.assert_allclose(means, old, rtol=0, atol=1e-7)
        np.testing.assert_array_equal(means.argmax(2), old.argmax(2))
        delta[name] = d.reshape(-1, 3, len(ids), 2, 52, 2).mean(1)
    return delta

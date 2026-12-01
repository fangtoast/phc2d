"""Compare component-update scopes with an existing target-site readout experiment."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import yaml

from phc2d.forward.losses.true_extrema import true_extremum_loss
from phc2d.surrogates.full_cell import FrozenBandAdapter
from phc2d.workflows.forward.training_studies.v51_readout import score
from phc2d.workflows.forward.training_studies.v51_spectrum_cohort import file_sha


def select_parameters(model, scope):
    """Enable only periodic-local parameters, optionally including the final affine."""
    import torch

    if scope not in {"local", "local_projection"}:
        raise ValueError("unknown update scope")
    local = [name for name, _ in model.named_parameters() if name.startswith("blocks.") and ".local." in name]
    if not local:
        raise ValueError("model has no periodic local component")
    enabled = set(local)
    if scope == "local_projection":
        projections = [name for name, layer in model.named_modules()
                       if name.startswith("head.") and isinstance(layer, torch.nn.Linear)]
        if not projections:
            raise ValueError("model has no final affine spectrum projection")
        enabled.update(name for name, _ in model.named_parameters() if name.startswith(projections[-1] + "."))
    for name, parameter in model.named_parameters():
        parameter.requires_grad_(name in enabled)
    return enabled


def _load_data(config, root, selection):
    import h5py

    if file_sha(root / "cohort.npz") != selection["cohort_sha256"]:
        raise ValueError("frozen cohort mismatch")
    with np.load(root / "cohort.npz") as data:
        x = {s: data[s + "_x"] for s in config["counts"]}
        y = {s: data[s + "_y"].astype("f4") for s in config["counts"]}
        k = data["k_points"]
    ids = {s: np.array([r["v51_index"] for r in selection["splits"][s]]) for s in x}
    with h5py.File(config["source_dataset"]) as h:
        ids["k5_val"] = h["idx_val"][:]
        x["k5_val"] = h["material_area_fraction_grid_64"][ids["k5_val"]]
        y["k5_val"] = h["Wh"][ids["k5_val"]].astype("f4")
        if not np.array_equal(k, h["k_points"][:].astype("f4")):
            raise ValueError("k coordinates differ")
    return x, y, ids


def _fit(adapter, xs, labels, batches, params, target):
    import torch

    mean, std = adapter.mean, adapter.std
    norm_y = (labels - mean) / std
    band = target["lower_band"]
    scale = float(std[..., band - 1:band + 1].mean())
    optimizer = torch.optim.Adam([p for p in adapter.model.parameters() if p.requires_grad], lr=params["adam_lr"])
    losses = []
    for indices in batches:
        pred = adapter.predict_torch(xs[indices], standardized=True)
        loss = torch.nn.functional.mse_loss(pred, norm_y[indices]) + params["edge_weight"] * true_extremum_loss(
            pred * std + mean, labels[indices], lower_band=band, tolerance=target["plateau_tolerance"],
            frequency_scale=scale,
        )
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        losses.append(float(loss.detach()))
    return losses


def _load_updates(directory, checkpoint_sha, config, inputs, labels, indices):
    import torch

    old = json.loads((directory / "development_identity.json").read_text(encoding="utf-8"))
    if old != _development_identity(inputs, labels, indices):
        raise ValueError("development membership, geometry or labels differ")
    original_cfg = yaml.safe_load((directory / "config.resolved.yaml").read_text(encoding="utf-8"))
    for key in ("training", "target", "checkpoint_sha256"):
        if config[key] != original_cfg["shared_training"][key]:
            raise ValueError(f"original training contract changed: {key}")
    updates = torch.load(directory / "updates.pt", map_location="cpu", weights_only=True)
    if checkpoint_sha != updates["source_sha256"]:
        raise ValueError("source model changed")
    return updates["updates"]


def _development_identity(inputs, labels, indices):
    identity = {}
    for name, values in (("inputs", inputs), ("labels", labels), ("indices", indices)):
        arr = np.ascontiguousarray(values)
        identity[name] = {"shape": list(arr.shape), "dtype": str(arr.dtype),
                          "sha256": hashlib.sha256(arr.tobytes()).hexdigest()}
    return identity


def run(config_path, output, device, replay=None):
    import torch

    spec = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    cfg = yaml.safe_load(Path(spec["training_config"]).read_text(encoding="utf-8"))
    root = Path(spec["source_run"])
    selection = json.loads((root / "selection.json").read_text(encoding="utf-8"))
    params, target = cfg["training"], cfg["target"]
    x, y, ids = _load_data(cfg, root, selection)
    original_updates = None
    if replay is not None:
        if output.resolve() == replay.resolve():
            raise ValueError("use a separate output directory for frozen replay")
        original_updates = _load_updates(replay, cfg["checkpoint_sha256"], cfg, x["development"],
                                        y["development"], ids["development"])
    torch.manual_seed(params["seed"])
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    train_x = torch.as_tensor(x["development"], device=device, dtype=torch.float32)
    train_y = torch.as_tensor(y["development"], device=device)
    generator = torch.Generator().manual_seed(params["seed"])
    batches = [torch.randperm(len(train_y), generator=generator)[:params["batch_size"]].to(device)
               for _ in range(params["steps"])]
    output.mkdir(parents=True, exist_ok=True)
    identity = _development_identity(x["development"], y["development"], ids["development"])
    (output / "development_identity.json").write_text(json.dumps(identity, indent=2) + "\n", encoding="utf-8")
    normalized = {"supplement": spec, "shared_training": cfg}
    (output / "config.resolved.yaml").write_text(yaml.safe_dump(normalized, sort_keys=False), encoding="utf-8")
    np.save(output / "training_batches.npy", np.stack([b.cpu().numpy() for b in batches]))
    reports, metadata, states, predictions, history = {}, {}, {}, {}, []
    for method in spec["arms"]:
        adapter = FrozenBandAdapter(cfg["source_checkpoint"], sha256=cfg["checkpoint_sha256"], device=device)
        trainable = select_parameters(adapter.model, method)
        initial = {k: v.detach().clone() for k, v in adapter.model.state_dict().items()}
        if method == spec["arms"][0]:
            for split, masks in x.items():
                predictions[f"initial_{split}"] = np.concatenate(
                    [adapter.predict(masks[i:i + 32]) for i in range(0, len(masks), 32)])
        start = perf_counter()
        if original_updates is None:
            losses = _fit(adapter, train_x, train_y, batches, params, target)
        else:
            changes = original_updates[method]
            if set(changes) != trainable:
                raise ValueError("frozen update keys do not match the requested scope")
            adapter.model.load_state_dict({**initial, **changes}, strict=True)
            losses = []
        elapsed = perf_counter() - start
        final = adapter.model.state_dict()
        updated = {k for k, tensor in final.items() if not torch.equal(initial[k], tensor)}
        if updated != trainable:
            raise ValueError("actual updated tensors differ from declared scope")
        states[method] = {k: final[k].detach().cpu() for k in sorted(updated)}
        history.extend({"arm": method, "step": j + 1, "loss": loss} for j, loss in enumerate(losses))
        metadata[method] = {"training_seconds": elapsed if original_updates is None else 0.0, "keys": sorted(updated),
                            "trainable_parameters": sum(final[k].numel() for k in updated)}
        reports[method] = {}
        for split, masks in x.items():
            pred = np.concatenate([adapter.predict(masks[i:i + 32]) for i in range(0, len(masks), 32)])
            predictions[method + "_" + split] = pred
            reports[method][split] = score(y[split], pred, ids[split], target)
        print(method, metadata[method]["trainable_parameters"], elapsed, flush=True)
    with np.load(root / "predictions.npz") as reference:
        checks = {}
        for split in x:
            base = reference["base_" + split]
            delta = float(np.max(np.abs(base - predictions["initial_" + split])))
            if delta > 5e-6:
                raise ValueError(f"reference initial predictions differ on {split}: {delta}")
            checks[split] = delta
    controls = json.loads((root / "metrics.json").read_text(encoding="utf-8"))
    base_k5 = controls["base"]["k5_val"]["mre_b2_b10_pct"]
    readout = controls[spec["reference"]]["validation"]
    passing = {}
    for method, evaluated in reports.items():
        result = evaluated["validation"]
        passing[method] = {
            "validation_margin_mae": result["margin_mae"] < readout["margin_mae"],
            "top64": result["top64"] >= readout["top64"],
            "k5_mre": evaluated["k5_val"]["mre_b2_b10_pct"] <= base_k5 * (1 + spec["comparison"]["max_source_relative_mre_regression_pct"] / 100),
        }
    torch.save({"source_sha256": cfg["checkpoint_sha256"], "updates": states}, output / "updates.pt")
    if history:
        with (output / "history.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(history[0]))
            writer.writeheader()
            writer.writerows(history)
    np.savez_compressed(output / "predictions.npz", **predictions)
    meta = {"arms": metadata, "max_base_replay_deviation": checks, "torch": str(torch.__version__),
            "device": torch.cuda.get_device_name(device) if str(device).startswith("cuda") else "cpu",
            "selection_sha256": file_sha(root / "selection.json"), "cohort_sha256": selection["cohort_sha256"],
            "source_checkpoint_sha256": cfg["checkpoint_sha256"], "main_metrics_sha256": file_sha(root / "metrics.json"),
            "batches_sha256": file_sha(output / "training_batches.npy"),
            "replay_updates_sha256": file_sha(replay / "updates.pt") if replay is not None else None}
    for name, result in (("metrics", reports), ("run.meta", meta), ("results", passing)):
        (output / (name + ".json")).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", required=True)
    parser.add_argument("--replay", type=Path, help="reuse completed update tensors after verifying the original development rows")
    args = parser.parse_args()
    run(args.config, args.output, args.device, args.replay)

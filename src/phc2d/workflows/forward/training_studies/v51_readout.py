"""Fit and compare final affine readouts using a frozen, archived full-spectrum cohort."""

import argparse
import copy
import csv
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256 as file_sha
from phc2d.forward.losses.true_extrema import true_extremum_loss


def score(truth, pred, indices, target):
    band, f, tol = target["lower_band"], target["frequency"], target["plateau_tolerance"]
    def edges(spectrum):
        return np.stack((spectrum[:, :, band - 1].max(1), spectrum[:, :, band].min(1)), 1)
    y, z = edges(truth), edges(pred)
    margin = np.minimum(f - y[:, 0], y[:, 1] - f)
    score = np.minimum(f - z[:, 0], z[:, 1] - f)
    pos, pred_pos = margin > 0, score > 0
    order = np.lexsort((indices, -score))
    sites = np.stack((pred[:, :, band - 1].argmax(1), pred[:, :, band].argmin(1)), axis=1)
    vals = np.stack((truth[np.arange(len(y)), sites[:, 0], band - 1],
                     truth[np.arange(len(y)), sites[:, 1], band]), axis=1)
    return {
        "n": len(y), "positive": int(pos.sum()), "top64": int(pos[order[:64]].sum()),
        "top16": int(pos[order[:16]].sum()),
        "tp": int((pos & pred_pos).sum()), "fp": int((~pos & pred_pos).sum()),
        "fn": int((pos & ~pred_pos).sum()), "tn": int((~pos & ~pred_pos).sum()),
        "edge_mae": abs(z - y).mean(0).tolist(), "edge_bias": (z - y).mean(0).tolist(),
        "true_site_accuracy": (abs(vals - y) <= tol).mean(0).tolist(),
        "margin_mae": float(abs(score - margin).mean()),
        "mre_b2_b10_pct": float((abs(pred[:, :, 1:] - truth[:, :, 1:])
                                 / np.maximum(abs(truth[:, :, 1:]), 1e-8)).mean() * 100),
        "top64_ids": indices[order[:64]].tolist(),
    }


def run(config_path, output):
    import h5py
    import torch
    from phc2d.forward.checkpoints import load_full_cell_checkpoint
    from phc2d.forward.inference import forward_full_cell_model
    from phc2d.models import build_model, get_model_spec

    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    params, target = config["training"], config["target"]
    checkpoint = Path(config["source_checkpoint"])
    assert file_sha(checkpoint) == config["checkpoint_sha256"]
    k5_source = json.loads((checkpoint.parent / "run.meta.json").read_text(encoding="utf-8"))
    assert file_sha(Path(config["source_dataset"])) == k5_source["dataset_sha256"]
    selection = json.loads((output / "selection.json").read_text(encoding="utf-8"))
    assert file_sha(output / "cohort.npz") == selection["cohort_sha256"]
    with np.load(output / "cohort.npz") as data:
        x = {s: data[s + "_x"] for s in config["counts"]}
        y = {s: data[s + "_y"].astype(np.float32) for s in config["counts"]}
        k = data["k_points"]
    ids = {s: np.array([r["v51_index"] for r in selection["splits"][s]]) for s in x}
    with h5py.File(config["source_dataset"]) as h:
        ids["k5_val"] = np.asarray(h["idx_val"], dtype=int)
        x["k5_val"] = np.asarray(h["material_area_fraction_grid_64"][ids["k5_val"]])
        y["k5_val"] = np.asarray(h["Wh"][ids["k5_val"]], dtype=np.float32)
        assert np.array_equal(k, h["k_points"][:].astype(np.float32))
    torch.manual_seed(params["seed"])
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    payload = load_full_cell_checkpoint(checkpoint, device="cpu", torch=torch)
    model = build_model(payload["model_name"], input_shape=payload["input_shape"],
                        output_shape=payload["output_shape"], **payload["model_params"])
    model.load_state_dict(payload["state_dict"], strict=True)
    model.requires_grad_(False).eval().to(device)
    spec = get_model_spec(payload["model_name"])
    kt = torch.tensor(k, device=device) if spec.accepts_k_points else None
    name, affine = [(n, l) for n, l in model.named_modules()
                    if n.startswith("head.") and isinstance(l, torch.nn.Linear)][-1]
    mean, std = [payload[n].to(device) for n in ("target_mean", "target_std")]
    shape = y["development"].shape[1:]
    assert affine.out_features == int(np.prod(shape))
    features = {}
    with torch.no_grad():
        for split, masks in x.items():
            chunks = []
            for block in torch.as_tensor(masks, dtype=torch.float32).split(32):
                with affine.register_forward_pre_hook(lambda module, args: chunks.append(args[0].detach())):
                    orig = forward_full_cell_model(model, block.to(device), model_spec=spec,
                                                   k_points=kt, lane_index=None, torch=torch)
                torch.testing.assert_close(affine(chunks[-1]).reshape(-1, *shape), orig)
            features[split] = torch.cat(chunks)
    train_y = torch.tensor(y["development"], device=device)
    normalized = (train_y - mean) / std
    band = target["lower_band"]
    scale = float(std[..., band-1:band+1].mean())
    generator = torch.Generator().manual_seed(params["seed"])
    batches = [torch.randperm(len(train_y), generator=generator)[:params["batch_size"]].to(device)
               for _ in range(params["steps"])]
    timings, history, reports, predictions, states = {}, [], {}, {}, {}
    for method in ("base", "spectrum", "true_extrema"):
        head = copy.deepcopy(affine)
        start = perf_counter()
        if method != "base":
            head.requires_grad_(True)
            optimizer = torch.optim.Adam(head.parameters(), lr=params["adam_lr"])
            for step, batch in enumerate(batches):
                normpred = head(features["development"][batch]).reshape(-1, *shape)
                loss = torch.nn.functional.mse_loss(normpred, normalized[batch])
                if method == "true_extrema":
                    loss = loss + params["edge_weight"] * true_extremum_loss(
                        normpred * std + mean, train_y[batch], lower_band=band,
                        tolerance=target["plateau_tolerance"], frequency_scale=scale)
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                history.append({"arm": method, "step": step + 1, "loss": float(loss.detach())})
            states[method] = {n: tensor.detach().cpu() for n, tensor in head.state_dict().items()}
        timings[method] = perf_counter() - start
        reports[method] = {}
        with torch.no_grad():
            for split in x:
                pred = (head(features[split]).reshape(-1, *shape) * std + mean).cpu().numpy()
                predictions[method + "_" + split] = pred
                reports[method][split] = score(y[split], pred, ids[split], target)
    baseline, regular, candidate = [reports[m]["validation"] for m in ("base", "spectrum", "true_extrema")]
    gate = config["next_stage_gate"]
    decisions = {"margin_mae": candidate["margin_mae"] < min(baseline["margin_mae"], regular["margin_mae"]),
                 "top64": candidate["top64"] >= max(baseline["top64"], regular["top64"]),
                 "source_mre": reports["true_extrema"]["k5_val"]["mre_b2_b10_pct"] <=
                 (1 + gate["k5_mre_regression_relative_pct_max"]/100) * reports["base"]["k5_val"]["mre_b2_b10_pct"]}
    meta = {"checkpoint_sha256": config["checkpoint_sha256"], "selection_sha256": file_sha(output/"selection.json"),
            "torch": str(torch.__version__), "device": torch.cuda.get_device_name() if device.type=="cuda" else "cpu",
            "affine_module": name, "trainable_parameters": sum(p.numel() for p in affine.parameters()),
            "head_training_seconds": timings, "fixed_k5_frequency_scale": scale,
            "k5_dataset_sha256": k5_source["dataset_sha256"]}
    torch.save({"source_sha256": meta["checkpoint_sha256"], "module": name, "states": states}, output / "readouts.pt")
    with (output / "history.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, history[0].keys())
        writer.writeheader()
        writer.writerows(history)
    np.savez_compressed(output / "predictions.npz", **predictions)
    for n, v in (("metrics", reports), ("run.meta", meta), ("results", decisions)):
        (output / f"{n}.json").write_text(json.dumps(v, indent=2), encoding="utf-8")
    (output / "config.resolved.yaml").write_text(config_path.read_text(encoding="utf-8"), encoding="utf-8")
    print(json.dumps({"gates": decisions, "runtime": meta}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.config, args.output)

"""Reproduce the two-seed follow-up to the full component factorial."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.evaluation.component_exchange import exchanged_state, partition_state
from phc2d.surrogates.full_cell import FrozenBandAdapter
from phc2d.workflows.forward.branch_ablation.component_exchange import load_exchange_pools, predict_pool, score_pool


def _mse_recipe(config, out):
    reference = Path(config["source"]) / "base.yaml"
    if file_sha256(reference) != config["source_recipe_sha256"]:
        raise ValueError("source training recipe changed")
    data = yaml.safe_load(reference.read_text(encoding="utf-8"))
    data["experiment"]["experiment_id"] = config["experiment_id"]
    data["training"]["loss"] = "normalized_full_matrix_mse"
    path = out / "mse.yaml"
    if path.exists():
        if yaml.safe_load(path.read_text(encoding="utf-8")) != data:
            raise ValueError("MSE training recipe changed")
    else:
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def _load_seed(config, seed, out, device):
    import torch

    mse = out / f"mse_seed{seed}"
    recipe = _mse_recipe(config, out)
    if not (mse / "results.json").is_file():
        subprocess.run([sys.executable, "-m", "phc2d.forward.full_cell", "--model", "global_local_band_operator_v1",
                        "--seed", str(seed), "--config", str(recipe), "--run-dir", str(mse)], check=True)
    edge = Path(config["source"]) / "base" / f"seed{seed}"
    archives, training, normalized = [], [], []
    for path in (mse, edge):
        archive = json.loads((path / "results.json").read_text(encoding="utf-8"))
        raw = yaml.safe_load((path / "config.resolved.yaml").read_text(encoding="utf-8"))
        raw["experiment"].pop("experiment_id")
        normalized.append(raw)
        archives.append(archive)
        training.append(json.loads((path / "metrics.json").read_text(encoding="utf-8")))
    losses = [r["training"].pop("loss") for r in normalized]
    if (normalized[0] != normalized[1] or losses[0] != "normalized_full_matrix_mse"
            or losses[1]["name"] != "target_pair_edge_huber_v1" or normalized[0]["training"]["seed"] != seed
            or training[0]["train_subset_hash"] != training[1]["train_subset_hash"]
            or training[0]["optimizer_steps"] != training[1]["optimizer_steps"]):
        raise ValueError("unpaired training runs")
    if archives[1]["checkpoint_sha256"] != config["edge_checkpoints"][seed]:
        raise ValueError("stored edge checkpoint changed")
    a, b = (FrozenBandAdapter(p / "model.pt", sha256=r["checkpoint_sha256"], device=device)
            for p, r in zip((mse, edge), archives, strict=True))
    if (a.model_name != b.model_name or a.k_points_sha256 != b.k_points_sha256
            or not torch.equal(a.mean, b.mean) or not torch.equal(a.std, b.std)):
        raise ValueError("incompatible predictor contracts")
    return a, b, {"endpoint_sha256": [r["checkpoint_sha256"] for r in archives],
                  "training_subset_sha256": training[0]["train_subset_hash"],
                  "selected_epoch": [r["checkpoint_epoch"] for r in training],
                  "mse_training_wall_s": training[0]["wall_time_total_s"]}


def run(config_path, output, device):
    import torch

    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    frozen = yaml.safe_load(Path(cfg["main_config"]).read_text(encoding="utf-8"))
    root = Path(frozen["parent"])
    native = yaml.safe_load((root / "mse/config.resolved.yaml").read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    (output / "config.resolved.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    results, rows, arrays = {}, [], {}
    pools = None
    for seed in cfg["edge_checkpoints"]:
        a, b, record = _load_seed(cfg, seed, output, device)
        if pools is None:
            pools = load_exchange_pools(frozen, native, a.k_points_sha256)
        sources = [{k: v.clone() for k, v in net.model.state_dict().items()} for net in (a, b)]
        groups = partition_state(*sources, frozen["groups"])
        record["size_real_scalars"] = {g: sum(sources[0][k].numel() * (2 if sources[0][k].is_complex() else 1)
                                               for k in keys) for g, keys in groups.items()}
        plans = {"mse": [], "edge": list(groups)}
        for group in cfg["intervened_groups"]:
            plans[f"install_{group}"] = [group]
            plans[f"revert_{group}"] = [x for x in groups if x != group]
        scores = {d: {} for d in pools}
        for name, chosen in plans.items():
            a.model.load_state_dict(exchanged_state(*sources, groups, chosen), strict=True)
            for domain, data in pools.items():
                pred = predict_pool(a, data[1], frozen["batch_size"])
                metrics, details = score_pool(pred, data, frozen)
                rows.append({"seed": seed, "domain": domain, "intervention": name, **metrics})
                for field, vector in details.items():
                    arrays[f"{seed}_{domain}_{name}_{field}"] = vector
                scores[domain][name] = metrics["margin_mae"]
        for domain, s in scores.items():
            change = s["edge"] - s["mse"]
            install = s["install_projection"] - s["mse"]
            withdrawal = s["edge"] - s["revert_projection"]
            record[domain] = {"endpoint_change": change, "install_projection": install,
                              "donor_minus_reverted_projection": withdrawal,
                              "install_local": s["install_local"] - s["mse"],
                              "donor_minus_reverted_local": s["edge"] - s["revert_local"]}
            if domain == "k5":
                record[domain]["passes"] = change < -frozen["min_effect"] and min(
                    install / change, withdrawal / change) >= frozen["required_directional_fraction"]
            else:
                record[domain]["passes"] = (min(install, withdrawal) > 0
                    and max(s["install_local"] - s["mse"], s["edge"] - s["revert_local"]) < 0)
        results[seed] = record
        print(f"seed {seed}: {record}", flush=True)
    np.savez_compressed(output / "per_cell.npz", **arrays)
    with (output / "metrics.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (output / "results.json").write_text(json.dumps({
        "config_sha256": file_sha256(config_path), "seeds": results,
        "confirmed": {d: all(r[d]["passes"] for r in results.values()) for d in pools},
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--device", required=True)
    args = parser.parse_args()
    run(args.config, args.output, args.device)

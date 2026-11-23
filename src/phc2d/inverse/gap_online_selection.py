"""Rank an unlabelled geometry pool with a frozen band-edge ensemble."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.models.full_cell_convnext import build_convnext_band_v1


def select(predictions, rows, *, seed: int = 20261124, parent_cap: int = 4) -> dict:
    predictions = np.asarray(predictions)
    if predictions.shape != (3, len(rows), 9, 2) or len(rows) < 64:
        raise ValueError("expected a three-member ensemble for at least 64 candidates")
    if not np.isfinite(predictions).all() or parent_cap < 1:
        raise ValueError("invalid predictions or parent cap")
    rng = np.random.default_rng(seed)
    groups = [f"{r['source']}:{r['source_row']}" if r["proposal"] == "periodic_warp"
              else f"field:{r['seed']}" for r in rows]

    def append_ranked(chosen, ordered, quota):
        count = 0
        for i in ordered:
            i = int(i)
            if i in chosen or sum(groups[k] == groups[i] for k in chosen) >= parent_cap:
                continue
            chosen.append(i)
            count += 1
            if count == quota:
                return
        raise ValueError("candidate pool cannot satisfy acquisition quota")

    random_group = []
    append_ranked(random_group, rng.permutation(len(rows)), 64)
    targeted = []
    means, deviations = {}, {}
    for frequency in (.46, .49):
        margin = np.minimum(frequency - predictions[:, :, 2, 0], predictions[:, :, 2, 1] - frequency)
        means[frequency] = margin.mean(axis=0)
        deviations[frequency] = margin.std(axis=0)
        append_ranked(targeted, np.argsort(-means[frequency], kind="stable"), 16)
    for frequency in (.46, .49):
        append_ranked(targeted, np.argsort(-deviations[frequency], kind="stable"), 8)
    append_ranked(targeted, rng.permutation(len(rows)), 16)
    return {"random": random_group, "target": targeted, "parent_cap": parent_cap,
            "target_frequencies": [.46, .49],
            "predicted_mean_margin": {str(f): means[f].tolist() for f in means},
            "predicted_margin_std": {str(f): deviations[f].tolist() for f in deviations}}


def run(pool: Path, model_dir: Path, output: Path, *, device: str = "cuda",
        seed: int = 20261124) -> dict:
    import torch
    import torch.nn.functional as functional

    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    if file_sha256(pool / "candidates.npz") != manifest["candidate_sha256"]:
        raise ValueError("candidate pool identity mismatch")
    model_result = json.loads((model_dir / "results.json").read_text(encoding="utf8"))
    if (model_result["model_kind"] != "convnext" or model_result["strategy"] != "target"
            or model_result["pool_sha256"] != manifest["validation_pool_sha256"]):
        raise ValueError("predictor is not associated with the frozen source pool")
    with np.load(pool / "candidates.npz") as data:
        masks = data["binary_mask"]
    if len(masks) != len(manifest["candidates"]):
        raise ValueError("candidate manifest count mismatch")
    x = functional.avg_pool2d(torch.from_numpy(masks.astype(np.float32)).unsqueeze(1), 2)
    prediction, checkpoints = [], []
    for member in range(3):
        checkpoint = model_dir / f"round_03_member_{member}.pt"
        model = build_convnext_band_v1(input_shape=(1, *x.shape[-2:]), output_shape=(9, 2),
            stage_dims=(24, 48, 96), stage_depths=(1, 1, 2), stem_stride=2, drop_path=0., dropout=0.)
        model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
        model.to(device).eval()
        with torch.no_grad():
            prediction.append(np.concatenate([model(batch.to(device)).cpu().numpy() for batch in x.split(128)]))
        checkpoints.append(file_sha256(checkpoint))
    selection = select(np.stack(prediction), manifest["candidates"], seed=seed)
    union = sorted(set(selection["random"]) | set(selection["target"]))
    output.mkdir(parents=True)
    np.savez_compressed(output / "selected.npz", binary_mask=masks[union], pool_index=np.asarray(union))
    selection.update(pool_sha256=manifest["candidate_sha256"], model_pool_sha256=model_result["pool_sha256"],
                     selection_seed=seed,
                     checkpoint_sha256=checkpoints, selected_sha256=file_sha256(output / "selected.npz"),
                     union_pool_indices=union)
    (output / "selection.json").write_text(json.dumps(selection, indent=2), encoding="utf8")
    return selection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--seed", type=int, default=20261124)
    args = parser.parse_args()
    result = run(args.pool, args.model_dir, args.output, device=args.device, seed=args.seed)
    print(json.dumps({"random": len(result["random"]), "target": len(result["target"]),
                      "physical_union": len(result["union_pool_indices"])}))


if __name__ == "__main__":
    main()

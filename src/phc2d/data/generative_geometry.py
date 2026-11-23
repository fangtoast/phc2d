"""Reproducible parameterized geometry dataset for the generative pilot.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.generators.full_cell import build_full_cell_structure_spec


FAMILIES = ("single_circle", "single_ellipse", "mirror_double_hole")
GENERATOR_VERSION = "inv_gen_001_geometry_v1"


def _fingerprint(mask: np.ndarray) -> str:
    """Translation and square-symmetry invariant raster fingerprint."""
    variants = [np.rot90(mask, k) for k in range(4)]
    variants.extend(np.fliplr(item) for item in tuple(variants))
    signatures = []
    for variant in variants:
        power = np.abs(np.fft.fft2(variant)) ** 2
        signatures.append(hashlib.sha256(np.round(power, 5).astype('<f8').tobytes()).hexdigest())
    return min(signatures)


def geometry_fingerprint(mask: np.ndarray) -> str:
    """Return the pilot's periodic translation and D4 invariant fingerprint."""
    return _fingerprint(mask)

def _make_structure(family: str, sample_id: str, rng: np.random.Generator):
    fraction = float(rng.uniform(0.10, 0.20))
    center = rng.uniform(-0.5 / 64, 0.5 / 64, size=2)
    if family in {"single_circle", "single_ellipse"}:
        shape = "circle" if family == "single_circle" else "ellipse"
        payload = {
            "shape": shape,
            "air_fraction": fraction,
            "aspect_ratio": 1.0 if shape == "circle" else float(rng.choice([1.25, 1.5, 2.0, 3.0])),
            "angle_deg": 0.0 if shape == "circle" else float(rng.uniform(0, 45)),
            "center": center.tolist(),
        }
        generator_family = "analytic_single_hole_v1"
    else:
        share = float(rng.uniform(0.4, 0.6))
        radii = np.sqrt(fraction * np.array([share, 1.0 - share]) / math.pi)
        separation = float(rng.uniform(0.30, 0.46))
        angle = float(rng.uniform(0, math.pi))
        offset = 0.5 * separation * np.array([math.cos(angle), math.sin(angle)])
        centers = [center - offset, center + offset]
        delta = (centers[1] - centers[0] + 0.5) % 1.0 - 0.5
        if np.linalg.norm(delta) - radii.sum() < 3.0 / 64:
            raise ValueError("double holes violate periodic minimum wall")
        payload = {"holes": [
            {"center_x": float(c[0]), "center_y": float(c[1]), "radius": float(r), "modes": []}
            for c, r in zip(centers, radii)
        ]}
        generator_family = "binary_polar_holes"
    return build_full_cell_structure_spec(
        sample_id=sample_id, family=generator_family, material_kind="binary",
        payload=payload, metadata={"pilot_family": family, "generator_version": GENERATOR_VERSION},
        epsilon_air=1.0, epsilon_material=8.9,
    )


def _shift_structure(structure: Any, sample_id: str, dx: int, dy: int):
    payload = json.loads(json.dumps(structure.parameters))
    if structure.generator_family == "analytic_single_hole_v1":
        payload["center"] = [payload["center"][0] + dx / 64, payload["center"][1] + dy / 64]
    else:
        for hole in payload["holes"]:
            hole["center_x"] += dx / 64
            hole["center_y"] += dy / 64
    return build_full_cell_structure_spec(
        sample_id=sample_id, family=structure.generator_family, material_kind="binary",
        payload=payload, metadata=structure.metadata, epsilon_air=1.0, epsilon_material=8.9,
    )


def generate_pilot_dataset(
    output_path: str | Path, *, seed: int = 20261117,
    bases_per_family: int = 100, views_per_base: int = 10,
) -> dict[str, Any]:
    """Generate a grouped NPZ dataset with exact reproducible structure records."""
    if bases_per_family < 10 or bases_per_family % 10:
        raise ValueError("bases_per_family must be a positive multiple of 10")
    if not 1 <= views_per_base <= 4096:
        raise ValueError("views_per_base must be in 1..4096")
    path = Path(output_path)
    if path.exists():
        raise FileExistsError(path)
    rng = np.random.default_rng(seed)
    masks, ids, base_ids, family_ids, splits, records, fingerprints = [], [], [], [], [], [], []
    seen: set[str] = set()
    attempts = 0
    for family in FAMILIES:
        for base_index in range(bases_per_family):
            base_id = f"{family}_{base_index:04d}"
            split = "train" if base_index < bases_per_family * 8 // 10 else (
                "val" if base_index < bases_per_family * 9 // 10 else "test"
            )
            for _ in range(5000):
                attempts += 1
                try:
                    structure = _make_structure(family, base_id, rng)
                    mask = structure.rasterize((64, 64)).astype(np.uint8)
                except ValueError:
                    continue
                fingerprint = _fingerprint(mask)
                if fingerprint not in seen:
                    seen.add(fingerprint)
                    break
            else:
                raise RuntimeError(f"could not generate distinct base {base_id}")
            offsets = rng.choice(4095, size=views_per_base - 1, replace=False) + 1
            for view, offset in enumerate([0, *offsets]):
                dx, dy = int(offset % 64), int(offset // 64)
                sample_id = f"{base_id}_v{view:02d}"
                view_structure = _shift_structure(structure, sample_id, dx, dy)
                raster = view_structure.rasterize((64, 64)).astype(np.uint8)
                masks.append(raster)
                ids.append(sample_id)
                base_ids.append(base_id)
                family_ids.append(family)
                splits.append(split)
                records.append(json.dumps(view_structure.to_mapping(), sort_keys=True))
                fingerprints.append(fingerprint)
    split_array = np.asarray(splits)
    payload = {
        "binary_mask": np.stack(masks), "sample_id": np.asarray(ids),
        "base_id": np.asarray(base_ids), "family_id": np.asarray(family_ids),
        "split": split_array, "structure_json": np.asarray(records),
        "base_fingerprint": np.asarray(fingerprints),
        "generator_version": np.asarray(GENERATOR_VERSION), "seed": np.asarray(seed),
    }
    for split in ("train", "val", "test"):
        payload[f"idx_{split}"] = np.flatnonzero(split_array == split)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        np.savez_compressed(handle, **payload)
    return {"path": str(path), "count": len(ids), "base_count": len(seen), "attempts": attempts}


def inspect_pilot_dataset(dataset_path: str | Path, output_directory: str | Path) -> dict[str, Any]:
    """Write sample-aligned derived metadata, a gallery, and split-neighbor audit."""
    from scipy.spatial.distance import cdist
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    source = Path(dataset_path)
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    derived_path = output / "geometry_derived.npz"
    report_path = output / "geometry_audit.json"
    gallery_path = output / "geometry_gallery.png"
    if any(path.exists() for path in (derived_path, report_path, gallery_path)):
        raise FileExistsError("geometry audit output already exists")
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    with np.load(source, allow_pickle=False) as data:
        masks = data["binary_mask"]
        records = data["structure_json"]
        ids = data["sample_id"]
        families = data["family_id"]
        splits = data["split"]
        from phc2d.data.full_cell_spec import FullCellStructureSpec

        hashes = np.asarray([
            FullCellStructureSpec.from_mapping(json.loads(str(record))).geometry_hash
            for record in records
        ])
        with derived_path.open("xb") as handle:
            np.savez_compressed(
                handle, sample_id=ids, epsilon_grid=1.0 + 7.9 * masks.astype(np.float32),
                fill_fraction=masks.mean(axis=(1, 2)), geometry_hash=hashes,
                source_sha256=np.asarray(source_sha),
            )
        base_indices = np.flatnonzero(np.char.endswith(ids, "_v00"))
        base_signatures = [_fingerprint(masks[index]) for index in base_indices]
        split_by_signature: dict[str, set[str]] = {}
        for index, signature in zip(base_indices, base_signatures):
            split_by_signature.setdefault(signature, set()).add(str(splits[index]))
        report: dict[str, Any] = {
            "source_sha256": source_sha,
            "d4_translation_cross_split_collisions": sum(
                len(group) > 1 for group in split_by_signature.values()
            ),
            "nearest_hamming": {},
        }
        for family in FAMILIES:
            family_base = base_indices[families[base_indices] == family]
            train = family_base[splits[family_base] == "train"]
            for split in ("val", "test"):
                target = family_base[splits[family_base] == split]
                distances = cdist(masks[target].reshape(len(target), -1),
                                  masks[train].reshape(len(train), -1), metric="hamming")
                nearest = distances.min(axis=1)
                report["nearest_hamming"][f"{family}_{split}_to_train"] = {
                    "count": len(target), "minimum": float(nearest.min()),
                    "median": float(np.median(nearest)), "p10": float(np.quantile(nearest, 0.1)),
                }
        fig, axes = plt.subplots(len(FAMILIES), 5, figsize=(10, 6))
        for row, family in enumerate(FAMILIES):
            selected = base_indices[families[base_indices] == family][:5]
            for column, index in enumerate(selected):
                axes[row, column].imshow(masks[index], cmap="gray", vmin=0, vmax=1)
                axes[row, column].axis("off")
                if column == 0:
                    axes[row, column].set_title(family)
        fig.tight_layout()
        fig.savefig(gallery_path, dpi=150)
        plt.close(fig)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report

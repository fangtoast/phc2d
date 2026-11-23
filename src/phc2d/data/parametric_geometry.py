"""Fabrication-oriented parametric hole families for INV-GEN-001."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.data.full_cell_spec import FullCellStructureSpec
from phc2d.data.single_hole import single_hole_dimensions
from phc2d.generators.full_cell import build_full_cell_structure_spec


PARAMETRIC_FAMILIES = (
    "single_circle",
    "single_ellipse",
    "double_circle",
    "ellipse_circle_double",
)
GENERATOR_FAMILY = "analytic_parametric_holes_v1"
GENERATOR_VERSION = "inv_gen_001_parametric_v1"


def geometry_fingerprint(mask: np.ndarray) -> str:
    """Return the translation and D4 invariant raster fingerprint."""

    import hashlib

    variants = [np.rot90(mask, k) for k in range(4)]
    variants.extend(np.fliplr(item) for item in tuple(variants))
    signatures = []
    for variant in variants:
        power = np.abs(np.fft.fft2(variant)) ** 2
        signatures.append(hashlib.sha256(np.round(power, 5).astype("<f8").tobytes()).hexdigest())
    return min(signatures)


def _periodic_delta(value: float) -> float:
    return (float(value) + 0.5) % 1.0 - 0.5


def parametric_slot_vector(structure: FullCellStructureSpec) -> np.ndarray:
    """Encode up to two holes as a fixed-width normalized vector."""

    if structure.generator_family != GENERATOR_FAMILY:
        raise ValueError("slot vectors require an analytic parametric structure")
    family_codes = {"circle": 0.0, "ellipse": 1.0}
    values: list[float] = []
    for index in range(2):
        holes = structure.parameters.get("holes", [])
        if index >= len(holes):
            values.extend([0.0] * 7)
            continue
        hole = holes[index]
        shape = str(hole["shape"])
        if shape not in family_codes:
            raise ValueError(f"unsupported parametric hole shape {shape!r}")
        values.extend([
            1.0,
            family_codes[shape],
            float(hole.get("center_x", 0.0)),
            float(hole.get("center_y", 0.0)),
            float(hole["air_fraction"]),
            float(hole.get("aspect_ratio", 1.0)),
            float(hole.get("angle_deg", 0.0)) / 45.0,
        ])
    return np.asarray(values, dtype=np.float32)


def _hole_extent(hole: Mapping[str, Any]) -> float:
    parameters = {
        "shape": str(hole["shape"]),
        "air_fraction": float(hole["air_fraction"]),
        "aspect_ratio": float(hole.get("aspect_ratio", 1.0)),
        "angle_deg": float(hole.get("angle_deg", 0.0)),
        "center": [0.0, 0.0],
    }
    first, second = single_hole_dimensions(parameters)
    return float(max(first, second))


def _validate_holes(holes: Sequence[Mapping[str, Any]], *, minimum_wall: float) -> None:
    if not holes or len(holes) > 2:
        raise ValueError("parametric geometry requires one or two holes")
    extents = [_hole_extent(hole) for hole in holes]
    for hole, extent in zip(holes, extents):
        center = [float(hole.get("center_x", 0.0)), float(hole.get("center_y", 0.0))]
        if not np.isfinite(center).all():
            raise ValueError("hole centres must be finite")
        if extent + minimum_wall >= 0.5:
            raise ValueError("hole leaves no positive periodic wall")
    if len(holes) == 2:
        dx = _periodic_delta(float(holes[0].get("center_x", 0.0)) - float(holes[1].get("center_x", 0.0)))
        dy = _periodic_delta(float(holes[0].get("center_y", 0.0)) - float(holes[1].get("center_y", 0.0)))
        distance = math.hypot(dx, dy)
        if distance - extents[0] - extents[1] < minimum_wall:
            raise ValueError("holes violate the periodic minimum wall")


def build_parametric_hole_spec(
    sample_id: str,
    *,
    family: str,
    holes: Sequence[Mapping[str, Any]],
    prior_layer: str = "D1",
    metadata: Mapping[str, Any] | None = None,
    epsilon_air: float = 1.0,
    epsilon_material: float = 8.9,
    minimum_wall: float = 3.0 / 64.0,
) -> FullCellStructureSpec:
    """Build one validated circle/ellipse structure with stable metadata."""

    if family not in PARAMETRIC_FAMILIES:
        raise ValueError(f"unsupported parametric family {family!r}")
    expected_shapes = {
        "single_circle": ("circle",),
        "single_ellipse": ("ellipse",),
        "double_circle": ("circle", "circle"),
        "ellipse_circle_double": ("ellipse", "circle"),
    }[family]
    normalized = [dict(hole) for hole in holes]
    if tuple(str(hole.get("shape")) for hole in normalized) != expected_shapes:
        raise ValueError(f"family {family!r} has incompatible hole shapes")
    _validate_holes(normalized, minimum_wall=float(minimum_wall))
    payload = {"holes": normalized, "family": family, "minimum_wall": float(minimum_wall)}
    tags = {"generator_version": GENERATOR_VERSION, "family": family}
    tags.update(dict(metadata or {}))
    tags["generator_version"] = GENERATOR_VERSION
    tags["prior_layer"] = str(prior_layer)
    tags["family"] = family
    return build_full_cell_structure_spec(
        sample_id=sample_id,
        family=GENERATOR_FAMILY,
        material_kind="binary",
        payload=payload,
        metadata=tags,
        epsilon_air=epsilon_air,
        epsilon_material=epsilon_material,
    )


def _sample_hole(
    rng: np.random.Generator,
    *,
    shape: str,
    air_fraction: float,
    center: Sequence[float],
    angle_deg: float,
    aspect_ratio: float = 1.0,
) -> dict[str, Any]:
    return {
        "shape": shape,
        "air_fraction": float(air_fraction),
        "aspect_ratio": float(aspect_ratio),
        "angle_deg": float(angle_deg),
        "center_x": float(center[0]),
        "center_y": float(center[1]),
    }


def sample_parametric_structure(
    sample_id: str,
    *,
    family: str,
    rng: np.random.Generator,
    minimum_wall: float = 3.0 / 64.0,
) -> FullCellStructureSpec:
    """Sample one bounded D1 geometry and retry until its periodic walls are valid."""

    total_fraction = float(rng.uniform(0.10, 0.20))
    for _ in range(512):
        if family == "single_circle":
            center = rng.uniform(-0.04, 0.04, size=2)
            holes = [_sample_hole(rng, shape="circle", air_fraction=total_fraction,
                                  center=center, angle_deg=0.0)]
        elif family == "single_ellipse":
            center = rng.uniform(-0.04, 0.04, size=2)
            holes = [_sample_hole(
                rng, shape="ellipse", air_fraction=total_fraction, center=center,
                angle_deg=float(rng.uniform(0.0, 45.0)),
                aspect_ratio=float(rng.choice([1.25, 1.5, 2.0, 3.0])),
            )]
        else:
            share = float(rng.uniform(0.40, 0.60))
            separation = float(rng.uniform(0.30, 0.46))
            angle = float(rng.uniform(0.0, math.pi))
            offset = 0.5 * separation * np.asarray([math.cos(angle), math.sin(angle)])
            center = rng.uniform(-0.02, 0.02, size=2)
            shapes = ("circle", "circle") if family == "double_circle" else ("ellipse", "circle")
            aspect = float(rng.choice([1.25, 1.5, 2.0])) if shapes[0] == "ellipse" else 1.0
            holes = [
                _sample_hole(rng, shape=shapes[0], air_fraction=total_fraction * share,
                             center=center - offset, angle_deg=float(rng.uniform(0.0, 45.0)) if aspect > 1 else 0.0,
                             aspect_ratio=aspect),
                _sample_hole(rng, shape=shapes[1], air_fraction=total_fraction * (1.0 - share),
                             center=center + offset, angle_deg=0.0),
            ]
        try:
            return build_parametric_hole_spec(
                sample_id,
                family=family,
                holes=holes,
                prior_layer="D1",
                metadata={"total_air_fraction_target": total_fraction},
                minimum_wall=minimum_wall,
            )
        except ValueError:
            continue
    raise RuntimeError(f"unable to sample valid {family} structure {sample_id}")


def perturb_parametric_structure(
    structure: FullCellStructureSpec,
    *,
    perturbation: str,
    magnitude: float,
    sample_id: str | None = None,
) -> FullCellStructureSpec:
    """Apply one deterministic fabrication perturbation to a nominal structure."""

    if structure.generator_family != GENERATOR_FAMILY:
        raise ValueError("perturbation requires an analytic parametric structure")
    if perturbation not in {"dilation", "erosion", "shift"}:
        raise ValueError("unsupported perturbation")
    if not np.isfinite(float(magnitude)) or float(magnitude) < 0.0:
        raise ValueError("magnitude must be finite and non-negative")
    original = json.loads(json.dumps(structure.parameters))
    minimum_wall = float(original.get("minimum_wall", 3.0 / 64.0))

    def build_at(requested: float) -> FullCellStructureSpec:
        payload = json.loads(json.dumps(original))
        for hole in payload["holes"]:
            if perturbation in {"dilation", "erosion"}:
                factor = 1.0 + requested if perturbation == "dilation" else 1.0 - requested
                if factor <= 0.0:
                    raise ValueError("erosion removes the hole")
                hole["air_fraction"] = float(hole["air_fraction"]) * factor * factor
            else:
                hole["center_x"] = float(hole.get("center_x", 0.0)) + requested
                hole["center_y"] = float(hole.get("center_y", 0.0)) - requested
        return build_parametric_hole_spec(
            sample_id or f"{structure.sample_id}_{perturbation}",
            family=str(structure.metadata["family"]),
            holes=payload["holes"],
            prior_layer="D2",
            metadata={
                **structure.metadata,
                "parent_sample_id": structure.sample_id,
                "perturbation": perturbation,
                "perturbation_magnitude": float(requested),
            },
            epsilon_air=structure.epsilon_air,
            epsilon_material=structure.epsilon_material,
            minimum_wall=minimum_wall,
        )

    try:
        return build_at(float(magnitude))
    except ValueError:
        if perturbation != "dilation":
            raise
        lower, upper = 0.0, float(magnitude)
        feasible = None
        for _ in range(24):
            candidate = 0.5 * (lower + upper)
            try:
                feasible = build_at(candidate)
                lower = candidate
            except ValueError:
                upper = candidate
        if feasible is None or lower <= 1.0e-8:
            raise
        return feasible


def generate_parametric_dataset(
    output_path: str | Path,
    *,
    seed: int = 20261119,
    bases_per_family: int = 100,
    views_per_base: int = 1,
    families: Sequence[str] = PARAMETRIC_FAMILIES,
    perturbations: Sequence[tuple[str, float]] = (("nominal", 0.0), ("dilation", 0.02), ("erosion", 0.02)),
) -> dict[str, Any]:
    """Write a grouped D1/D2 parameterized dataset without electromagnetic labels."""

    if int(bases_per_family) < 1 or int(views_per_base) < 1:
        raise ValueError("bases_per_family and views_per_base must be positive")
    if Path(output_path).exists():
        raise FileExistsError(output_path)
    unknown = set(families) - set(PARAMETRIC_FAMILIES)
    if unknown:
        raise ValueError(f"unknown parametric families: {sorted(unknown)}")
    rng = np.random.default_rng(seed)
    masks: list[np.ndarray] = []
    ids: list[str] = []
    base_ids: list[str] = []
    family_ids: list[str] = []
    prior_layers: list[str] = []
    perturbation_ids: list[str] = []
    splits: list[str] = []
    records: list[str] = []
    fingerprints: list[str] = []
    slot_vectors: list[np.ndarray] = []
    for family in families:
        for base_index in range(int(bases_per_family)):
            base_id = f"{family}_{base_index:05d}"
            split = "train" if base_index < 0.8 * bases_per_family else ("val" if base_index < 0.9 * bases_per_family else "test")
            nominal = sample_parametric_structure(base_id, family=family, rng=rng)
            for perturbation, magnitude in perturbations:
                structure = nominal if perturbation == "nominal" else perturb_parametric_structure(
                    nominal, perturbation=perturbation, magnitude=magnitude,
                )
                for view in range(int(views_per_base)):
                    shifted = structure
                    if view:
                        payload = json.loads(json.dumps(structure.parameters))
                        shift = view / float(64 * views_per_base)
                        for hole in payload["holes"]:
                            hole["center_x"] += shift
                            hole["center_y"] -= shift
                        shifted = build_parametric_hole_spec(
                            f"{structure.sample_id}_v{view:02d}",
                            family=family,
                            holes=payload["holes"],
                            prior_layer=str(structure.metadata["prior_layer"]),
                            metadata=structure.metadata,
                            epsilon_air=structure.epsilon_air,
                            epsilon_material=structure.epsilon_material,
                            minimum_wall=float(payload["minimum_wall"]),
                        )
                    sample_id = f"{base_id}_{perturbation}_v{view:02d}"
                    if shifted.sample_id != sample_id:
                        shifted = FullCellStructureSpec.from_mapping({**shifted.to_mapping(), "sample_id": sample_id})
                    raster = shifted.rasterize((64, 64)).astype(np.uint8)
                    masks.append(raster)
                    ids.append(sample_id)
                    base_ids.append(base_id)
                    family_ids.append(family)
                    prior_layers.append(str(shifted.metadata["prior_layer"]))
                    perturbation_ids.append(perturbation)
                    splits.append(split)
                    records.append(json.dumps(shifted.to_mapping(), sort_keys=True))
                    fingerprints.append(geometry_fingerprint(raster))
                    slot_vectors.append(parametric_slot_vector(shifted))
    split_array = np.asarray(splits)
    payload = {
        "binary_mask": np.stack(masks),
        "sample_id": np.asarray(ids),
        "base_id": np.asarray(base_ids),
        "family_id": np.asarray(family_ids),
        "prior_layer": np.asarray(prior_layers),
        "perturbation": np.asarray(perturbation_ids),
        "split": split_array,
        "structure_json": np.asarray(records),
        "base_fingerprint": np.asarray(fingerprints),
        "slot_vector": np.stack(slot_vectors),
        "generator_version": np.asarray(GENERATOR_VERSION),
        "seed": np.asarray(seed),
    }
    for split in ("train", "val", "test"):
        payload[f"idx_{split}"] = np.flatnonzero(split_array == split)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        np.savez_compressed(handle, **payload)
    return {"path": str(path), "count": len(ids), "families": list(families), "seed": int(seed)}


__all__ = [
    "GENERATOR_FAMILY",
    "GENERATOR_VERSION",
    "PARAMETRIC_FAMILIES",
    "build_parametric_hole_spec",
    "generate_parametric_dataset",
    "perturb_parametric_structure",
    "parametric_slot_vector",
    "sample_parametric_structure",
]


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=20261119)
    parser.add_argument("--bases-per-family", type=int, default=2000)
    parser.add_argument("--views-per-base", type=int, default=1)
    args = parser.parse_args()
    print(generate_parametric_dataset(
        args.output,
        seed=args.seed,
        bases_per_family=args.bases_per_family,
        views_per_base=args.views_per_base,
    ))


if __name__ == "__main__":
    main()

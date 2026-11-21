"""Merge validated development batches while keeping solver labels traceable."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def merge(batches: list[Path], output: Path, *, allow_frozen: bool = False) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    if not batches or len(set(batches)) != len(batches):
        raise ValueError("distinct input batches required")
    records, masks, spectra, signatures, group_parent = [], [], [], {}, {}
    input_hashes, aliases, group_splits = [], [], {}
    spectrum_band_count = None

    def root(group):
        group_parent.setdefault(group, group)
        while group_parent[group] != group:
            group_parent[group] = group_parent[group_parent[group]]
            group = group_parent[group]
        return group

    for batch in batches:
        manifest = json.loads((batch / "manifest.json").read_text(encoding="utf8"))
        path = batch / "positive.h5"
        if file_sha256(path) != manifest["positive_h5_sha256"]:
            raise ValueError("verified batch hash mismatch")
        expected = {r["index"]: r for r in manifest["candidates"] if r["valid_pairs"]}
        input_hashes.append({"batch": batch.as_posix(), "manifest_sha256": file_sha256(batch / "manifest.json"),
                             "positive_h5_sha256": manifest["positive_h5_sha256"]})
        with h5py.File(path, "r") as h:
            if len(h) != len(expected):
                raise ValueError("verified batch count differs")
            for index, record in expected.items():
                group = h[f"candidate_{index:04d}"]
                stored = json.loads(group.attrs["record_json"])
                mask, points, bands = group["binary_mask"][:], group["k_points"][:], group["bands"][:]
                band = record["lower_band"]
                if (record != stored or hash_raster_content(mask, material_kind="binary") != record["mask_key"]
                        or points.ndim != 2 or points.shape[1] != 2 or bands.ndim != 2
                        or bands.shape[0] != len(points) or band < 1 or bands.shape[1] <= band):
                    raise ValueError("verified geometry or spectrum differs from manifest")
                if spectrum_band_count is None:
                    spectrum_band_count = bands.shape[1]
                elif spectrum_band_count != bands.shape[1]:
                    raise ValueError("verified spectra have different band counts")
                split = record["split"]
                if split not in ("development", "validation", "test") or (split != "development" and
                        (not allow_frozen or not manifest.get("frozen_manifest_sha256"))):
                    raise ValueError("unverified or unauthorized frozen split")
                previous_split = group_splits.setdefault(record["group"], split)
                if previous_split != split:
                    raise ValueError("lineage group crosses dataset splits")
                if (record["valid_pairs"] != [band]
                        or not np.isclose(bands[:, band - 1].max(), record["lower"], atol=1e-7, rtol=0)
                        or not np.isclose(bands[:, band].min(), record["upper"], atol=1e-7, rtol=0)):
                    raise ValueError("verified band label differs from spectrum")
                signature = symmetry_signature(mask)
                equivalent = next((j for j in signatures.get(signature, []) if periodic_d4_equivalent(mask, masks[j])), None)
                if equivalent is not None:
                    if records[equivalent]["split"] != split:
                        raise ValueError("periodic equivalent geometry crosses dataset splits")
                    if records[equivalent]["lower_band"] != band:
                        raise ValueError("equivalent geometry carries another verified band; retain both spectra before merging")
                    left, right = root(records[equivalent]["group"]), root(record["group"])
                    if left != right:
                        group_parent[right] = left
                    aliases.append({"batch": batch.as_posix(), "sample_id": record["sample_id"],
                                    "representative_mask_key": records[equivalent]["mask_key"]})
                    continue
                signatures.setdefault(signature, []).append(len(records))
                masks.append(mask)
                spectra.append((points, bands))
                records.append(dict(record, source_batch=batch.as_posix()))
                root(record["group"])
    output.mkdir(parents=True)
    with h5py.File(output / "positive.h5", "w") as h:
        h.attrs["schema"] = "phc2d.verified_gap_dataset.v1" if allow_frozen else "phc2d.verified_gap_development.v1"
        h.attrs["frequency_unit"] = "a/lambda"
        for i, (record, mask, (points, bands)) in enumerate(zip(records, masks, spectra)):
            record["group"] = root(record["group"])
            group = h.create_group(f"sample_{i:06d}")
            group["binary_mask"] = mask
            group["k_points"] = points
            group["bands"] = bands
            group.attrs["record_json"] = json.dumps(record)
    counts = [sum(pair in row["valid_pairs"] for row in records)
              for pair in range(1, spectrum_band_count or 1)]
    result = {"schema": "phc2d.verified_gap_dataset.v1" if allow_frozen else "phc2d.verified_gap_development.v1", "input_batches": input_hashes,
              "structures": len(records), "positive_by_band": counts, "aliases": aliases,
              "records": records, "positive_h5_sha256": file_sha256(output / "positive.h5")}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batches", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--allow-frozen", action="store_true")
    args = parser.parse_args()
    result = merge(args.batches, args.output, allow_frozen=args.allow_frozen)
    print(json.dumps({"structures": result["structures"], "positive_by_band": result["positive_by_band"],
                      "aliases": len(result["aliases"])}))


if __name__ == "__main__":
    main()

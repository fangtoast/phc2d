"""Materialize a balanced, verified gap allocation as a traceable dataset."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256


def materialize(source: Path, allocation: Path, output: Path) -> dict:
    """Copy assigned verified cells, checking split, provenance, and quotas.

    The output retains the source spectra and certified record for each cell;
    the allocation adds only the selected primary pair and optional reservation.
    """
    import h5py

    if output.exists():
        raise FileExistsError(output)
    manifest_path = source / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf8"))
    selection = json.loads(allocation.read_text(encoding="utf8"))
    if (selection.get("source_manifest_sha256") != file_sha256(manifest_path)
            or not selection.get("complete")
            or file_sha256(source / "positive.h5") != manifest["positive_h5_sha256"]):
        raise ValueError("source identity or complete allocation is invalid")
    records = manifest["records"]
    lookup = {row["mask_key"]: (i, row) for i, row in enumerate(records)}
    if len(lookup) != len(records):
        raise ValueError("source contains duplicate mask keys")
    chosen, counts, reservations, reservation_groups, groups, seen = [], Counter(), Counter(), Counter(), {}, set()
    for item in selection["assignment"]:
        key = item["mask_key"]
        if key in seen or key not in lookup:
            raise ValueError("allocation contains duplicate or unknown masks")
        index, row = lookup[key]
        split, band, group = item["split"], item["lower_band"], item["group"]
        if (split not in selection["splits"] or not isinstance(band, int)
                or not 1 <= band <= len(selection["splits"][split]["counts"])
                or split != row["split"] or group != row["group"]
                or band != row["lower_band"] or band not in row["valid_pairs"]):
            raise ValueError("allocation differs from certified record")
        if group in groups and groups[group] != split:
            raise ValueError("lineage group crosses splits")
        frequency = item.get("reserved_frequency")
        if frequency is not None and not (row["lower"] + row["uncertainty"] < frequency
                                          < row["upper"] - row["uncertainty"]):
            raise ValueError("reserved frequency is not reliably covered")
        if frequency is not None:
            reservations[split, band, frequency] += 1
            reservation_groups[split, band, frequency, group] += 1
        groups[group] = split
        seen.add(key)
        counts[split, band] += 1
        chosen.append((index, row, item))
    cap = selection.get("target_group_cap")
    if cap is not None and (not isinstance(cap, int) or cap < 1
                            or any(count > cap for count in reservation_groups.values())):
        raise ValueError("target reservation exceeds lineage cap")
    for split, summary in selection["splits"].items():
        quota = summary["quota_per_pair"]
        if (not summary["complete"] or any(count != quota for count in summary["counts"])
                or any(counts[split, band] != count
                       for band, count in enumerate(summary["counts"], 1))
                or any(reservations[split, target["lower_band"], target["frequency"]]
                       != target["reserved"] or target["reserved"] != target["minimum"]
                       for target in summary.get("targets", []))):
            raise ValueError("allocation counts do not match summary")
    if set(split for split, _ in counts) != set(selection["splits"]):
        raise ValueError("allocation contains an unreported split")
    with h5py.File(source / "positive.h5", "r") as src:
        for index, row, _ in chosen:
            group = src[f"sample_{index:06d}"]
            if (json.loads(group.attrs["record_json"]) != row
                    or hash_raster_content(group["binary_mask"][:], material_kind="binary") != row["mask_key"]):
                raise ValueError("stored geometry or record differs from source manifest")
        output.mkdir(parents=True)
        with h5py.File(output / "positive.h5", "w") as dst:
            dst.attrs["schema"] = "phc2d.balanced_verified_gap_dataset.v1"
            dst.attrs["frequency_unit"] = "a/lambda"
            for i, (index, _, item) in enumerate(chosen):
                src.copy(f"sample_{index:06d}", dst, name=f"sample_{i:06d}")
                dst[f"sample_{i:06d}"].attrs["allocation_json"] = json.dumps(item)
    result = {"schema": "phc2d.balanced_verified_gap_dataset.v1",
              "structures": len(chosen), "splits": selection["splits"],
              "records": [row for _, row, _ in chosen],
              "target_group_cap": cap,
              "source_manifest_sha256": file_sha256(manifest_path),
              "source_positive_h5_sha256": manifest["positive_h5_sha256"],
              "allocation_sha256": file_sha256(allocation),
              "positive_h5_sha256": file_sha256(output / "positive.h5")}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--allocation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = materialize(args.source, args.allocation, args.output)
    print(json.dumps({key: value for key, value in result.items() if key != "records"}))


if __name__ == "__main__":
    main()

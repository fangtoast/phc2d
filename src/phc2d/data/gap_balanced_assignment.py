"""Assign unique verified cells to equal per-band quotas within frozen splits."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.csgraph import maximum_flow


def assign(records: list[dict], quotas: dict[str, int], *, band_pairs: int = 9) -> dict:
    """Maximize filled slots without repeating a mask or crossing lineage splits."""
    if band_pairs < 1 or any(not isinstance(q, int) or q < 0 for q in quotas.values()):
        raise ValueError("invalid quotas")
    groups: dict[str, str] = {}
    seen: set[str] = set()
    for row in records:
        identity, group, split, pairs = row["mask_key"], row["group"], row["split"], row["valid_pairs"]
        if not identity or not group or split not in quotas or identity in seen:
            raise ValueError("duplicate or invalid mask, group, or split")
        if group in groups and groups[group] != split:
            raise ValueError("lineage group crosses splits")
        if len(set(pairs)) != len(pairs) or any(not isinstance(p, int) or not 1 <= p <= band_pairs for p in pairs):
            raise ValueError("invalid verified band pairs")
        seen.add(identity)
        groups[group] = split
    assignment, summary = [], {}
    for split, quota in quotas.items():
        cells = [row for row in records if row["split"] == split]
        band_offset = len(cells) + 1
        sink = band_offset + band_pairs
        capacity = lil_matrix((sink + 1, sink + 1), dtype=np.int32)
        for i, row in enumerate(cells):
            capacity[0, i + 1] = 1
            for pair in row["valid_pairs"]:
                capacity[i + 1, band_offset + pair - 1] = 1
        for pair in range(band_pairs):
            capacity[band_offset + pair, sink] = quota
        flow = maximum_flow(capacity.tocsr(), 0, sink).flow.tocsr()
        counts = [int(flow[band_offset + pair, sink]) for pair in range(band_pairs)]
        for i, row in enumerate(cells):
            for pair in row["valid_pairs"]:
                if flow[i + 1, band_offset + pair - 1] == 1:
                    assignment.append({"mask_key": row["mask_key"], "group": row["group"],
                                       "split": split, "lower_band": pair})
        summary[split] = {"quota_per_pair": quota, "counts": counts,
                          "deficits": [quota - count for count in counts],
                          "complete": all(count == quota for count in counts)}
    return {"assignment": assignment, "splits": summary,
            "complete": all(item["complete"] for item in summary.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--train", type=int, default=800)
    parser.add_argument("--validation", type=int, default=100)
    parser.add_argument("--test", type=int, default=100)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    records = json.loads(args.records.read_text(encoding="utf8"))
    result = assign(records, {"train": args.train, "validation": args.validation, "test": args.test})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps({"complete": result["complete"], "splits": result["splits"]}))


if __name__ == "__main__":
    main()

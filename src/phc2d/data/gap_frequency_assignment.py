"""Allocate unique verified structures while reserving target-frequency slots."""
from __future__ import annotations

import math

import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.csgraph import maximum_flow

from phc2d.data.gap_certified_intervals import certified_interval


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


def _flow(cells: list[dict], slots: list[tuple[int, float | None, int]], *,
          group_cap: int | None = None) -> tuple[list[tuple[int, int]], list[int]]:
    """Allocate each cell at most once among band or frequency slots."""
    group_nodes = ({(j, row['group']) for j in range(len(slots)) for row in cells}
                   if group_cap is not None else set())
    group_index = {key: len(cells) + 1 + i for i, key in enumerate(sorted(group_nodes))}
    offset = len(cells) + len(group_index) + 1
    sink = offset + len(slots)
    capacity = lil_matrix((sink + 1, sink + 1), dtype=np.int32)
    for i, row in enumerate(cells):
        capacity[0, i + 1] = 1
        for j, (band, frequency, _) in enumerate(slots):
            if band not in row['valid_pairs']:
                continue
            if frequency is not None:
                lower, upper, uncertainty = certified_interval(row, band)
                if not lower + uncertainty < frequency < upper - uncertainty:
                    continue
            destination = offset + j if group_cap is None else group_index[j, row['group']]
            capacity[i + 1, destination] = 1
    for (j, _), node in group_index.items():
        capacity[node, offset + j] = group_cap
    for j, (_, _, quota) in enumerate(slots):
        capacity[offset + j, sink] = quota
    result = maximum_flow(capacity.tocsr(), 0, sink).flow.tocsr()
    allocations = [(i, j) for i, row in enumerate(cells) for j in range(len(slots))
                   if result[i + 1, offset + j if group_cap is None
                             else group_index[j, row['group']]] == 1]
    return allocations, [int(result[offset + j, sink]) for j in range(len(slots))]


def assign_frequency_balanced(records: list[dict], quotas: dict[str, int],
                              targets: dict[str, list[tuple[int, float, int]]], *,
                              band_pairs: int = 9, target_group_cap: int | None = None) -> dict:
    """Reserve target slots, then fill each band's remaining unique slots.

    Target coverage uses uncertainty-contracted edges. Target requests must fit
    within each band's quota. An insufficient target remains an explicit deficit.
    The optional cap limits each lineage's reserved slots for each target.
    The two stages maximize target slots first, then the remaining band slots;
    they do not optimize morphology diversity or bandwidth.
    """
    if target_group_cap is not None and (not isinstance(target_group_cap, int) or target_group_cap < 1):
        raise ValueError('target group cap must be a positive integer')
    assign(records, quotas, band_pairs=band_pairs)  # Validate identities and lineage splits.
    if set(targets) - set(quotas):
        raise ValueError('target split is absent from quotas')
    for row in records:
        if (not isinstance(row['lower_band'], int) or row['lower_band'] not in row['valid_pairs']
                or not all(math.isfinite(float(row[k])) for k in ('lower', 'upper', 'uncertainty'))
                or row['uncertainty'] < 0):
            raise ValueError('invalid certified band interval')
        for band in row['valid_pairs']:
            certified_interval(row, band)
    assignment, summaries = [], {}
    for split, quota in quotas.items():
        requests = targets.get(split, [])
        if (len({(b, f) for b, f, _ in requests}) != len(requests)
                or any(not isinstance(b, int) or not 1 <= b <= band_pairs or not math.isfinite(f)
                       or not isinstance(n, int) or n < 0 for b, f, n in requests)):
            raise ValueError('invalid or duplicate target request')
        if any(sum(n for b, _, n in requests if b == band) > quota for band in range(1, band_pairs + 1)):
            raise ValueError('target minima exceed the per-band quota')
        cells = [row for row in records if row['split'] == split]
        reserved, counts = _flow(cells, requests, group_cap=target_group_cap)
        used = {i for i, _ in reserved}
        used_by_band = [0] * band_pairs
        for i, j in reserved:
            band, frequency, _ = requests[j]
            used_by_band[band - 1] += 1
            row = cells[i]
            assignment.append({'mask_key': row['mask_key'], 'group': row['group'], 'split': split,
                               'lower_band': band, 'reserved_frequency': frequency})
        remaining = [row for i, row in enumerate(cells) if i not in used]
        general_slots = [(band, None, quota - used_by_band[band - 1]) for band in range(1, band_pairs + 1)]
        filled, extra_counts = _flow(remaining, general_slots)
        for i, j in filled:
            row = remaining[i]
            assignment.append({'mask_key': row['mask_key'], 'group': row['group'], 'split': split,
                               'lower_band': j + 1, 'reserved_frequency': None})
        band_counts = [a + b for a, b in zip(used_by_band, extra_counts)]
        target_summary = [{'lower_band': band, 'frequency': frequency, 'minimum': minimum,
                           'reserved': count, 'deficit': minimum - count}
                          for (band, frequency, minimum), count in zip(requests, counts)]
        summaries[split] = {'quota_per_pair': quota, 'counts': band_counts,
                            'deficits': [quota - count for count in band_counts],
                            'targets': target_summary,
                            'complete': all(count == quota for count in band_counts)
                                        and all(item['deficit'] == 0 for item in target_summary)}
    return {'assignment': assignment, 'splits': summaries, 'target_group_cap': target_group_cap,
            'complete': all(item['complete'] for item in summaries.values())}

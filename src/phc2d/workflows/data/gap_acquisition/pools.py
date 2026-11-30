"""Data workflows for constructing and enriching band-gap acquisition pools.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.multiband_targets import sampled_edge_bounds
from phc2d.data.periodic_geometry import (
    independent_periodic_field,
    periodic_d4_equivalent,
    symmetry_signature,
)


def prepare_active_pool(source: Path, output: Path, *, seed: int = 20261121,
            initial_size: int = 256, pool_size: int = 2048, validation_size: int = 512) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    rng = np.random.default_rng(seed)
    masks, split, source_rows, sample_ids, bands = [], [], [], [], []
    signatures = {}
    with h5py.File(source, "r") as h:
        solver = json.loads(h.attrs["metadata_json"])["solver"]
        if (solver["polarization"] != "TE" or solver["backend"] != "mpb"
                or solver["epsilon_air"] != 1.0 or solver["epsilon_material"] != 8.9):
            raise ValueError("incompatible source solver")
        for source_split, target_sizes in (
                ("train", (("initial", initial_size), ("pool", pool_size))),
                ("val", (("validation", validation_size),))):
            shuffled = rng.permutation(h[f"idx_{source_split}"][:])
            cursor = 0
            for name, count in target_sizes:
                retained = 0
                while retained < count and cursor < len(shuffled):
                    i = int(shuffled[cursor])
                    cursor += 1
                    mask = (h["material_weight_grid_64"][i] >= .5).astype(np.uint8)
                    signature = symmetry_signature(mask)
                    if any(periodic_d4_equivalent(mask, masks[j]) for j in signatures.get(signature, [])):
                        continue
                    signatures.setdefault(signature, []).append(len(masks))
                    masks.append(mask)
                    split.append(name)
                    source_rows.append(i)
                    sample_ids.append(h["sample_id"].asstr()[i])
                    bands.append(h["Wh"][i])
                    retained += 1
                if retained != count:
                    raise ValueError(f"insufficient unique structures for {name}")
        points = h["k_points"][:]
    spectra = np.asarray(bands)
    lower, upper = sampled_edge_bounds(spectra)
    output.mkdir(parents=True)
    np.savez_compressed(output / "pool.npz", binary_mask=np.asarray(masks), lower=lower, upper=upper,
                        split=np.asarray(split), source_row=np.asarray(source_rows),
                        sample_id=np.asarray(sample_ids), k_points=points)
    result = {"source_sha256": file_sha256(source), "pool_sha256": file_sha256(output / "pool.npz"),
              "seed": seed, "initial": initial_size, "pool": pool_size, "validation": validation_size,
              "solver": solver, "geometry": "64x64 thresholded mask; source labels are native geometry MPB",
              "split": "train divided into initial and pool; original validation held out",
              "deduplication": "exact thresholded-mask torus translations and square D4"}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def active_pool_main():
    parser = argparse.ArgumentParser(description='Freeze an offline active-search pool from an already-labelled full-cell source.')
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare_active_pool(args.source, args.output)))


def enrich_active_pool(base: Path, inventory: Path, output: Path, *, seed: int = 20261122) -> dict:
    import h5py

    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf8"))
    if file_sha256(base / "pool.npz") != manifest["pool_sha256"]:
        raise ValueError("base pool identity mismatch")
    with np.load(base / "pool.npz") as data:
        masks, lower, upper = list(data["binary_mask"]), list(data["lower"]), list(data["upper"])
        split, source_rows, ids = list(data["split"]), list(data["source_row"]), list(data["sample_id"])
        points = data["k_points"]
    sources = ["F50"] * len(ids)
    signatures = {}
    for i, mask in enumerate(masks):
        signatures.setdefault(symmetry_signature(mask), []).append(i)
    chosen = []
    rng = np.random.default_rng(seed)
    # Old splits are source provenance. F10 validation is available to the new
    # development pool, while the final validation remains group isolated.
    requests = [
        (3, .46, "initial", "F10", "train", 1),
        (3, .46, "pool", "F50", "train", 2),
        (3, .46, "validation", "F50", "val", 1),
        (3, .49, "initial", "F50", "train", 1),
        (3, .49, "pool", "F10", "val", 1),
        (3, .49, "validation", "F50", "val", 1),
        (4, .57, "initial", "F50", "train", 8),
        (4, .57, "pool", "F50", "train", 16),
    ]
    with h5py.File(inventory, "r") as h:
        if not np.array_equal(points, h["k_points"][:]):
            raise ValueError("k-point grid mismatch")
        for band, frequency, destination, source, old_split, count in requests:
            g = h["sources"][source]
            lo, hi = g["lower"][:, band - 1], g["upper"][:, band - 1]
            old = g["source_split"].asstr()[:]
            eligible = np.flatnonzero((lo < frequency) & (frequency < hi) & (old == old_split))
            added = 0
            for i in rng.permutation(eligible):
                i = int(i)
                mask = (g["material_grid"][i] >= .5).astype(np.uint8)
                signature = symmetry_signature(mask)
                if any(periodic_d4_equivalent(mask, masks[j]) for j in signatures.get(signature, [])):
                    continue
                signatures.setdefault(signature, []).append(len(masks))
                masks.append(mask)
                lower.append(g["lower"][i])
                upper.append(g["upper"][i])
                split.append(destination)
                source_rows.append(int(g["source_row"][i]))
                ids.append(g["sample_id"].asstr()[i])
                sources.append(source)
                chosen.append({"source": source, "source_row": source_rows[-1], "split": destination,
                               "lower_band": band, "frequency": frequency})
                added += 1
                if added == count:
                    break
            if added != count:
                raise ValueError(f"insufficient unique examples for {source} {band} {frequency} {destination}")
    output.mkdir(parents=True)
    np.savez_compressed(output / "pool.npz", binary_mask=np.asarray(masks), lower=np.asarray(lower),
                        upper=np.asarray(upper), split=np.asarray(split), source_row=np.asarray(source_rows),
                        sample_id=np.asarray(ids), source=np.asarray(sources), k_points=points)
    result = {"source_pool_sha256": manifest["pool_sha256"], "inventory_sha256": file_sha256(inventory),
              "pool_sha256": file_sha256(output / "pool.npz"), "seed": seed, "added": chosen,
              "geometry": manifest["geometry"],
              "selection": "known rare positives added using labels before frozen replay; enriched benchmark",
              "deduplication": manifest["deduplication"]}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def enriched_pool_main():
    parser = argparse.ArgumentParser(description='Augment an offline pool with labelled rare-condition examples before replay.')
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(enrich_active_pool(args.base, args.inventory, args.output)))


def build_hard_label_pool(pool: Path, physics: list[Path], output: Path, *, seed: int) -> dict:
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    source = pool / 'candidates.npz'
    if file_sha256(source) != manifest['candidate_sha256']:
        raise ValueError('candidate pool hash mismatch')
    records = manifest['candidates']
    labels = {}
    for path in physics:
        data = json.loads(path.read_text(encoding='utf8'))
        if data['computed'] != data['physical_unique']:
            raise ValueError('incomplete physical batch')
        for key, value in data['candidate_results'].items():
            index = int(key)
            if index in labels or value['status'] != 'computed':
                raise ValueError('duplicated or failed physical label')
            labels[index] = value
    if set(labels) != set(range(len(records))):
        raise ValueError('physical labels do not cover candidate pool')
    groups = [f"{row['source']}:{row['source_row']}" if row['proposal'] == 'periodic_warp'
              else f"field:{row['seed']}" for row in records]
    unique = sorted(set(groups))
    if len(unique) < 5:
        raise ValueError('insufficient independent groups')
    rng = np.random.default_rng(seed)
    order = rng.permutation(unique)
    n = len(order)
    validation = set(order[:n // 5])
    initial = set(order[n // 5:2 * n // 5])
    split = np.asarray(['validation' if g in validation else 'initial' if g in initial else 'pool'
                        for g in groups])
    with np.load(source) as data:
        masks = data['binary_mask']
    lower = np.asarray([labels[i]['lower'] for i in range(len(records))], dtype=np.float32)
    upper = np.asarray([labels[i]['upper'] for i in range(len(records))], dtype=np.float32)
    if len(masks) != len(records) or lower.ndim != 2 or upper.shape != lower.shape:
        raise ValueError('geometry and label shape mismatch')
    output.mkdir(parents=True)
    np.savez_compressed(output / 'pool.npz', binary_mask=masks, lower=lower, upper=upper, split=split,
                        source=np.asarray([r.get('source', 'field') for r in records]),
                        source_row=np.asarray([r['source_row'] if r['proposal'] == 'periodic_warp'
                                               else r['seed'] for r in records]),
                        group=np.asarray(groups))
    result = {'pool_sha256': file_sha256(output / 'pool.npz'), 'candidate_pool_sha256': file_sha256(source),
              'physical_results_sha256': [file_sha256(path) for path in physics], 'seed': seed,
              'group_counts': {name: len(set(g for g, s in zip(groups, split) if s == name))
                               for name in ('initial', 'pool', 'validation')},
              'counts': {name: int(np.sum(split == name)) for name in ('initial', 'pool', 'validation')},
              'geometry': 'hard binary masks; r64 81-point MPB labels; group-separated development split'}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def hard_label_pool_main():
    import argparse

    parser = argparse.ArgumentParser(description='Build a group-isolated acquisition pool from completed hard-mask MPB labels.')
    parser.add_argument('--pool', type=Path, required=True)
    parser.add_argument('--physics', type=Path, nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()
    result = build_hard_label_pool(args.pool, args.physics, args.output, seed=args.seed)
    print(json.dumps({'counts': result['counts'], 'group_counts': result['group_counts']}))


def build_target_label_pool(base: Path, proposals: Path, physics: Path, parents: Path, output: Path, *,
          validation_group: str, initial_per_parent: int, seed: int) -> dict:
    if output.exists():
        raise FileExistsError(output)
    base_manifest = json.loads((base / 'manifest.json').read_text(encoding='utf8'))
    proposal_manifest = json.loads((proposals / 'manifest.json').read_text(encoding='utf8'))
    if (file_sha256(base / 'pool.npz') != base_manifest['pool_sha256']
            or file_sha256(proposals / 'candidates.npz') != proposal_manifest['candidate_sha256']):
        raise ValueError('input pool hash mismatch')
    result = json.loads(physics.read_text(encoding='utf8'))
    parent_rows = json.loads(parents.read_text(encoding='utf8'))['candidates']
    rows = proposal_manifest['candidates']
    if (file_sha256(parents) != proposal_manifest['input_manifest_sha256']
            or result['computed'] != result['physical_unique'] or result['computed'] != len(rows)):
        raise ValueError('parent or physical result identity mismatch')
    labels = {int(k): v for k, v in result['candidate_results'].items()}
    if set(labels) != set(range(len(rows))) or any(x['status'] != 'computed' for x in labels.values()):
        raise ValueError('incomplete proposal physics')
    group_for = {i: f"{r['source']}:{r['source_row']}" for i, r in enumerate(parent_rows)}
    groups = np.asarray([group_for[r['parent_index']] for r in rows])
    if validation_group not in set(groups) or initial_per_parent < 1:
        raise ValueError('invalid target validation group or initial count')
    rng = np.random.default_rng(seed)
    proposal_split = np.full(len(rows), 'pool', dtype='<U10')
    for group in sorted(set(groups)):
        ids = np.flatnonzero(groups == group)
        if group == validation_group:
            proposal_split[ids] = 'validation'
        else:
            if len(ids) <= initial_per_parent:
                raise ValueError('insufficient proposals per parent')
            proposal_split[rng.choice(ids, size=initial_per_parent, replace=False)] = 'initial'
    with np.load(base / 'pool.npz') as data:
        masks, lower, upper = data['binary_mask'], data['lower'], data['upper']
        split, base_groups = data['split'].astype('<U10'), data['group']
        sources, source_rows = data['source'], data['source_row']
    split[base_groups == validation_group] = 'validation'
    # Training-side parent groups can appear in the acquisition pool; validation cannot.
    training_parent_groups = set(groups) - {validation_group}
    split[np.isin(base_groups, list(training_parent_groups)) & (split == 'validation')] = 'pool'
    with np.load(proposals / 'candidates.npz') as data:
        extra_masks = data['binary_mask']
    extra_lower = np.asarray([labels[i]['lower'] for i in range(len(rows))], dtype=np.float32)
    extra_upper = np.asarray([labels[i]['upper'] for i in range(len(rows))], dtype=np.float32)
    if len(extra_masks) != len(rows) or extra_lower.shape[1:] != lower.shape[1:]:
        raise ValueError('proposal geometry or band shape mismatch')
    extra_sources = np.asarray([parent_rows[r['parent_index']]['source'] for r in rows])
    extra_rows = np.asarray([parent_rows[r['parent_index']]['source_row'] for r in rows])
    output.mkdir(parents=True)
    np.savez_compressed(output / 'pool.npz', binary_mask=np.concatenate([masks, extra_masks]),
        lower=np.concatenate([lower, extra_lower]), upper=np.concatenate([upper, extra_upper]),
        split=np.concatenate([split, proposal_split]), group=np.concatenate([base_groups, groups]),
        source=np.concatenate([sources, extra_sources]), source_row=np.concatenate([source_rows, extra_rows]))
    all_split, all_groups = np.concatenate([split, proposal_split]), np.concatenate([base_groups, groups])
    if set(all_groups[all_split == 'validation']) & set(all_groups[all_split != 'validation']):
        raise ValueError('validation mother leaks into training or acquisition')
    summary = {'pool_sha256': file_sha256(output / 'pool.npz'), 'base_pool_sha256': base_manifest['pool_sha256'],
        'proposal_sha256': proposal_manifest['candidate_sha256'], 'physics_sha256': file_sha256(physics),
        'parent_manifest_sha256': file_sha256(parents), 'validation_group': validation_group,
        'initial_per_parent': initial_per_parent, 'seed': seed,
        'counts': {name: int(np.sum(all_split == name)) for name in ('initial', 'pool', 'validation')},
        'geometry': 'hard binary masks; r64 81-point MPB; validation mother held out'}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def target_label_pool_main():
    import argparse

    parser = argparse.ArgumentParser(description='Add verified-parent proposals to a hard-label development acquisition pool.')
    for name in ('base', 'proposals', 'physics', 'parents', 'output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    parser.add_argument('--validation-group', required=True)
    parser.add_argument('--initial-per-parent', type=int, required=True)
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()
    result = build_target_label_pool(args.base, args.proposals, args.physics, args.parents, args.output,
                   validation_group=args.validation_group, initial_per_parent=args.initial_per_parent, seed=args.seed)
    print(json.dumps({'counts': result['counts'], 'validation_group': result['validation_group']}))


def build_search_pool(previous: Path, validation_pool: Path, output: Path, *, seed: int = 20261124,
          variants_per_parent: int = 16, total: int = 512) -> dict:
    if output.exists():
        raise FileExistsError(output)
    prior = json.loads((previous / "inputs/manifest.json").read_text(encoding="utf8"))
    frozen = json.loads((validation_pool / "manifest.json").read_text(encoding="utf8"))
    if (file_sha256(previous / "inputs/candidates.npz") != prior["candidate_sha256"]
            or file_sha256(validation_pool / "pool.npz") != frozen["pool_sha256"]):
        raise ValueError("input identity mismatch")
    with np.load(previous / "inputs/candidates.npz") as data:
        initial_masks = data["binary_mask"]
    with np.load(validation_pool / "pool.npz") as data:
        excluded = set(zip(data["source"][data["split"] == "validation"],
                           data["source_row"][data["split"] == "validation"]))
    parents = [r for r in prior["candidates"] if r["proposal"] == "periodic_offset"
               and (r["source"], r["source_row"]) not in excluded]
    if not parents or variants_per_parent < 1 or total < len(parents) * variants_per_parent:
        raise ValueError("invalid requested pool size")
    rng = np.random.default_rng(seed)
    reference = list(initial_masks)
    signatures: dict[bytes, list[int]] = {}
    for i, image in enumerate(reference):
        signatures.setdefault(symmetry_signature(image), []).append(i)
    masks, rows = [], []

    def add(candidate, metadata):
        candidate = np.asarray(candidate, dtype=np.uint8)
        signature = symmetry_signature(candidate)
        if not candidate.any() or candidate.all() or any(
                periodic_d4_equivalent(candidate, reference[i]) for i in signatures.get(signature, [])):
            return False
        signatures.setdefault(signature, []).append(len(reference))
        reference.append(candidate)
        metadata.update(index=len(rows), sample_id=f"candidate_{len(rows):04d}",
                        mask_key=hash_raster_content(candidate, material_kind="binary"), split="development")
        masks.append(candidate)
        rows.append(metadata)
        return True

    for parent in parents:
        mask = initial_masks[parent["index"]]
        n = mask.shape[0]
        yy, xx = np.indices(mask.shape)
        accepted, attempts = 0, 0
        while accepted < variants_per_parent and attempts < variants_per_parent * 30:
            attempts += 1
            amp_y, amp_x = rng.uniform(-3, 3, size=2)
            phase_y, phase_x = rng.uniform(0, 2 * np.pi, size=2)
            coordinates = [yy + amp_y * np.sin(2 * np.pi * (xx + .5) / n + phase_y),
                           xx + amp_x * np.sin(2 * np.pi * (yy + .5) / n + phase_x)]
            warped = map_coordinates(mask.astype(float), coordinates, order=1, mode="grid-wrap") >= .5
            metadata = {"proposal": "periodic_warp", "source": parent["source"],
                        "source_row": parent["source_row"], "parent_mask_key": parent["parent_mask_key"],
                        "preceding_candidate_index": parent["index"],
                        "amplitudes": [float(amp_y), float(amp_x)],
                        "phases": [float(phase_y), float(phase_x)]}
            if add(warped, metadata):
                accepted += 1
        if accepted < variants_per_parent:
            raise ValueError("insufficient unique periodic deformations")

    side = initial_masks.shape[1]
    while len(masks) < total:
        sample_seed = int(rng.integers(0, 2**32))
        candidate, metadata = independent_periodic_field(sample_seed, side)
        add(candidate, {"proposal": "independent_periodic_field", **metadata})
    output.mkdir(parents=True)
    np.savez_compressed(output / "candidates.npz", binary_mask=np.asarray(masks))
    result = {"previous_manifest_sha256": file_sha256(previous / "inputs/manifest.json"),
              "validation_pool_sha256": frozen["pool_sha256"],
              "candidate_sha256": file_sha256(output / "candidates.npz"), "seed": seed,
              "candidates": rows}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def search_pool_main():
    parser = argparse.ArgumentParser(description='Build an unlabelled search pool from periodic deformations and new fields.')
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--validation-pool", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build_search_pool(args.previous, args.validation_pool, args.output)
    print(json.dumps({"count": len(result["candidates"])}))

"""Compare acquisition decisions with coarse, refined, and held-out replay labels.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256


def analyze(pool: Path, runs: dict[str, Path], refinements: list[tuple[Path, Path]], *,
            band: int, frequency: float, index_offset: int = 0,
            candidate_hash_key: str = 'candidate_pool_sha256') -> dict:
    manifest = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    if file_sha256(pool / 'pool.npz') != manifest['pool_sha256']:
        raise ValueError('pool hash mismatch')
    with np.load(pool / 'pool.npz') as data:
        lower, upper, split, groups = data['lower'], data['upper'], data['split'], data['group']
    if band < 1 or band > lower.shape[1] or index_offset < 0:
        raise ValueError('invalid band')
    coarse = (lower[:, band - 1] < frequency) & (frequency < upper[:, band - 1])
    refined = {}
    for inputs, summary in refinements:
        source = json.loads(inputs.read_text(encoding='utf8'))
        result = json.loads(summary.read_text(encoding='utf8'))
        if (file_sha256(inputs) != result['input_manifest_sha256'] or result['frequency'] != frequency
                or source['parent_candidate_sha256'] != manifest[candidate_hash_key]
                or result['completed'] != result['expected'] or len(source['candidates']) != result['expected']):
            raise ValueError('refinement summary identity or completeness mismatch')
        for row, assessed in zip(source['candidates'], result['candidates']):
            index = int(row['coarse_index']) + index_offset
            if (row['index'] != assessed['index'] or row['sample_id'] != assessed['sample_id']
                    or index in refined or not 0 <= index < len(coarse) or not coarse[index]):
                raise ValueError('refinement candidate identity mismatch')
            refined[index] = bool(assessed['target_hit'])
    required = set(np.flatnonzero((split == 'pool') & coarse))
    if not required.issubset(refined):
        raise ValueError('coarse-positive acquisition candidates lack refinement')
    summaries = {}
    for name, path in runs.items():
        data = json.loads(path.read_text(encoding='utf8'))
        if data['pool_sha256'] != manifest['pool_sha256']:
            raise ValueError('training pool mismatch')
        selected = [i for row in data['history'] for i in row['selected_pool_indices']]
        if (len(selected) != data['rounds'] * data['batch_size'] or len(set(selected)) != len(selected)
                or any(not 0 <= i < len(split) or split[i] != 'pool' for i in selected)):
            raise ValueError('invalid acquisition history')
        selected_positive = [i for i in selected if coarse[i]]
        hits = [i for i in selected_positive if refined[i]]
        summaries[name] = {'queries': len(selected), 'coarse_hits': len(selected_positive),
                           'refined_hits': len(hits), 'refined_hit_groups': len(set(groups[hits])),
                           'validation_edge_mae': data['history'][-1].get('validation_edge_mae'),
                           'results_sha256': file_sha256(path)}
    return {'pool_sha256': manifest['pool_sha256'], 'band': band, 'frequency': frequency,
            'refinement_inputs_sha256': [file_sha256(inputs) for inputs, _ in refinements],
            'refinement_results_sha256': [file_sha256(summary) for _, summary in refinements],
            'verified_coarse_positive_candidates': len(required),
            'scope': 'shared development pool; coarse negatives were not all refined', 'runs': summaries}


def heldout_diagnostic(pool: Path, predictions: dict[str, Path], *, group: str,
                       band: int, frequency: float) -> dict:
    """Assess ensemble edge predictions on one validation mother, not a blind test."""
    manifest = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    if file_sha256(pool / 'pool.npz') != manifest['pool_sha256']:
        raise ValueError('pool hash mismatch')
    with np.load(pool / 'pool.npz') as data:
        selected = (data['split'] == 'validation') & (data['group'] == group)
        if not selected.any() or band < 1 or band > data['lower'].shape[1]:
            raise ValueError('missing validation mother or invalid band')
        truth = np.stack([data['lower'], data['upper']], axis=-1)[selected, band - 1, :]
    actual = (truth[:, 0] < frequency) & (frequency < truth[:, 1])
    results = {}
    for name, path in predictions.items():
        with np.load(path) as data:
            values = data['predictions']
        if values.ndim != 4 or values.shape[1] != len(selected) or values.shape[2] < band or values.shape[3] != 2:
            raise ValueError('prediction shape mismatch')
        predicted = values.mean(axis=0)[selected, band - 1, :]
        covers = (predicted[:, 0] < frequency) & (frequency < predicted[:, 1])
        results[name] = {'samples': len(truth), 'actual_hits': int(actual.sum()),
                         'predicted_hits': int(covers.sum()), 'true_positives': int((actual & covers).sum()),
                         'mae_lower': float(np.abs(predicted[:, 0] - truth[:, 0]).mean()),
                         'mae_upper': float(np.abs(predicted[:, 1] - truth[:, 1]).mean()),
                         'prediction_sha256': file_sha256(path)}
    return {'pool_sha256': manifest['pool_sha256'], 'group': group, 'band': band,
            'frequency': frequency, 'scope': 'single development validation mother; sampled k-point labels',
            'runs': results}


def prepare_multiseed(pool: Path, baseline: Path, selections: list[Path], output: Path) -> dict:
    if output.exists():
        raise FileExistsError(output)
    source = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    past = json.loads((baseline / "results.json").read_text(encoding="utf8"))
    original = json.loads((baseline / "selection/selection.json").read_text(encoding="utf8"))
    if (file_sha256(pool / "candidates.npz") != source["candidate_sha256"]
            or original["pool_sha256"] != source["candidate_sha256"]
            or past["computed"] != past["physical_unique"]):
        raise ValueError("baseline pool or completed result identity mismatch")
    records = [json.loads(path.read_text(encoding="utf8")) for path in selections]
    if any(record["pool_sha256"] != source["candidate_sha256"]
           or record["checkpoint_sha256"] != original["checkpoint_sha256"] for record in records):
        raise ValueError("repeated selections use another candidate pool or predictor")
    prior = {int(key) for key, row in past["candidate_results"].items() if row["status"] == "computed"}
    requested = set().union(*(set(record["union_pool_indices"]) for record in records))
    missing = sorted(requested - prior)
    if not missing:
        raise ValueError("all repeated selections already have physical labels")
    with np.load(pool / "candidates.npz") as data:
        masks = data["binary_mask"][missing]
    output.mkdir(parents=True)
    np.savez_compressed(output / "selected.npz", binary_mask=masks, pool_index=np.asarray(missing))
    result = {"query_only": True, "pool_sha256": source["candidate_sha256"],
              "baseline_results_sha256": file_sha256(baseline / "results.json"),
              "selection_sha256": [file_sha256(path) for path in selections],
              "union_pool_indices": missing, "selected_sha256": file_sha256(output / "selected.npz")}
    (output / "selection.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def compare_multiseed(pool: Path, baseline: Path, selections: list[Path], query: Path, output: Path) -> dict:
    metadata = json.loads((query / "selection.json").read_text(encoding="utf8"))
    if (file_sha256(baseline / "results.json") != metadata["baseline_results_sha256"]
            or [file_sha256(path) for path in selections] != metadata["selection_sha256"]):
        raise ValueError("comparison input identities changed")
    old = json.loads((baseline / "results.json").read_text(encoding="utf8"))
    new = json.loads((query.parent / "new_physics.json").read_text(encoding="utf8"))
    if new["computed"] != new["physical_unique"]:
        raise ValueError("new physics query incomplete")
    results = {int(k): v for k, v in old["candidate_results"].items()}
    for key, value in new["candidate_results"].items():
        if int(key) in results:
            raise ValueError("duplicate physical query")
        results[int(key)] = value
    rows = json.loads((pool / "manifest.json").read_text(encoding="utf8"))["candidates"]
    summaries = []
    for path in selections:
        selection = json.loads(path.read_text(encoding="utf8"))
        arms = {}
        for arm in ("random", "target"):
            indices = selection[arm]
            if len(indices) != 64 or len(set(indices)) != 64 or not set(indices).issubset(results):
                raise ValueError("missing, repeated or incorrect arm candidates")
            hits = {}
            for frequency in (.46, .49):
                matches = [i for i in indices if results[i]["status"] == "computed"
                           and results[i]["lower"][2] < frequency < results[i]["upper"][2]]
                parents = {(rows[i]["source"], rows[i]["source_row"]) if rows[i]["proposal"] == "periodic_warp"
                           else ("field", rows[i]["seed"]) for i in matches}
                hits[str(frequency)] = {"count": len(matches), "independent_parents": len(parents),
                                        "pool_indices": matches}
            arms[arm] = {"queries": len(indices), "hits": hits,
                         "worker_solve_time_s": sum(results[i].get("solve_time_s", 0) for i in indices)}
        summaries.append({"selection_seed": selection["selection_seed"], "arms": arms})
    result = {"pool_sha256": metadata["pool_sha256"], "new_physical_queries": new["physical_unique"],
              "seeds": summaries, "interpretation": "shared fixed pool and predictor; overlapping seeds"}
    output.write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def multiseed_main():
    parser = argparse.ArgumentParser(description='Reuse existing physical solves across repeated active-search selection seeds.')
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("prepare", "compare"):
        subparser = sub.add_parser(command)
        for name in ("pool", "baseline", "output"):
            subparser.add_argument(f"--{name}", type=Path, required=True)
        subparser.add_argument("--selections", type=Path, nargs="+", required=True)
        if command == "compare":
            subparser.add_argument("--query", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare_multiseed(args.pool, args.baseline, args.selections, args.output)
        print(json.dumps({"new_physical_queries": len(result["union_pool_indices"])}))
    else:
        result = compare_multiseed(args.pool, args.baseline, args.selections, args.query, args.output)
        print(json.dumps(result))


def compare_predictor_replay(pool: Path, selections: dict[str, Path], physics: list[Path], output: Path, *,
            lower_band: int, frequencies: list[float], queries_per_arm: int) -> dict:
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    pool_hash = file_sha256(pool / 'candidates.npz')
    if pool_hash != manifest['candidate_sha256'] or lower_band < 1 or queries_per_arm < 1:
        raise ValueError('invalid pool or comparison settings')
    rows = manifest['candidates']
    results = {}
    for path in physics:
        data = json.loads(path.read_text(encoding='utf8'))
        if data['computed'] != data['physical_unique']:
            raise ValueError('physical query incomplete')
        for key, value in data['candidate_results'].items():
            index = int(key)
            if index in results or value['status'] != 'computed':
                raise ValueError('duplicate or incomplete physics')
            results[index] = value
    if set(results) != set(range(len(rows))):
        raise ValueError('candidate pool is not completely solved')
    models = {}
    for name, path in selections.items():
        selection = json.loads(path.read_text(encoding='utf8'))
        if selection['pool_sha256'] != pool_hash:
            raise ValueError('selection pool mismatch')
        arms = {}
        for arm in ('random', 'target'):
            indices = selection[arm]
            if (len(indices) != queries_per_arm or len(set(indices)) != len(indices)
                    or any(i not in results for i in indices)):
                raise ValueError('invalid acquisition arm')
            hits = {}
            for frequency in frequencies:
                matches = [i for i in indices if results[i]['lower'][lower_band - 1] < frequency
                           < results[i]['upper'][lower_band - 1]]
                parents = {(rows[i]['source'], rows[i]['source_row']) if rows[i]['proposal'] == 'periodic_warp'
                           else ('field', rows[i]['seed']) for i in matches}
                hits[str(frequency)] = {'count': len(matches), 'pool_indices': matches,
                                        'independent_parents': len(parents)}
            arms[arm] = {'queries': len(indices), 'hits': hits}
        models[name] = {'selection_sha256': file_sha256(path), 'checkpoint_sha256': selection['checkpoint_sha256'],
                        'arms': arms}
    result = {'pool_sha256': pool_hash, 'physics_sha256': [file_sha256(p) for p in physics],
              'scope': 'shared development candidate pool; sampled k-point labels', 'models': models}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def predictor_replay_main():
    parser = argparse.ArgumentParser(description='Compare frozen acquisition decisions against a fully solved candidate pool.')
    parser.add_argument('--pool', type=Path, required=True)
    parser.add_argument('--selection', type=Path, action='append', required=True)
    parser.add_argument('--physics', type=Path, nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--lower-band', type=int, required=True)
    parser.add_argument('--frequency', type=float, action='append', required=True)
    parser.add_argument('--queries-per-arm', type=int, required=True)
    args = parser.parse_args()
    selections = {path.parent.name: path for path in args.selection}
    if len(selections) != len(args.selection):
        parser.error('selection parent names must be unique')
    result = compare_predictor_replay(args.pool, selections, args.physics, args.output, lower_band=args.lower_band,
                     frequencies=args.frequency, queries_per_arm=args.queries_per_arm)
    print(json.dumps(result['models']))

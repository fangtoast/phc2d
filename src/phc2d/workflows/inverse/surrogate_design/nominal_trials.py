"""Produce Fourier structures for a target using a frozen forward surrogate.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.data.full_cell_spec import FullCellStructureSpec
from phc2d.inverse.search.fourier_population import search_fourier
from phc2d.inverse.search.screen import screen_fourier_geometry
from phc2d.inverse.perturbation_screen import (compare_predictor_devices,
                                               periodic_perturbation_grids, predict_perturbed_gap,
                                               project_perturbed_band_order)
from phc2d.physics.common_gap import common_gap
from phc2d.surrogates import predict_bands_torch
from phc2d.inverse.parameterizations.fourier_edits import update_fourier_binary


def _verify_candidate_snapshot(row: Mapping[str, Any], rebuilt: FullCellStructureSpec) -> None:
    """Verify saved identity and permit only tiny cross-platform reduction drift."""
    saved = FullCellStructureSpec.from_mapping(row['structure'])
    if saved.parameter_hash != row['parameter_hash'] or saved.sample_id != row['sample_id']:
        raise ValueError('candidate identity mismatch')
    expected = rebuilt.to_mapping()
    observed = saved.to_mapping()
    for name in ('normalization_mean', 'normalization_std', 'target_material_fraction'):
        local, original = expected['parameters'][name], observed['parameters'][name]
        tolerance = 1e-12 if name != 'target_material_fraction' else 0.0
        if not np.isfinite([local, original]).all() or not np.isclose(local, original, rtol=0, atol=tolerance):
            raise ValueError('candidate derived geometry mismatch')
        expected['parameters'][name] = original
        index = expected['parameter_names'].index(name)
        expected['parameter_vector'][index] = observed['parameter_vector'][index]
        if observed['parameter_vector'][index] != original:
            raise ValueError('candidate parameter vector mismatch')
    if expected != observed:
        raise ValueError('candidate structure does not match source and parameters')


def audit_surrogate_design(output_root: Path, *, config_bytes: bytes,
                           source_bytes: bytes, checkpoint_sha256: str) -> dict[str, Any]:
    """Audit search artifacts against externally supplied input identities.

    This checks internal consistency, not whether model execution or the
    claimed checkpoint identity actually occurred on a remote machine.
    """
    root = Path(output_root)
    config = json.loads(config_bytes)
    source = FullCellStructureSpec.from_mapping(json.loads(source_bytes))
    summary = json.loads((root/'summary.json').read_bytes())
    provenance = summary['provenance']
    if (provenance.get('config_sha256') != hashlib.sha256(config_bytes).hexdigest()
            or provenance.get('source_sha256') != hashlib.sha256(source_bytes).hexdigest()
            or provenance.get('checkpoint_sha256') != checkpoint_sha256
            or config.get('checkpoint_sha256') != checkpoint_sha256):
        raise ValueError('input provenance mismatch')
    if (summary['source_parameter_hash'] != source.parameter_hash
            or summary['search_options'] != config['search_options']
            or summary['physical_validation'] != 'not_run'):
        raise ValueError('search contract mismatch')
    tolerance = config.get('device_parity_absolute_tolerance')
    parity = summary.get('device_parity')
    if tolerance is not None:
        if (parity is None or parity != json.loads((root/'device_parity.json').read_bytes())
                or parity.get('passed') is not True or parity.get('absolute_tolerance') != tolerance
                or parity.get('source_parameter_hash') != source.parameter_hash
                or parity.get('offsets') != config['search_options'].get('perturbation_offsets')
                or parity.get('max_absolute_difference') is None
                or not np.isfinite(parity['max_absolute_difference'])
                or not 0 <= parity['max_absolute_difference'] <= tolerance
                or parity.get('prediction_nonfinite_count') != 0
                or parity.get('reference_nonfinite_count') != 0):
            raise ValueError('device parity evidence mismatch')
    elif parity is not None:
        raise ValueError('unexpected device parity evidence')
    records = summary['trajectories']
    if [row['seed'] for row in records] != config['seeds']:
        raise ValueError('seed roster mismatch')
    options = config['search_options']
    keys = tuple(tuple(key) for key in options['coefficient_keys'])
    checks = []
    for item in records:
        folder = root/f"seed_{item['seed']}"
        trace = json.loads((folder/'search.json').read_bytes())
        rows = trace['evaluations']
        if (trace['status'] != item['status'] or len(rows) != item['evaluation_count']
                or not options['population_size'] <= len(rows) <= options['evaluation_budget']):
            raise ValueError('search trace count or status mismatch')
        eligible = []
        for index, row in enumerate(rows):
            vector = np.asarray(row['parameters'], dtype=np.float64)
            bounds = np.asarray(options['bounds'], dtype=np.float64)
            if (row['candidate_index'] != index or vector.shape != (len(keys)+1,)
                    or not np.isfinite(vector).all()
                    or np.any(vector < bounds[:, 0]) or np.any(vector > bounds[:, 1])
                    or row['sample_id'] != f"{source.sample_id}-search-{item['seed']}-{index}"):
                raise ValueError('invalid candidate trace')
            candidate = update_fourier_binary(source, sample_id=row['sample_id'],
                coefficients={key: float(vector[i]) for i, key in enumerate(keys)},
                threshold=float(vector[-1]), max_mode_radius=options['max_mode_radius'])
            if 'structure' in row:
                _verify_candidate_snapshot(row, candidate)
                candidate = FullCellStructureSpec.from_mapping(row['structure'])
            elif candidate.parameter_hash != row['parameter_hash']:
                raise ValueError('candidate identity mismatch')
            projection_contract = options.get('projection_contract_sha256')
            eligible_status = 'projected_surrogate_only' if projection_contract is not None else 'surrogate_only'
            if row['status'] == eligible_status:
                if projection_contract is not None:
                    original = row['raw_perturbation_prediction']
                    expected_projection = project_perturbed_band_order(original,
                        lower_band=options['lower_band'], target_frequency=options['target_frequency'],
                        surrogate_contract_sha256=projection_contract)
                    grids = periodic_perturbation_grids(candidate, resolution=options['source_resolution'],
                                                        offsets=tuple(options['perturbation_offsets']))
                    grid_hashes = [hashlib.sha256(np.ascontiguousarray(g, dtype=np.uint8).tobytes()).hexdigest()
                                   for g in grids]
                    if (row.get('prediction_method') != 'ordered_projection'
                            or row.get('projected_prediction') != expected_projection
                            or row.get('predicted_gap') != expected_projection['gap']
                            or row.get('perturbation_grid_sha256') != expected_projection['grid_sha256']
                            or expected_projection['grid_sha256'] != grid_hashes):
                        raise ValueError('projected prediction evidence mismatch')
                score = row['selection_score']
                gap = row['predicted_gap']
                lower, upper, width, margin = (gap[name] for name in
                    ('lower_edge', 'upper_edge', 'signed_width', 'target_margin'))
                target = options['target_frequency']
                if (not np.isfinite([score, lower, upper, width, margin]).all()
                        or score != margin or width != upper-lower
                        or margin != 2*min(target-lower, upper-target)/target
                        or gap['contains_target'] != (margin > 0)):
                    raise ValueError('invalid surrogate score')
                eligible.append(row)
        if not eligible:
            if (item['status'] != 'no_valid_candidates' or item['structure_parameter_hash'] is not None
                    or trace['best_structure'] is not None or trace['best_margin'] is not None
                    or item['predicted_target_margin'] is not None
                    or (folder/'structure.json').exists() or (folder/'structure.npy').exists()):
                raise ValueError('empty search result mismatch')
        else:
            best = max(eligible, key=lambda row: row['selection_score'])
            structure = FullCellStructureSpec.from_mapping(json.loads((folder/'structure.json').read_bytes()))
            expected = structure.rasterize((options['source_resolution'], options['source_resolution']))
            raster = np.load(folder/'structure.npy', allow_pickle=False)
            if (item['status'] != 'surrogate_only' or best['parameter_hash'] != structure.parameter_hash
                    or structure.parameter_hash != item['structure_parameter_hash']
                    or FullCellStructureSpec.from_mapping(trace['best_structure']).parameter_hash != structure.parameter_hash
                    or trace['best_margin'] != best['selection_score']
                    or item['predicted_target_margin'] != trace['best_margin']
                    or not np.array_equal(raster, expected)):
                raise ValueError('selected structure or raster mismatch')
        checks.append({'seed': item['seed'], 'evaluation_count': len(rows),
                       'eligible_count': len(eligible), 'status': item['status']})
    expected_status = 'surrogate_only' if any(row['eligible_count'] for row in checks) else 'no_valid_candidates'
    if summary['status'] != expected_status:
        raise ValueError('overall search status mismatch')
    return {'status': 'artifact_consistent', 'physical_validation': 'not_run',
            'checkpoint_k_identity_recorded': bool(provenance.get('k_points_sha256')),
            'trajectories': checks}


def _replay_selected_prediction(structure: FullCellStructureSpec, predictor: Any,
                                options: Mapping[str, Any]) -> dict[str, Any]:
    """Re-predict the selected design; this is not the original search evaluation."""
    offsets = options.get('perturbation_offsets')
    if offsets is not None:
        grids = periodic_perturbation_grids(structure, resolution=options['source_resolution'],
                                            offsets=tuple(offsets))
        result = predict_perturbed_gap(grids, predictor, input_resolution=options['input_resolution'],
            lower_band=options['lower_band'], target_frequency=options['target_frequency'])
        if options.get('projection_contract_sha256') is not None and result['status'] in ('surrogate_only', 'band_order_violation'):
            bands = np.sort(np.asarray(result['bands']), axis=2)
            lower = options['lower_band']
            if np.any(bands[:, :, lower-1:lower+1] < 0):
                return {'offsets': list(offsets), 'status': 'projected_negative_frequency',
                        'gap': None, 'raw_prediction': result}
            projection = project_perturbed_band_order(result, lower_band=lower,
                target_frequency=options['target_frequency'],
                surrogate_contract_sha256=options['projection_contract_sha256'])
            return {'offsets': list(offsets), **projection}
        return {'offsets': list(offsets), **result}
    import torch
    geometry = screen_fourier_geometry(structure, raster_method=options['raster_method'],
        source_resolution=options['source_resolution'], input_resolution=options['input_resolution'],
        material_fraction_bounds=options['material_fraction_bounds'],
        geometry_constraints=options.get('geometry_constraints'))
    if geometry.status != 'eligible':
        return {'status': geometry.status, 'offsets': [0.0], 'gap': None}
    bands = predict_bands_torch(predictor, torch.as_tensor(geometry.raster[None, ...], dtype=torch.float32), no_grad=True).detach().cpu().numpy()
    if bands.ndim != 3 or bands.shape[0] != 1 or any(size == 0 for size in bands.shape):
        raise ValueError('predictor must return [1,k,band] frequencies')
    if not np.isfinite(bands).all():
        return {'status': 'nonfinite_prediction', 'offsets': [0.0], 'gap': None}
    if np.any(np.diff(bands, axis=2) < 0):
        return {'status': 'band_order_violation', 'offsets': [0.0], 'gap': None, 'bands': bands.tolist()}
    lower = options['lower_band']
    if not 1 <= lower < bands.shape[2]:
        raise ValueError('invalid target band')
    pair = bands[:, :, lower-1:lower+1]
    if np.any(pair < 0):
        return {'status': 'negative_frequency', 'offsets': [0.0], 'gap': None, 'bands': bands.tolist()}
    return {'status': 'surrogate_only', 'offsets': [0.0], 'bands': bands.tolist(),
            'gap': asdict(common_gap(pair, lower_band=1, target_frequency=options['target_frequency']))}


def run_surrogate_design(source: FullCellStructureSpec, predictor: Any, *, seeds: Sequence[int],
                         search_options: Mapping[str, Any], output_root: Path,
                         provenance: Mapping[str, Any], parity_reference: Any = None,
                         parity_absolute_tolerance: float | None = None) -> dict[str, Any]:
    """Run independent searches and save predicted structures and full traces.

    This is a surrogate-only exploratory workflow; neither the fixed k-grid
    objective nor its returned geometries constitute MPB-verified designs.
    The caller is responsible for checkpoint/raster and data-split provenance.
    """
    if (not seeds or any(isinstance(s, bool) or not isinstance(s, int) or s < 0 for s in seeds)
            or len(set(seeds)) != len(seeds)):
        raise ValueError('unique nonnegative integer seeds required')
    options = dict(search_options)
    if 'score_adjuster' in options or 'seed' in options:
        raise ValueError('score adjustment and seeds must be controlled by the workflow')
    if not isinstance(provenance, Mapping) or not provenance:
        raise ValueError('explicit provenance is required')
    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=False)
    parity = None
    if parity_reference is not None or parity_absolute_tolerance is not None:
        if (parity_reference is None or parity_absolute_tolerance is None
                or options.get('perturbation_offsets') is None
                or options.get('raster_method') != 'master_block_mean_v1'):
            raise ValueError('device parity requires a reference, tolerance and perturbed block-mean contract')
        grids = periodic_perturbation_grids(source, resolution=options['source_resolution'],
                                            offsets=tuple(options['perturbation_offsets']))
        parity = compare_predictor_devices(grids, predictor, parity_reference,
            input_resolution=options['input_resolution'], absolute_tolerance=parity_absolute_tolerance)
        parity.update({'source_parameter_hash': source.parameter_hash,
                       'offsets': list(options['perturbation_offsets']),
                       'scope': 'source_only_not_all_candidates_or_physical_accuracy'})
        (root/'device_parity.json').write_text(json.dumps(parity, indent=2, allow_nan=False), encoding='utf8')
        if not parity['passed']:
            raise ValueError('device parity preflight failed; see device_parity.json')
    records = []
    for seed in seeds:
        result = search_fourier(source, predictor, seed=seed, **options)
        folder = root/f'seed_{seed}'
        folder.mkdir()
        result_dict = asdict(result)
        (folder/'search.json').write_text(json.dumps(result_dict, indent=2, allow_nan=False), encoding='utf8')
        structure_hash = None
        response_status = 'not_available'
        if result.best_structure is not None:
            structure = FullCellStructureSpec.from_mapping(result.best_structure)
            structure_hash = structure.parameter_hash
            raw = json.dumps(structure.to_mapping(), indent=2, allow_nan=False).encode('utf8')
            (folder/'structure.json').write_bytes(raw)
            raster = structure.rasterize((options['source_resolution'], options['source_resolution']))
            np.save(folder/'structure.npy', raster, allow_pickle=False)
            response = _replay_selected_prediction(structure, predictor, options)
            response_status = response['status']
            response['prediction_stage'] = 'post_search_reprediction'
            response['structure_parameter_hash'] = structure_hash
            response['search_best_margin'] = result.best_margin
            response['target_margin_difference'] = (None if response['gap'] is None else
                response['gap']['target_margin'] - result.best_margin)
            (folder/'predicted_response.json').write_text(json.dumps(response, indent=2, allow_nan=False), encoding='utf8')
        records.append({'seed': seed, 'status': result.status, 'structure_parameter_hash': structure_hash,
                        'predicted_target_margin': result.best_margin, 'evaluation_count': len(result.evaluations),
                        'response_reprediction_status': response_status})
    overall_status = 'surrogate_only' if any(item['structure_parameter_hash'] is not None for item in records) else 'no_valid_candidates'
    output = {'status': overall_status, 'physical_validation': 'not_run',
              'source_parameter_hash': source.parameter_hash, 'provenance': dict(provenance),
              'search_options': options, 'device_parity': parity, 'trajectories': records}
    (root/'summary.json').write_text(json.dumps(output, indent=2, allow_nan=False), encoding='utf8')
    return output


def run_budgeted_nominal_static_design(source: FullCellStructureSpec, predictor: Any, *, seeds: Sequence[int],
                                       search_options: Mapping[str, Any], output_root: Path,
                                       provenance: Mapping[str, Any], config_bytes: bytes) -> dict[str, Any]:
    """Run independent nominal trajectories with separate strict inference budgets.

    Each trajectory retains its ordinary search artifacts and a cost record,
    including on failure. The caller must freeze and authenticate the complete
    scientific and execution contracts; this function does not admit jobs.
    """
    from phc2d.surrogates.inference_budget import SingleSampleBudgetedPredictor

    options = dict(search_options)
    budget = options.get('evaluation_budget')
    config = json.loads(config_bytes)
    if (tuple(options.get('perturbation_offsets') or ()) != (0.0,)
            or options.get('raster_method') != 'master_block_mean_v1'
            or isinstance(budget, bool) or not isinstance(budget, int) or budget < 1
            or not seeds or any(isinstance(seed, bool) or not isinstance(seed, int) or seed < 0 for seed in seeds)
            or len(set(seeds)) != len(seeds)
            or config.get('seeds') != list(seeds)
            or config.get('search_options') != json.loads(json.dumps(options))
            or provenance.get('config_sha256') != hashlib.sha256(config_bytes).hexdigest()):
        raise ValueError('budgeted nominal search requires distinct seeds and a zero-offset contract')
    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=False)
    records = []
    for seed in seeds:
        wrapped = SingleSampleBudgetedPredictor(predictor, max_inferences=budget, cache_capacity=budget,
                                                evidence_directory=root/f'inference_{seed}')
        seed_config = {**config, 'seeds': [seed]}
        seed_raw = json.dumps(seed_config, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf8')
        with (root/f'config_{seed}.json').open('xb') as stream:
            stream.write(seed_raw)
        seed_provenance = {**provenance, 'parent_config_sha256': provenance['config_sha256'],
                           'config_sha256': hashlib.sha256(seed_raw).hexdigest()}
        status, error = 'failed', None
        try:
            result = run_surrogate_design(source, wrapped, seeds=[seed], search_options=options,
                output_root=root/f'trajectory_{seed}', provenance=seed_provenance)
            status = result['status']
        except Exception as exc:
            error = {'type': type(exc).__name__, 'message': str(exc)}
            raise
        finally:
            archive_error = None
            try:
                wrapped.save_prediction_archive(root/f'predictions_{seed}.npz')
            except Exception as exc:
                archive_error = {'type': type(exc).__name__, 'message': str(exc)}
            cost = {'seed': seed, 'status': status, 'error': error, 'max_inferences': budget,
                    'requests': wrapped.requests, 'inferences': wrapped.inferences, 'cache_hits': wrapped.cache_hits,
                    'successful_inferences': wrapped.successful_inferences, 'archive_error': archive_error}
            with (root/f'cost_{seed}.json').open('x', encoding='utf8') as stream:
                json.dump(cost, stream, sort_keys=True, allow_nan=False)
            if archive_error is not None and error is None:
                raise RuntimeError('prediction archive failed; see cost record')
        records.append(cost)
    return {'scope': 'budgeted_nominal_static_surrogate_only', 'physical_validation': 'not_run',
            'trajectories': records}


def audit_nominal_prediction_archive(*, trace: Mapping[str, Any], options: Mapping[str, Any],
                                     cost: Mapping[str, Any], archive_path: Path) -> dict[str, Any]:
    """Match each nominal candidate to saved raw inputs and independently rescore spectra.

    This audits artifact consistency, not model or scheduler authenticity.
    The separate trajectory audit must validate source, bounds and identity.
    """
    from phc2d.inverse.search.screen import screen_fourier_geometry

    if (list(options.get('perturbation_offsets') or ()) != [0.0]
            or options.get('raster_method') != 'master_block_mean_v1'
            or cost.get('error') is not None or cost.get('archive_error') is not None):
        raise ValueError('complete uncorrected nominal trajectory required')
    count, total = cost['successful_inferences'], cost['inferences']
    if (isinstance(count, bool) or not isinstance(count, int) or count < 0 or count != total
            or total > cost['max_inferences'] or cost['requests'] != total + cost['cache_hits']):
        raise ValueError('inference cost record inconsistent')
    spectra = {}
    with np.load(archive_path, allow_pickle=False) as archive:
        expected = {f'{kind}_{index:04d}' for index in range(count) for kind in ('input', 'output')}
        if set(archive.files) != expected or len(archive.files) != len(expected):
            raise ValueError('prediction archive roster mismatch')
        for index in range(count):
            raster, bands = archive[f'input_{index:04d}'], archive[f'output_{index:04d}']
            if (raster.dtype != np.float32 or raster.shape != (1, options['input_resolution'], options['input_resolution'])
                    or bands.ndim != 3 or bands.shape[0] != 1 or any(n == 0 for n in bands.shape)):
                raise ValueError('prediction archive shape mismatch')
            key = np.ascontiguousarray(raster).tobytes()
            if key in spectra:
                raise ValueError('duplicate archived input')
            spectra[key] = bands.copy()
    used = set()
    for row in trace['evaluations']:
        structure = FullCellStructureSpec.from_mapping(row['structure'])
        geometry = screen_fourier_geometry(structure, raster_method=options['raster_method'],
            source_resolution=options['source_resolution'], input_resolution=options['input_resolution'],
            material_fraction_bounds=tuple(options['material_fraction_bounds']),
            geometry_constraints=options.get('geometry_constraints'))
        if geometry.status != 'eligible':
            if row['status'] != geometry.status:
                raise ValueError('geometry rejection mismatch')
            continue
        key = np.ascontiguousarray(geometry.raster[None, ...], dtype=np.float32).tobytes()
        if key not in spectra:
            raise ValueError('candidate prediction missing from archive')
        used.add(key)
        bands = spectra[key]
        band = options['lower_band']
        if not 1 <= band < bands.shape[2]:
            raise ValueError('prediction archive band count mismatch')
        if not np.isfinite(bands).all():
            status, gap = 'nonfinite_prediction', None
        elif np.any(np.diff(bands, axis=2) < 0):
            status, gap = 'band_order_violation', None
        elif np.any(bands[:, :, band-1:band+1] < 0):
            status, gap = 'negative_frequency', None
        else:
            status = 'surrogate_only'
            gap = asdict(common_gap(bands[:, :, band-1:band+1], lower_band=1,
                                    target_frequency=options['target_frequency']))
        if row['status'] != status or row['predicted_gap'] != gap:
            raise ValueError('archived spectrum and candidate score differ')
    if used != set(spectra):
        raise ValueError('unmatched prediction in nominal static archive')
    return {'status': 'archive_consistent_not_model_authentication', 'candidates': len(trace['evaluations']),
            'unique_model_inputs': count}


def build_surrogate_replay_request(*, summary_bytes: bytes, summary_sha256: str,
                                   structure_bytes: bytes, seed: int, k_points: Any,
                                   k_points_sha256: str, solver_config: Any,
                                   source_index: int, protocol_bytes: bytes,
                                   protocol_sha256: str) -> dict[str, Any]:
    """Bind a selected surrogate structure to a real-MPB request, without solving it.

    The k-grid digest is computed from contiguous float32 coordinates as in the
    frozen forward checkpoint. Offset amplitudes and raster resolution must
    match the frozen physical protocol; solver fidelity remains caller-owned.
    """
    from phc2d.replay.feedback_results import build_structure_solver_manifest
    if hashlib.sha256(summary_bytes).hexdigest() != summary_sha256:
        raise ValueError('search summary hash mismatch')
    summary = json.loads(summary_bytes)
    if summary.get('status') != 'surrogate_only' or summary.get('physical_validation') != 'not_run':
        raise ValueError('expected an unverified surrogate search')
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError('integer seed required')
    matches = [item for item in summary['trajectories'] if item['seed'] == seed]
    if len(matches) != 1 or matches[0]['status'] != 'surrogate_only':
        raise ValueError('seed has no unique candidate')
    structure = FullCellStructureSpec.from_mapping(json.loads(structure_bytes))
    if structure.parameter_hash != matches[0]['structure_parameter_hash']:
        raise ValueError('structure identity differs from search')
    points = np.asarray(k_points, dtype=np.float64)
    canonical_points = np.ascontiguousarray(points, dtype=np.float32)
    if hashlib.sha256(canonical_points.tobytes()).hexdigest() != k_points_sha256:
        raise ValueError('k-grid hash mismatch')
    checkpoint_k = summary['provenance'].get('k_points_sha256')
    if checkpoint_k != k_points_sha256:
        raise ValueError('k grid differs from frozen checkpoint')
    options = summary['search_options']
    if hashlib.sha256(protocol_bytes).hexdigest() != protocol_sha256:
        raise ValueError('physical protocol hash mismatch')
    protocol = json.loads(protocol_bytes)
    offsets = options.get('perturbation_offsets')
    if (offsets is None or list(offsets) != protocol.get('offsets')
            or options['source_resolution'] != protocol.get('raster_resolution')):
        raise ValueError('physical protocol differs from search perturbations or raster')
    request = build_structure_solver_manifest(structure, k_points=points, config=solver_config,
        lower_band=options['lower_band'], source_index=source_index,
        target_frequency=options['target_frequency'], surrogate_contract_sha256=summary_sha256,
        status='surrogate_replay_request')
    request['search_seed'] = seed
    request['checkpoint_sha256'] = summary['provenance']['checkpoint_sha256']
    request['k_points_sha256'] = k_points_sha256
    request['protocol_sha256'] = protocol_sha256
    request['search_perturbation_offsets'] = list(offsets)
    return request


def main() -> None:
    parser = argparse.ArgumentParser(description='Search a target band gap using a frozen forward checkpoint')
    parser.add_argument('--config', required=True, help='JSON with checkpoint, source, seeds and search_options')
    parser.add_argument('--output-root', required=True, help='new output directory')
    parser.add_argument('--device', default='cpu')
    args = parser.parse_args()
    config_bytes = Path(args.config).read_bytes()
    config = json.loads(config_bytes)
    source_bytes = Path(config['source']).read_bytes()
    source = FullCellStructureSpec.from_mapping(json.loads(source_bytes))
    from phc2d.surrogates import FrozenBandAdapter
    predictor = FrozenBandAdapter(config['checkpoint'], sha256=config['checkpoint_sha256'], device=args.device)
    options = dict(config['search_options'])
    options['coefficient_keys'] = tuple(tuple(key) for key in options['coefficient_keys'])
    options['bounds'] = tuple(tuple(bound) for bound in options['bounds'])
    options['material_fraction_bounds'] = tuple(options['material_fraction_bounds'])
    if options.get('perturbation_offsets') is not None:
        options['perturbation_offsets'] = tuple(options['perturbation_offsets'])
    parity_tolerance = config.get('device_parity_absolute_tolerance')
    reference = (None if parity_tolerance is None else
                 FrozenBandAdapter(config['checkpoint'], sha256=config['checkpoint_sha256'], device='cpu'))
    result = run_surrogate_design(source, predictor, seeds=config['seeds'], search_options=options,
        output_root=Path(args.output_root), provenance={'config_sha256': hashlib.sha256(config_bytes).hexdigest(),
        'source_sha256': hashlib.sha256(source_bytes).hexdigest(), 'checkpoint_sha256': predictor.checkpoint_sha256,
        'model_name': predictor.model_name, 'k_points_sha256': predictor.k_points_sha256,
        'device': args.device}, parity_reference=reference, parity_absolute_tolerance=parity_tolerance)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()

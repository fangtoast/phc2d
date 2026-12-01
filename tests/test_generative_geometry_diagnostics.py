"""Contract tests for periodic candidate geometry diagnostics."""

import numpy as np
import pytest

from phc2d.inverse.generative.geometry_diagnostics import novelty_by_target, novel_unique_masks, patch_batch_diagnostics, pixel_differences, patch_jumps, threshold_connectivity


def test_pixel_difference_respects_torus_translation():
    mask = np.zeros((8, 8), dtype=np.uint8)
    mask[2:5, 1:3] = 1
    difference = pixel_differences(mask, np.roll(mask, 3, axis=0))
    assert difference['raw'] > 0
    assert difference['periodic_translation_aligned'] == 0


def test_patch_boundary_jumps_keep_original_coordinates():
    mask = np.zeros((8, 8), dtype=np.uint8)
    mask[:, 4:] = 1
    result = patch_jumps(mask, 4)
    assert result == {'boundary_jump_rate': .5, 'interior_jump_rate': 0}
    shifted = patch_jumps(np.roll(mask, 1, axis=1), 4)
    assert shifted['boundary_jump_rate'] == 0
    assert shifted['interior_jump_rate'] > 0
    grouped = patch_batch_diagnostics(np.stack([mask, np.roll(mask, 1, axis=1), np.zeros_like(mask)]), 4)
    assert grouped['unique_shapes'] == 2
    assert grouped['shape_weighted']['boundary_jump_rate'] == .125


def test_threshold_detects_lost_connection_without_torus_edge_artifacts():
    probability = np.zeros((7, 7))
    probability[3, 1:6] = .9
    probability[3, 3] = .5
    result = threshold_connectivity(probability)
    assert result['components_split_at_high_threshold'] == 1
    assert result['removed_pixels_in_split_components'] == 1
    assert len(result['material_component_sizes']['0.45']) == 1
    assert len(result['material_component_sizes']['0.55']) == 2
    probability[:] = 0
    probability[3, [0, 6]] = .9
    assert len(threshold_connectivity(probability)['material_component_sizes']['0.5']) == 1
    with pytest.raises(ValueError):
        threshold_connectivity(np.full((3, 3), 1.1))


def test_novelty_deduplicates_periodic_symmetries_against_development():
    reference = np.zeros((8, 8), dtype=np.uint8)
    reference[1:3, 1:3] = 1
    novel = np.zeros((8, 8), dtype=np.uint8)
    novel[2:5, 2:5] = 1
    candidates = np.stack([reference, novel, np.roll(novel, 3, axis=0)])
    result = novel_unique_masks(candidates, reference[None])
    assert result['novel_unique_count'] == 1
    assert result['rows'][0]['near_development']
    assert result['rows'][2]['duplicate_of'] == 1
    summary = {'occurrences': [{'source_condition': {'lower_band': 3, 'frequency': .44},
        'target': {'lower_band': 3, 'frequency': .44}, 'frequency_condition': True,
        'model_name': 'test', 'training_seed': 1, 'status': 'confirmed_hit', 'pool_index': i} for i in range(3)]}
    report = novelty_by_target(summary, candidates, reference[None])
    assert novelty_by_target(summary, candidates, reference[None], workers=2) == report
    assert report[0]['confirmed_occurrences'] == 3
    assert report[0]['novel_unique_confirmed_masks'] == 1
    pair_row = dict(summary['occurrences'][0], frequency_condition=False)
    separate = novelty_by_target({'occurrences': summary['occurrences'] + [pair_row]}, candidates, reference[None], workers=2)
    assert len(separate) == 2
    assert {row['frequency_condition']: row['confirmed_occurrences'] for row in separate} == {True: 3, False: 1}

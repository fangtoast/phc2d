"""Paired physical comparisons preserve unresolved outcomes."""

import pytest

from phc2d.inverse.generative.paired_diagnostics import paired_frequency_report, paired_hit_gain, paired_models_report


def test_pairing_produces_gain_and_conservative_uncertainty():
    result = paired_hit_gain(['confirmed_hit', 'confirmed_miss', 'unresolved'],
                             ['confirmed_miss', 'confirmed_hit', 'confirmed_miss'])
    assert result['identified_gain_lower'] == 0
    assert result['identified_gain_upper'] == pytest.approx(1 / 3)
    assert result['interval_lower'] < result['identified_gain_lower']
    assert result['interval_upper'] > result['identified_gain_upper']
    assert result['unresolved_pairs'] == 1


def test_zero_discordance_does_not_imply_zero_uncertainty():
    result = paired_hit_gain(['confirmed_miss'] * 64, ['confirmed_miss'] * 64)
    assert result['identified_gain_lower'] == result['identified_gain_upper'] == 0
    assert result['interval_lower'] < 0 < result['interval_upper']
    with pytest.raises(ValueError):
        paired_hit_gain(['confirmed_hit'], [])


def test_frequency_report_keeps_both_directions_and_pair_baseline():
    rows = []
    for noise in (0, 1):
        for source in (.44, .49, None):
            for target in (.44, .49):
                matched = source == target and noise == 0
                rows.append({'model_name': 'periodic_conditional_ddpm_grid', 'frequency_condition': source is not None,
                    'training_seed': 10, 'sampling_seed': 20, 'noise_id': noise,
                    'source_condition': {'lower_band': 3, 'frequency': source if source is not None else .44},
                    'target': {'lower_band': 3, 'frequency': target},
                    'status': 'confirmed_hit' if matched else 'confirmed_miss', 'margin': .01 if matched else -.01})
    report = paired_frequency_report(rows, lower_band=3, frequencies=(.44, .49))[0]
    assert [cell['confirmed_hit'] for cell in report['matrix']] == [1, 0, 0, 1]
    assert all(direction['matching_minus_other']['identified_gain_lower'] == .5 for direction in report['directions'])
    assert all(direction['matching_minus_pair_only']['identified_gain_lower'] == .5 for direction in report['directions'])

    seam_rows = [{**row, 'model_name': 'periodic_seam_dit'} for row in rows if row['frequency_condition']]
    seam_report = paired_frequency_report(seam_rows, lower_band=3, frequencies=(.44, .49))[0]
    assert seam_report['model_name'] == 'periodic_seam_dit'
    assert all(direction['matching_minus_other']['identified_gain_lower'] == .5 for direction in seam_report['directions'])
    unet_frequency_only = [row for row in rows if row['frequency_condition']]
    with pytest.raises(ValueError, match='pair-only comparison'):
        paired_frequency_report(unet_frequency_only, lower_band=3, frequencies=(.44, .49))
    main_report = paired_frequency_report(unet_frequency_only, lower_band=3, frequencies=(.44, .49),
                                          include_pair_only=False)[0]
    assert all('matching_minus_pair_only' not in direction for direction in main_report['directions'])


def test_model_ablation_requires_matching_noise_and_preserves_unresolved():
    rows = []
    for model in ('periodic_seam_dit', 'conditional_patch_dit'):
        for noise in (0, 1):
            condition = {'lower_band': 3, 'frequency': .44}
            rows.append({'model_name': model, 'frequency_condition': True, 'training_seed': 1,
                         'sampling_seed': 2, 'sampling_batch_size': 2, 'noise_id': noise,
                         'source_condition': condition, 'target': condition,
                         'status': 'unresolved' if noise else ('confirmed_hit' if model == 'periodic_seam_dit' else 'confirmed_miss'),
                         'margin': None if noise else (.1 if model == 'periodic_seam_dit' else -.1)})
    report = paired_models_report(rows, model_a='periodic_seam_dit', model_b='conditional_patch_dit')[0]
    assert report['hit_gain']['identified_gain_lower'] == 0
    assert report['hit_gain']['identified_gain_upper'] == 1
    assert report['margin_difference_mean'] == pytest.approx(.2)
    with pytest.raises(ValueError, match='noise identities differ'):
        paired_models_report(rows[:-1], model_a='periodic_seam_dit', model_b='conditional_patch_dit')

import hashlib
import json

from phc2d.query.nine_pair_lock import freeze_from_development, lock_nine_pair_protocol


def test_lock_keeps_power_unknown_for_nonrepresentative_development():
    comparison = {'assessable': True, 'absolute_improvement': .01, 'paired_95_interval': [.001, .02]}
    result = lock_nine_pair_protocol(comparison, {'target_mothers': 512, 'power_target_within_cap': True},
                                     power_population_representative=False, reviewer_gate='failed')
    assert result['strategy'] == 'gradient' and result['enrichment_size'] == 768
    assert not result['power_assessable'] and not result['reviewer_claims_permitted']


def test_lock_can_only_use_hash_pinned_completed_development(tmp_path):
    score = tmp_path/'score.json'
    score.write_text(json.dumps({'status': 'remote_mpb_scoring_formal_wsl_pending', 'reviewer_f2b_gate': 'failed',
                                 'teacher_gradient_search_vs_grid_16': {'assessable': False}}))
    result = freeze_from_development(score, tmp_path/'lock.json', score_sha256=hashlib.sha256(score.read_bytes()).hexdigest())
    assert result['strategy'] == 'grid' and result['enrichment_size'] == 768

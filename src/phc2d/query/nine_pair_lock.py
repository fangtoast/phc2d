"""Lock nine-pair settings using completed development evidence only."""
from __future__ import annotations

import math
import argparse
import json
from pathlib import Path

from phc2d.query.frozen_models import file_sha256


def lock_nine_pair_protocol(search_comparison, power_plan, *, power_population_representative,
                            reviewer_gate):
    """Choose search and enrichment size before inspecting nine-pair test labels.

    A positive paired lower confidence bound selects gradient search; otherwise
    the four-level grid search remains the default. A nonrepresentative or
    missing development population cannot establish power, so the predeclared
    768-mother cap is frozen and power remains explicitly unassessable.
    """
    if reviewer_gate not in ('passed', 'failed', 'not_evaluated'):
        raise ValueError('invalid reviewer gate')
    eligible = bool(search_comparison.get('assessable'))
    interval = search_comparison.get('paired_95_interval')
    improvement = search_comparison.get('absolute_improvement')
    if eligible and (interval is None or len(interval) != 2 or improvement is None
                     or not all(math.isfinite(float(v)) for v in (*interval, improvement))):
        raise ValueError('invalid paired development comparison')
    gradient = eligible and interval is not None and improvement is not None and improvement > 0 and interval[0] > 0
    strategy = 'gradient' if gradient else 'grid'
    valid_power = bool(power_population_representative and power_plan is not None)
    size = int(power_plan['target_mothers']) if valid_power else 768
    if not 512 <= size <= 768:
        raise ValueError('enrichment size outside preregistered range')
    return {'strategy': strategy, 'strategy_basis': 'paired development confidence interval',
            'enrichment_size': size, 'power_assessable': valid_power,
            'power_target_within_cap': power_plan['power_target_within_cap'] if valid_power else None,
            'reviewer_gate': reviewer_gate, 'reviewer_claims_permitted': reviewer_gate == 'passed',
            'locked_before_nine_pair_test_labels': True}


def freeze_from_development(score_path, output, *, score_sha256):
    """Persist a pre-blind protocol; do not infer power from a mismatched cohort."""
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if file_sha256(score_path) != score_sha256:
        raise ValueError('development score hash mismatch')
    score = json.loads(Path(score_path).read_text(encoding='utf8'))
    if score['status'] != 'remote_mpb_scoring_formal_wsl_pending':
        raise ValueError('development scoring is incomplete')
    result = lock_nine_pair_protocol(score['teacher_gradient_search_vs_grid_16'], None,
                                     power_population_representative=False,
                                     reviewer_gate=score['reviewer_f2b_gate'])
    result['development_score_sha256'] = score_sha256
    result['development_recall_discordance'] = score.get('development_recall_discordance', {}).get(result['strategy'])
    result['power_reason'] = 'specified-pair development cohort is not representative of nine-pair enrichment'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--development-score', type=Path, required=True)
    parser.add_argument('--score-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(freeze_from_development(args.development_score, args.output, score_sha256=args.score_sha256)))


if __name__ == '__main__':
    main()

"""Preserve the original F2b physical gate independently of new test sets."""
from __future__ import annotations

import numpy as np


def assess_f2b_physical_gate(frozen_cases, predictions):
    """Require 2/4 recovered openings and zero false opens among 27 closed.

    Categories must come from the frozen EXP-PHY-011 protocol. In particular,
    this function must not recategorize borderline legacy cases using a newer
    uncertainty definition. Other F2b gate requirements are evaluated apart.
    """
    cases = {(int(r['cell']), int(r['band'])): r['category'] for r in frozen_cases}
    if len(cases) != len(frozen_cases) or set(cases.values()) - {'confirmed_open', 'closed', 'unknown'}:
        raise ValueError('invalid frozen legacy cases')
    counts = {name: list(cases.values()).count(name) for name in ('confirmed_open', 'closed', 'unknown')}
    if counts != {'confirmed_open': 4, 'closed': 27, 'unknown': 2}:
        raise ValueError('legacy denominator must remain 4/27/2')
    pred = {(int(r['cell']), int(r['band'])): float(r['gap']) for r in predictions}
    if len(pred) != len(predictions) or set(pred) != set(cases) or not np.isfinite(list(pred.values())).all():
        raise ValueError('legacy predictions do not match frozen cases')
    recovered = sum(pred[key] > 0 for key, category in cases.items() if category == 'confirmed_open')
    false_open = sum(pred[key] > 0 for key, category in cases.items() if category == 'closed')
    return {'confirmed_open': 4, 'closed': 27, 'unknown': 2, 'recovered': int(recovered),
            'false_open': int(false_open), 'physical_component_passed': recovered >= 2 and false_open == 0,
            'other_f2b_components': 'not evaluated by this function'}

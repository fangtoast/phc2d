"""Pre-blind paired noninferiority sample planning from development cases."""
from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np


def _wilson(success, total, z):
    p = success / total
    denominator = 1 + z*z/total
    center = (p + z*z/(2*total)) / denominator
    width = z * math.sqrt(p*(1-p)/total + z*z/(4*total*total)) / denominator
    return max(0., center-width), min(1., center+width)


def plan_enrichment(candidate_recovered, baseline_recovered, *, development_mothers,
                    margin=.05, alpha=.05, power=.8, minimum=512, maximum=768):
    """Estimate mother-level sample need using conservative Wilson bounds.

    Candidate and baseline are paired binary outcomes on development mothers
    with confirmed narrow gaps. ``development_mothers`` includes development
    mothers without such gaps. The Wilson prevalence lower bound is valid as a
    prevalence input only if this development sample represents the proposed
    enrichment distribution; a mismatched pilot must be reported as such.
    """
    candidate, baseline = (np.asarray(v, dtype=bool) for v in (candidate_recovered, baseline_recovered))
    if (candidate.ndim != 1 or not len(candidate) or candidate.shape != baseline.shape
            or development_mothers < len(candidate) or not 0 < margin < 1
            or not 0 < alpha < .5 or not .5 < power < 1 or not 1 <= minimum <= maximum):
        raise ValueError('invalid power-planning inputs')
    z = NormalDist().inv_cdf(1-alpha)
    z_power = NormalDist().inv_cdf(power)
    discordant = int(np.count_nonzero(candidate != baseline))
    p10 = float(np.mean(candidate & ~baseline))
    p01 = float(np.mean(~candidate & baseline))
    difference = p10-p01
    _, discordance_upper = _wilson(discordant, len(candidate), z)
    prevalence_lower, _ = _wilson(len(candidate), development_mothers, z)
    separation = margin + difference
    events = math.ceil((z + z_power)**2 * discordance_upper / separation**2) if separation > 0 else None
    needed = math.ceil(events / prevalence_lower) if events is not None and prevalence_lower > 0 else None
    sufficient = needed is not None and needed <= maximum
    target = min(maximum, max(minimum, needed)) if needed is not None else maximum
    return {'method': 'one-sided normal approximation using Wilson bounds; mother-level',
            'alpha': alpha, 'power': power, 'margin': margin, 'development_events': len(candidate),
            'development_mothers': development_mothers, 'paired_difference': difference,
            'discordant_mothers': discordant, 'discordance_upper': discordance_upper,
            'prevalence_lower': prevalence_lower, 'required_events': events,
            'required_mothers': needed, 'target_mothers': target, 'power_target_within_cap': sufficient}

"""Evaluate frozen candidate rankings against complete coarse and partial dense labels."""

from __future__ import annotations

from numbers import Integral

import numpy as np


def evaluate_margin_ranking(indices, scores, coarse_hits, dense_hits, dense_reviewed, *, budget):
    """Break ties by immutable candidate ID and retain the unreviewed part of each list."""
    ids = np.asarray(indices)
    scores = np.asarray(scores, dtype=float)
    labels = [np.asarray(values) for values in (coarse_hits, dense_hits, dense_reviewed)]
    if (ids.ndim != 1 or ids.dtype.kind not in "iu" or len(np.unique(ids)) != len(ids)
            or scores.shape != ids.shape or not np.isfinite(scores).all()
            or any(values.shape != ids.shape or values.dtype != bool for values in labels)
            or not isinstance(budget, Integral) or isinstance(budget, bool)
            or not 1 <= budget <= len(ids)):
        raise ValueError("invalid candidate IDs, scores, labels or ranking budget")
    coarse, confirmed, reviewed = labels
    if np.any(confirmed & ~reviewed):
        raise ValueError("dense positives must have been reviewed")
    order = np.lexsort((ids, -scores))
    take = order[:budget]
    hits = int(coarse[take].sum())
    positives = int(coarse.sum())
    confirmed_count = int(confirmed[take].sum())
    unknown = int((~reviewed[take]).sum())
    return {
        "pool_count": len(ids), "budget": int(budget),
        "selected_ids": ids[take].tolist(),
        "coarse_positive_count": positives, "coarse_hits": hits,
        "coarse_precision": hits / budget, "coarse_recall": hits / positives if positives else None,
        "dense_confirmed": confirmed_count, "dense_examined": budget - unknown,
        "dense_unknown": unknown, "dense_hit_bounds": [confirmed_count, confirmed_count + unknown],
    }

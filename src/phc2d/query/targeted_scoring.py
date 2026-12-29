"""Score frozen targeted searches against independent MPB at the same k."""
from __future__ import annotations

import numpy as np

from phc2d.query.targeted_metrics import candidate_gap_omission


def _periodic_distance(a, b):
    def norm(x):
        return float(np.linalg.norm((x+.5) % 1.-.5))
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return min(norm(a-b), norm(a+b))


def score_method(model_name, method_name, record, reference, reference_k, reference_bands,
                 same_k_mapping, same_k_bands):
    """Attribute model, selection and reviewer errors for one cell and method."""
    band = int(record['band'])
    k = np.asarray(reference_k, dtype=float)
    truth = np.asarray(reference_bands, dtype=float)
    same = np.asarray(same_k_bands, dtype=float)
    if (k.ndim != 2 or k.shape[1] != 2 or truth.ndim != 2 or len(k) != len(truth)
            or same.ndim != 2 or not 1 <= band < min(truth.shape[1], same.shape[1])
            or not np.isfinite(k).all() or not np.isfinite(truth).all() or not np.isfinite(same).all()):
        raise ValueError('invalid independent MPB scoring arrays')
    method = record['methods'][method_name]
    nomination, physical = method['nomination'], method['physical_review']
    prefix = model_name + '__' + method_name
    review_indices = same_k_mapping[prefix+'__review']
    edge_indices = same_k_mapping[prefix+'__model_edges']
    if len(edge_indices) != 2 or len(review_indices) != nomination['review_query_count']:
        raise ValueError('same-k mapping does not match frozen nomination')
    review_truth = same[review_indices]
    reviewer_bands = np.asarray(physical['review_frequencies'], dtype=float)
    if reviewer_bands.ndim != 2 or len(reviewer_bands) != len(review_truth) or reviewer_bands.shape[1] <= band:
        raise ValueError('reviewer frequencies do not match same-k MPB')
    lower_i, upper_i = int(truth[:, band-1].argmax()), int(truth[:, band].argmin())
    model_lower_error = float(nomination['predicted_lower']-same[edge_indices[0], band-1])
    model_upper_error = float(nomination['predicted_upper']-same[edge_indices[1], band])
    reviewer_error = np.abs(reviewer_bands[:, band-1:band+1]-review_truth[:, band-1:band+1])
    omission = candidate_gap_omission(reference['gap'], review_truth, band)
    return {'cell': int(record['cell']), 'band': band, 'group': record['group'],
            'model': model_name, 'method': method_name, 'reference_gap': float(reference['gap']),
            'reference_u': float(reference['u']), 'reference_category': reference['category'],
            'model_gap': float(nomination['predicted_gap']), 'reviewer_gap': float(physical['gap']),
            'model_lower_same_k_error': model_lower_error, 'model_upper_same_k_error': model_upper_error,
            'reviewer_same_k_mae': float(reviewer_error.mean()),
            'lower_location_distance': _periodic_distance(nomination['predicted_lower_k'], k[lower_i]),
            'upper_location_distance': _periodic_distance(nomination['predicted_upper_k'], k[upper_i]),
            'review_points': len(review_indices), **omission}


def score_full_eigen(model_name, record, reference, same_k_mapping, same_k_bands):
    """Score the full-domain physical search at its own two nominated edges."""
    band = int(record['band'])
    full = record['full_eigen']
    indices = same_k_mapping[model_name+'__full_eigen_edges']
    bands = np.asarray(same_k_bands, dtype=float)
    if len(indices) != 2 or bands.ndim != 2 or not 1 <= band < bands.shape[1] or not np.isfinite(bands).all():
        raise ValueError('invalid full-eigen same-k reference')
    lower_error = float(full['lower']-bands[indices[0], band-1])
    upper_error = float(full['upper']-bands[indices[1], band])
    omission = candidate_gap_omission(reference['gap'], bands[indices], band)
    return {'cell': int(record['cell']), 'band': band, 'group': record['group'],
            'model': 'full_eigen', 'method': 'full_eigen', 'reference_gap': float(reference['gap']),
            'reference_u': float(reference['u']), 'reference_category': reference['category'],
            'model_gap': float(full['gap']), 'reviewer_gap': float(full['gap']),
            'model_lower_same_k_error': lower_error, 'model_upper_same_k_error': upper_error,
            'reviewer_same_k_mae': float((abs(lower_error)+abs(upper_error))/2),
            'review_points': int(full['query_count']), **omission}

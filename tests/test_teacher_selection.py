from phc2d.query.teacher_selection import select_teacher


def test_selection_requires_boundary_slope_and_time_reversal():
    def row(model, boundary, cosine, edge, reverse=0):
        return {'model': model, 'max_g2': 32, 'cell': 1, 'checkpoint_sha256': model,
                'boundary_max_abs_diff': boundary, 'direction_cosines': [cosine],
                'lower_edge_error': edge, 'upper_edge_error': edge,
                'time_reversal': {'frequency_max_abs_diff': reverse, 'slope_odd_max_abs_diff': reverse}}
    records = [row('bad_boundary', 0.01, 0.99, 0.001), row('bad_direction', 0, 0.97, 0.001),
               row('bad_reverse', 0, 0.99, 0.001, 0.01), row('valid', 0, 0.99, 0.003)]
    assert select_teacher(records)['selected']['model'] == 'valid'

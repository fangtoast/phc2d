import numpy as np

from phc2d.query.frequency_probe_summary import summarize


def test_summary_pairs_mothers_and_keeps_seed_metrics():
    all_seeds = []
    for seed in range(3):
        records = []
        for cell in (1, 2):
            metrics = {}
            for model, value in [('fixed_cubic', 1.), ('continuous', 1.5)]:
                metrics[model] = {resolution: {cat: {'mae': value, 'mre_pct': value*10}
                    for cat in ('grid', 'offgrid', 'boundary', 'extrema')} for resolution in ('64', '128')}
            timing = {name: {'seconds': [.1, .2]} for name in ('fixed_cubic', 'continuous')}
            records.append({'cell': cell, 'group': 'random', 'metrics': metrics, 'timing': timing})
        all_seeds.append(records)
    result = summarize(all_seeds, resamples=10)
    first = result['stratified'][0]
    assert first['mothers'] == 2 and np.isclose(first['continuous_minus_fixed'], .5)
    assert len(first['fixed_seed_means']) == 3

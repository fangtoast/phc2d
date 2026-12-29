import numpy as np

from phc2d.query.multipair_reference import all_pair_edges, summarize_convergence


def test_shared_reference_edges_and_uncertainty_categories():
    w = np.array([[1., 2., 3., 4.], [1.1, 2.05, 3.1, 4.1]])
    np.testing.assert_allclose(all_pair_edges(w), [[1.1, 2.], [2.05, 3.], [3.1, 4.]])
    e = np.tile(np.array([[1., 1.02], [2., 1.98], [3., 3.00001]]), (3, 5, 1, 1))
    e[0, -1, 0, 0] += .001
    out = summarize_convergence(e)
    assert out['category'].tolist() == ['open', 'closed', 'unknown']
    np.testing.assert_allclose(out['uncertainty'], [.001, .00005, .00005])

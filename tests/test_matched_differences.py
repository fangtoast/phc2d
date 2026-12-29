import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.sibling_training import batch_loss, forward_stats


def test_history_only_normalization():
    torch = pytest.importorskip("torch")
    w = torch.arange(32, dtype=torch.float32).reshape(4, 2, 2, 2)
    bands = torch.tensor([0, 0, 1, 1])
    stats = forward_stats(w, bands, 2)
    torch.testing.assert_close(stats["means"][0], w[:2].mean((0, 1)))
    torch.testing.assert_close(stats["means"][1], w[2:].mean((0, 1)))
    torch.testing.assert_close(stats["sigma"], (w - stats["means"][bands, None]).std())
    with pytest.raises(ValueError):
        forward_stats(w, bands, 3)
    with pytest.raises(ValueError):
        forward_stats(w*0, bands, 2)


@pytest.mark.parametrize("arm", ["forward", "siamese"])
def test_differences_use_matched_parent_and_child(arm):
    torch = pytest.importorskip("torch")
    cells = torch.arange(5, dtype=torch.float32).reshape(5, 1, 1, 1)
    w = cells[:, 0].expand(-1, 2, 2)
    data = dict(history=(cells[:2][None], w[:2][None], torch.tensor([0])),
                x=cells[2:][None], w=w[2:][None], band=torch.tensor([0]), k=torch.zeros(2, 2),
                scale=torch.tensor(1.), freq=torch.tensor([.76, .8]),
                means=torch.zeros(1, 2, 2), sigma=torch.tensor(2.))

    def oracle(x, other, bands, k):
        assert not other.any() and len(x) == 6
        assert x.flatten().tolist() == [2, 2, 0, 3, 4, 1]
        return x[:, 0].expand(-1, 2, 2)/(2 if arm == "forward" else 1)

    args = data, np.array([0]), np.array([0]), arm
    total, extra = batch_loss(oracle, *args)
    assert total == extra == 0
    wrong, _ = batch_loss(lambda *a: -oracle(*a), *args)
    assert wrong > 0


def test_reachability_separates_unresolved_from_confirmed_misses():
    from phc2d.workflows.inverse.design_diagnostics.matched_differences import request_classes

    margin = np.array([[[2.], [-2.], [-2.]], [[-2.], [2.], [1.]],
                       [[-2.], [-2.], [-2.]], [[-2.], [-1.], [-2.]], [[1.], [3.], [3.]]])
    masks = request_classes(margin, np.ones((5, 3)))
    assert np.array_equal(sum(masks.values()), np.ones((5, 1)))
    assert np.flatnonzero(masks["repairable"]).tolist() == [1]
    assert np.flatnonzero(masks["unreachable"]).tolist() == [2]
    assert np.flatnonzero(masks["unresolved"]).tolist() == [3, 4]


def test_matched_triplets_reproduce_old_scores():
    from phc2d.workflows.inverse.design_diagnostics.matched_differences import triplets
    from phc2d.workflows.inverse.design_diagnostics.seed_mixture import decisions

    rng = np.random.default_rng(755)
    a, b = rng.normal(size=(2, 9, 12, 3, 2)).astype(np.float32)
    old = decisions(a, b)
    for label in ("mix21", "paired"):
        result = triplets(dict(paired=a, ranked=b), label)
        np.testing.assert_array_equal(result.argmax(2), old[label])


def test_identical_predictions_have_zero_contrasts():
    from phc2d.workflows.inverse.design_diagnostics.matched_differences import analyze

    m = np.array([[[0., -1.], [.5, -.1], [.1, .1]]] * 3)
    scores = {f"{s}/30/{a}": np.repeat(m[None], 9, axis=0)
              for s in ("idw", "known") for a in ("paired", "siamese", "forward", "ranked")}
    labels = dict(margin=m, error=np.zeros((3, 3)))
    cfg = dict(bootstrap=dict(seed=10, draws=30), primary="idw/paired_minus_siamese")
    metrics, actions = analyze(scores, labels, np.arange(3), cfg)
    assert metrics["primary"]["interval"] == [0., 0.]
    assert not metrics["primary"]["priority"]
    assert metrics["methods"]["idw/siamese"]["correct_order"] == [6]*9
    assert metrics["methods"]["idw/keep"]["regret"] == pytest.approx(.8)
    assert metrics["methods"]["idw/forward"]["strata"]["unreachable"] is None
    assert np.array(actions["idw/paired"]).shape == (9, 3, 2)
    scores["idw/30/forward"][0, 0, 0, 0] = np.nan
    with pytest.raises(ValueError, match="invalid fold scores"):
        analyze(scores, labels, np.arange(3), cfg)

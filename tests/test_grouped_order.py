import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.grouped_order import fold_plan, isolate
from phc2d.workflows.inverse.design_diagnostics.sibling_training import supervision, batches


def test_complete_families_are_held_out_once():
    ok = np.arange(20) < 18
    result = fold_plan(ok, np.arange(20) % 3, folds=3, sizes=[4, 8], seed=12)
    assert sorted(i for x in result for i in x["valid"]) == list(range(18))
    for x in result:
        assert not set(x["valid"]) & set(x["train"]["8"])
        assert x["train"]["8"][:4] == x["train"]["4"]


def test_full_history_groups_are_purged():
    rng = np.random.default_rng(72)
    history = rng.integers(2, size=(4, 2, 1, 8, 8))
    masks = rng.integers(2, size=(2, 3, 8, 8))
    history[0, 1, 0] = np.roll(np.rot90(masks[1, 2]), 3, 1)
    kept, hits = isolate(history, np.array(["a", "a", "b", "c"]), masks, ["b", "d"], 0.)
    assert kept.tolist() == [3] and hits == [[5, 1, 0]]
    masks[0, 0] = masks[1, 2]
    with pytest.raises(ValueError, match="overlap"):
        isolate(history, np.array(["a", "a", "b", "c"]), masks, ["b", "d"], 0.)


def test_same_exposure_and_history_order():
    orders = []
    for size in [15, 30]:
        h, ids = zip(*batches(808, np.arange(size), 120, 128, np.random.default_rng(78)))
        np.testing.assert_array_equal(np.bincount(np.concatenate(ids)), np.full(size, 120//size))
        orders.append(np.concatenate(h))
    np.testing.assert_array_equal(*orders)
    assert sorted(orders[0]) == list(range(808))


def test_loss_ignores_ambiguous_direction_and_has_dead_zone():
    torch = pytest.importorskip("torch")
    pred = torch.tensor([[.5, -1.]], requires_grad=True)
    truth = torch.tensor([[.25, 1.]])
    err = torch.tensor([[.4]])
    loss = supervision("interval", pred, truth, truth, err, 1.)
    loss.backward()
    assert pred.grad[0, 0] == 0 and pred.grad[0, 1] < 0
    assert supervision("clear", pred, truth, truth, err, 1.).item() == pytest.approx(np.log1p(np.e))
    assert supervision("paired", pred, truth, truth, err, 1.) == 0
    assert supervision("ranked", pred, truth, truth, err, 1.) > 0


def test_paired_contrast_preserves_two_targets_in_each_fold():
    from phc2d.workflows.inverse.design_diagnostics.sibling_evaluation import contrast

    m = np.array([[[0., 0.], [1., -1.], [2., 3.]], [[0., 0.], [1., -1.], [2., 3.]]])
    a = np.array([[1, 1], [2, 2]])
    b = np.zeros((2, 2), dtype=int)
    row = contrast(m, a, b, np.array([0, 1]), seed=8, draws=1000)
    assert row["changed"] == 4 and row["better"] == 3 and row["worse"] == 1
    assert row["difference"] == pytest.approx(-1.25)
    assert row["per_fold"] == [0., -2.5]
    assert row["interval"] == pytest.approx([-2.5, 0.])


def test_duplicate_held_out_family_stops_before_reading_files(tmp_path):
    from phc2d.workflows.inverse.design_diagnostics.sibling_evaluation import assemble

    with pytest.raises(ValueError, match="exactly once"):
        assemble(tmp_path, {}, dict(eligible=[1, 2], folds=[dict(valid=[1]), dict(valid=[1])]), {})

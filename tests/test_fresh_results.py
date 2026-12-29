"""Check 154 result integrity, request coverage and actual timing accounting."""
import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics import fresh_results as results


def test_incomplete_runs_never_open_measurements_or_write_scores(tmp_path, monkeypatch):
    results.write(tmp_path / "analysis_lock.json", {})
    pin = results.digest(tmp_path / "analysis_lock.json")

    def partial(out, bound, deep):
        assert deep
        return None, [], dict(complete=False)

    monkeypatch.setattr(results.runner, "reconcile", partial)
    with pytest.raises(ValueError, match="scoring lock"):
        results.finalize(tmp_path, "changed", "bound")
    with pytest.raises(ValueError, match="incomplete dense"):
        results.finalize(tmp_path, pin, "bound")
    assert not (tmp_path / "analysis").exists()


def test_shuffled_dense_records_require_all_masks_and_correct_offsets():
    roster, rows = [], []
    for i in range(32):
        count = 3 if i in (16, 22) else 5
        roster.append(dict(first=len(rows), count=count, sha256=[f"{i}_{a}" for a in range(count)]))
        for a in range(count):
            rows.append(dict(input=dict(family=i, arm=a, index=len(rows), sha256=f"{i}_{a}"),
                             output=dict(edges=[i, a], error=0., converged=True)))
    clean = np.arange(156) % 3 == 0
    np.random.default_rng(154).shuffle(rows)
    panel = results.dense_panel(roster, rows, clean)
    for i, r in enumerate(roster):
        for a in range(r["count"]):
            assert panel["clean"][i, a] == clean[r["first"] + a]
            np.testing.assert_array_equal(panel["edges"][i, a], [i, a])
    assert np.isnan(panel["edges"][[16, 22], 3:]).all()
    with pytest.raises(ValueError, match="incomplete action"):
        results.dense_panel(roster, rows[:-1], clean)
    with pytest.raises(ValueError, match="duplicate"):
        results.dense_panel(roster, rows[:-1] + rows[:1], clean)
    rows[0]["input"]["index"] += 1
    with pytest.raises(ValueError, match="mismatched"):
        results.dense_panel(roster, rows, clean)


def test_control_costs_separate_and_raw_times_required(tmp_path):
    data = {}
    name = "cell_0_1.npz"
    for filename in [name] + [f"control_children_{i}.npz" for i in range(4)]:
        path = tmp_path / filename
        np.savez(path, ids=np.arange(8), wall=[1., 2.], cpu=[3., 4.])
        data[filename] = dict(points=8, seconds=3., cpu=7., sha256=results.digest(path),
                              max_control_error=None if filename == name else 1e-6)
    results.write(tmp_path / "children_cost.json",
                  dict(records=data, wall=17., new_points=8, control_points=32))
    cost = results.phase_cost(tmp_path, "children", [name])
    assert cost["new"]["cpu"] == 7. and cost["controls"]["cpu"] == 28.
    assert cost["wall"] == 17. and cost["new"]["seconds"] == 3.
    np.savez(tmp_path / name, ids=np.arange(8), wall=[1., 1.], cpu=[3., 4.])
    with pytest.raises(ValueError, match="timing"):
        results.phase_cost(tmp_path, "children", [name])

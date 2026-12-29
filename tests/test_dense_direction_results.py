import json

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.dense_direction_results import (
    LOCK,
    pool,
    prefix,
    run,
    score,
    summarize,
    write,
)


def panel():
    # Family zero has no reverse edits. Family two has one failed edit.
    targets = np.zeros((3, 2))
    lower = np.array([[1, 3, 1, -50, -50], [1, 2, -2, -4, -5], [-2, 1, 0, -2, 2]], float)
    edges = np.stack((lower, np.full_like(lower, 100.0)), axis=2)
    radius = np.full_like(lower, 0.25)
    available = np.ones_like(lower, bool)
    available[0, 3:] = False
    ok = available.copy()
    ok[2, 3] = False
    ref = pool(edges, radius, ok, available, targets)
    actions = dict(original=np.zeros((3, 2), int), broad=np.array([[0, 0], [2, 2], [3, 0]]))
    actions.update(directed=actions["original"], shared=actions["broad"])
    return ref, actions


def evaluate(ref, actions):
    clean = np.ones((3, 5), bool)
    clean[1, 2] = False
    return score(
        ref,
        np.arange(3),
        np.zeros((3, 2)),
        clean,
        actions,
        dict.fromkeys(actions, {}),
        dict(seed=13, draws=10000),
    )


def test_unavailable_cannot_affect_oracle_or_be_selected():
    ref, actions = panel()
    assert ref["status"][0, 0, 3] == "unavailable"
    assert ref["oracle"][0, 0] == -1
    actions["broad"][0, 0] = 3
    with pytest.raises(ValueError, match="unavailable"):
        evaluate(ref, actions)


def test_invalid_family_counts_for_status_but_never_regret():
    ref, actions = panel()
    result, rows = evaluate(ref, actions)
    assert result["requests"] == 6 and result["excluded"] == [2]
    method = result["methods"]["broad"]
    assert method["hits"] == 3 and method["unresolved"] == 1
    assert method["repaired"] == 2 and method["clean_hits"] == 1
    assert method["regret"] == 1.5 and result["methods"]["original"]["regret"] == 3.0
    assert all((row["regret"] == "") == (row["family"] == 2) for row in rows)
    assert not result["comparisons"]["broad-original"]["gates"]["unresolved"]
    assert not result["comparisons"]["broad-original"]["gates"]["retained"]
    assert ref["status"][2, 0, 2] == "unresolved"


def test_paired_targets_and_cancellation_of_identical_selections():
    ref, actions = panel()
    actions["broad"][1] = [2, 1]
    c = evaluate(ref, actions)[0]["comparisons"]
    assert c["broad-original"]["nominal"]["interval"] == [-1.0, 0.0]
    assert c["broad-original"]["nominal"]["by_target"] == [-1.5, 0.5]
    assert c["broad-original"]["adverse"]["mean"] == -0.25
    assert c["shared-broad"]["adverse"]["interval"] == [0.0, 0.0]
    assert not c["shared-broad"]["passed"]


def test_nominal_gain_can_fail_sensitivity_or_joint_gate():
    ref, actions = panel()
    ref["m"][:, :, 2] = ref["m"][:, :, 0] + 0.1
    ref["status"][:, :, 2] = ref["status"][:, :, 0]
    actions["broad"][:] = 2
    c = evaluate(ref, actions)[0]["comparisons"]["broad-original"]
    assert c["passed"] and not c["passed_adverse"]
    ref["status"][2, :, 2] = "miss"
    c = evaluate(ref, actions)[0]["comparisons"]["broad-original"]
    assert c["gates"]["regret"] and not c["passed"]


def test_radius_boundary_is_unresolved():
    edges = np.tile([-1.0, 2.0], (1, 5, 1))
    ok = np.ones((1, 5), bool)
    ref = pool(edges, np.ones((1, 5)), ok, ok, np.array([[0.0, 3.0]]))
    assert (ref["status"] == "unresolved").all()


def test_full_synthetic_panel_without_selected_case_and_locked_choices(tmp_path):
    ids = np.delete(np.arange(32), [2, 11, 18])
    x = dict(
        parent=np.zeros((32, 52, 2)),
        original=np.zeros((32, 2, 8, 2)),
        reverse=np.zeros((29, 2, 8, 2)),
        targets=np.tile([0.76, 0.80], (32, 1)),
        add=np.ones(32, bool),
        ids=ids,
        edges=np.zeros((32, 3, 2)),
        error=np.zeros((32, 3)),
        clean=np.ones((32, 5), bool),
    )
    ok = np.ones((32, 3), bool)
    ok[19, 1] = False
    x["valid"] = ok.all(1)
    methods = {
        name: dict(cost=dict(separate=4352, shared=2176))
        for name in "original opposite broad thin directed reverse add remove shared all_four".split()
    }
    methods["all_four"]["cost"] = dict(separate=5280, shared=2640)
    write(
        tmp_path / "results.json",
        dict(sparse=dict(methods=methods, dense_original_n=31, dense_original_regret=0.0)),
    )
    history = tmp_path / "history.csv"
    history.write_text(",".join(methods) + "\n" + ("0," * 9 + "0\n") * 64)
    cells = {
        (int(i), a): dict(
            edges=[0.7, 0.9] if i == 9 else [0.0, 0.0],
            error=0.0,
            converged=True,
            max_difference=0.0,
        )
        for i in ids
        for a in (3, 4)
    }
    cfg = dict(bootstrap=dict(seed=5, draws=100))
    result, rows = summarize(x, ok, cells, tmp_path, cfg)
    assert len(rows) == 640 and result["all"]["complete"] == 31
    assert result["all"]["methods"]["original"]["regret"] > 0
    reduced = result["without_9"]
    assert reduced["complete"] == 30 and reduced["requests"] == 62
    assert reduced["methods"]["original"]["regret"] == 0
    assert reduced["methods"]["all_four"]["cost"] == dict(separate=5112, shared=2556)
    json.dumps(result, allow_nan=False)
    history.write_text(history.read_text().replace("0,", "1,", 1))
    with pytest.raises(AssertionError):
        summarize(x, ok, cells, tmp_path, cfg)
    del cells[9, 3]
    with pytest.raises(ValueError, match="missing spectra"):
        summarize(x, ok, cells, tmp_path, cfg)


def test_audit_only_advances_after_done_and_raw_identity_check(tmp_path):
    item = dict(family=0, arm=3)
    budget = dict(per_mask_minutes=30, local_minutes=960, max_new=1)
    row = dict(input=item, output={"sample": 1}, seconds=2.0)

    def audit(value=1):
        return prefix(tmp_path, [[item]], budget, lambda e: dict(sample=value))[1]

    write(tmp_path / "start_0.json", dict(lock=LOCK, spent=0.0))
    write(tmp_path / "check_0_3.json", row)
    assert not audit()["complete"] and audit()["verified"] == 1
    write(tmp_path / "done_0.json", dict(lock=LOCK, rows=[row], spent=2.0))
    assert audit()["complete"]
    with pytest.raises(ValueError, match="changed"):
        audit(2)
    write(tmp_path / "start_1.json", {})
    with pytest.raises(ValueError, match="out-of-order"):
        audit()
    (tmp_path / "PAUSE").touch()
    with pytest.raises(ValueError, match="stopped"):
        audit()


def test_reject_unknown_lock_before_reading_results(tmp_path):
    write(tmp_path / "lock.json", {})
    with pytest.raises(ValueError, match="unknown experiment lock"):
        run(tmp_path, True)
    assert not (tmp_path / "analysis").exists()

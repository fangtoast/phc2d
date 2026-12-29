"""Synthetic acceptance for the standalone 148 verifier. No research spectra or MPB required."""

from hashlib import sha256
import csv
import json
from zipfile import ZipFile

import numpy as np
import pytest

from phc2d.workflows.inverse.bandedit import build_dense_panel, verify_dense_panel

from phc2d.workflows.inverse.design_diagnostics.dense_direction_results import summarize
from phc2d.workflows.inverse.design_diagnostics.direction_transfer import combine


@pytest.fixture
def tools():
    return build_dense_panel, verify_dense_panel


def test_interrupted_time_is_not_free(tools):
    _, v = tools
    r = dict(upper_seconds=1000, continued_seconds=394.0, reused_blocks=13)
    v.verify_recovery(dict(recovery=r, seconds=1394.0))
    with pytest.raises(AssertionError):
        v.verify_recovery(dict(recovery=r, seconds=394.0))
    with pytest.raises(AssertionError):
        v.verify_recovery(dict(recovery=dict(r, reused_blocks=12), seconds=1394.0))


def test_no_partial_or_stopped_package(tmp_path, tools):
    build, _ = tools
    for marker in ("", "PAUSE", "STOP.json"):
        if marker:
            (tmp_path / marker).touch()
        with pytest.raises(ValueError, match="Complete acquisition"):
            build.require_complete(tmp_path)


def test_resolution_and_grid_integrity(tools):
    _, v = tools
    ends = np.cumsum([81, 289, 629, 1, 1, 1089, 1, 1])
    k = np.column_stack([np.arange(ends[-1]) / ends[-1], np.zeros(ends[-1])])
    y = np.tile([0.72, 0.83], (len(k), 1))
    y[-1, 0] = 0.721
    probes = np.tile([0.721, 0.83], (2, 2, 1))
    loc = k[[-1, 0]]
    assert not v.endpoint(k, y, ends, probes, loc, k[:8], y[:8])["converged"]
    with pytest.raises(AssertionError):
        v.endpoint(k, y, ends, probes, loc[::-1], k[:8], y[:8])
    with pytest.raises(AssertionError):
        v.endpoint(k, y, ends, probes, loc, k[:8], y[:8] + 0.001)


def test_frozen_unavailable_opposites_and_ties(tools):
    _, v = tools
    obs = [np.tile([0.73, 0.81], (n, 1)) for n in (52, 8, 8)]
    picks, cost = v.sparse_policy(obs, False)
    assert all(a == 0 for a, _ in picks.values())
    assert all(c == dict(separate=136, shared=68) for c in cost.values())
    assert v.status(0.001, 0.001, True) == "unresolved"
    assert v.status(1.0, 0.0, False) == "unresolved"


def synthetic(folder, v):
    grid = np.column_stack([np.arange(2088) / 5000, np.zeros(2088)])
    ids = np.delete(np.arange(32), [2, 11, 18])
    targets = np.tile([0.76, 0.8], (32, 1))
    masks = np.zeros((32, 5, 64, 64), np.uint8)
    for i in range(32):
        masks[i, :, 0, i] = 1
        masks[i, :, 1, :2] = 1
        for a in range(1, 5):
            masks[i, a, 2 if a <= 2 else 1, (a - 1) % 2] = int(a <= 2)
    measured, ledger, extra = {}, {}, {}
    ref = np.zeros((32, 5, 2))
    radius = np.zeros((32, 5))
    good = np.ones((32, 5), bool)
    for i, a in np.ndindex(32, 5):
        if i in (2, 11, 18) and a >= 3:
            continue
        tag = f"{i}_{a}"
        delta = (i % 5 - 2) * 0.004
        edge = np.array([0.748 + delta - 0.001 * a, 0.790 + delta - 0.001 * a])
        err = 0.0008 if (i, a) in ((19, 1), (4, 4)) else 0.00005
        probes = np.tile(edge, (2, 2, 1))
        probes[1, 0, 0] += err
        err = float(probes[1, 0, 0] - edge[0])
        ref[i, a] = edge
        radius[i, a] = err
        good[i, a] = err <= 0.0005
        row = dict(
            k=grid,
            y=np.tile(edge, (len(grid), 1)),
            ends=np.cumsum([81, 289, 629, 0, 0, 1089, 0, 0]),
            probes=probes,
            location=grid[[0, 0]],
        )
        measured.update({tag + "_" + k: val for k, val in row.items()})
        ledger[tag] = dict(
            hash=sha256(masks[i, a].tobytes()).hexdigest(),
            sampling=0.0,
            resolution=err,
            max_difference=0.0,
            converged=bool(good[i, a]),
            seconds=1001.0 if tag == "24_4" else 1.0,
            source=102 if a < 3 else 147 if (i, a) == (9, 3) else 148,
        )
        if tag == "24_4":
            ledger[tag]["recovery"] = dict(upper_seconds=1000, continued_seconds=1.0, reused_blocks=13)
        if a >= 3:
            extra[i, a] = dict(edges=edge, error=err, converged=good[i, a], max_difference=0.0)
    x = dict(
        ids=ids,
        targets=targets,
        add=np.ones(32, bool),
        sizes=np.ones(32, int),
        masks=masks[:, :3],
        new_masks=masks[ids, 3:],
        parent=np.repeat(ref[:, 0:1, :], 52, axis=1),
        original=np.repeat(ref[:, 1:3, None, :], 8, axis=2),
        reverse=np.repeat(ref[ids, 3:, None, :], 8, axis=2),
        plan=np.tile(np.arange(52), (32, 1)),
        points=np.tile(np.arange(8), (32, 1)),
        edges=ref[:, :3],
        error=radius[:, :3],
        valid=good[:, :3].all(1),
        clean=np.ones((32, 5), bool),
    )
    act, value, cost, _, _ = combine(x, ids, x["reverse"])
    history = []
    for i, j in np.ndindex(32, 2):
        history.append(
            dict(
                family=i,
                target=targets[i, j],
                **{k: a[i, j] for k, a in act.items()},
                **{"margin_" + k: m[i, j] for k, m in value.items()},
            )
        )

    def table(name, rows):
        with (folder / name).open("w", newline="") as stream:
            w = csv.DictWriter(stream, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    table("history.csv", history)
    prior = dict(
        sparse=dict(
            methods={k: dict(cost=c) for k, c in cost.items()},
            dense_original_n=31,
            dense_original_regret=0.0,
        )
    )
    (folder / "results.json").write_text(json.dumps(prior))
    cfg = dict(bootstrap=dict(seed=20261216, draws=10000))
    summary, rows = summarize(x, good[:, :3], extra, folder, cfg)
    summary.update(
        experiment_id="EXP-INV-148",
        lock=v.LOCK,
        primary="broad-original",
        reused_seconds=1.0,
        acquisition=dict(complete=True, batches=8, verified=57, seconds=1057.0),
        **cfg,
    )
    table("requests.csv", rows)
    (folder / "results.json").write_text(json.dumps(summary, allow_nan=False))
    (folder / "ledger.json").write_text(json.dumps(ledger))
    np.save(folder / "grid.npy", grid)
    np.savez_compressed(folder / "measurements.npz", **measured)
    np.savez_compressed(folder / "transfer.npz", **x)


def test_synthetic_package_and_recomputed_gate(tmp_path, tools):
    build, v = tools
    folder = tmp_path / "inputs"
    folder.mkdir()
    synthetic(folder, v)
    path = tmp_path / "fixture.zip"
    build.package({f.name: f.read_bytes() for f in folder.iterdir()}, path)
    dest = tmp_path / "extracted"
    with ZipFile(path) as z:
        z.extractall(dest)
    report = dest / "results.json"
    data = json.loads(report.read_bytes())
    assert data["all"]["excluded"] == [4, 19]
    assert data["without_9"]["complete"] == 29
    entry = data["without_9"]["comparisons"]["broad-original"]
    entry["passed"] = not entry["passed"]
    report.write_text(json.dumps(data))
    manifest = dest / "SHA256SUMS"
    manifest.write_text(
        "".join(
            f"{sha256(f.read_bytes()).hexdigest()}  {f.name}\n"
            for f in dest.iterdir()
            if f != manifest
        )
    )
    with pytest.raises(AssertionError):
        v.verify(dest)

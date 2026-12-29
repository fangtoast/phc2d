"""Keep EXP-INV-155 location proposals fixed while scoring the observed 52+8+8 points."""
import csv
from pathlib import Path
import sys

import numpy as np
import yaml

from .direction_scores import margins
from .edit_direction import digest, verify
from .fresh_measurements import load, save
from .online_parent import read, write
from .proposal_measurements import POLICIES, legacy, schedule

METER = "a832ba813691f427e4a796be4c7e1ecf92cd474ac6991b2ca307f60e3f813b7b"
HISTORY = "06283863d40d68974f8931bcdabb0a25962f1083adc07621669849c6f9aada37"


def rank(parent, targets, add, sites, spectra):
    """Column order for margins: parent, add, remove. Action 0 keeps the parent."""
    n = len(parent)
    if (parent.shape != (n, 52, 2) or targets.shape != (n, 2) or sites.shape != (n, 2)
            or sites.dtype.kind not in "iu" or np.any((sites < 0) | (sites >= 18))
            or add.shape != (n,) or add.dtype.kind != "b"):
        raise ValueError("invalid proposal panel")
    # Index only the submitted pair, even when a larger shared pool is measured.
    obs = np.stack([spectra[i, d, sites[i, d]] for i, d in np.ndindex(n, 2)])
    if (obs.shape != (2*n, 8, 2) or not np.isfinite(obs).all()
            or not np.isfinite(parent).all() or not np.isfinite(targets).all()):
        raise ValueError("invalid sparse panel")

    def edges(y):
        return np.stack([y[..., 0].max(-1), y[..., 1].min(-1)], -1).astype(float)

    values = margins(np.concatenate([edges(parent)[:, None], edges(obs).reshape(n, 2, 2)], 1), targets)
    # 143 breaks exact ties in favor of the parent, then the original edit direction.
    order = np.where(add[:, None], [0, 1, 2], [0, 2, 1])
    index = np.take_along_axis(values, order[:, None], axis=2).argmax(-1)
    columns = np.take_along_axis(order, index, axis=1)
    ids = np.column_stack([np.zeros(n, int), 1 + sites[:, 0], 19 + sites[:, 1]])
    actions = np.take_along_axis(ids, columns, axis=1)
    return actions, values


def baseline(old, new, spectra, history):
    """Replay every historical action and margin without reading any new spectra."""
    with history.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    n = len(old["ids"])
    if len(rows) != 2*n:
        raise ValueError("incomplete 143 ledger")
    results = {}
    for slot, policy in enumerate(("broad", "thin")):
        actions, scores = rank(old["parent"], old["targets"], old["add"], new[policy], spectra)
        for r, row in enumerate(rows):
            i, t = divmod(r, 2)
            arms = [0] + [1 + legacy(old["add"][i], d, slot) for d in (0, 1)]
            ids = [0, 1+slot, 19+slot]
            if (int(row["family"]) != old["ids"][i] or float(row["target"]) != old["targets"][i, t]
                    or int(row["original_add"]) != old["add"][i]
                    or int(row[policy]) != arms[ids.index(actions[i, t])]):
                raise ValueError("changed 143 decision")
            np.testing.assert_array_equal(scores[i, t], [float(row[f"margin_{a}"]) for a in arms])
        results[policy] = actions
    return results


def consume(meter, cfg, old, new, tasks, records, spectra):
    """Validate all raw files. Controls never replace cached values."""
    for i, d, s in tasks:
        path = meter / f"raw_{i}_{d}_{s}.npz"
        record = records[path.name]
        mask = new["banks"][i, d, s]
        if digest(path) != record["sha256"] or record["points"] != 8:
            raise ValueError("changed record")
        raw = load(path)
        for key, expected in (("ids", np.arange(8)), ("k", old["k"][i]), ("mask", mask), ("sizes", [8])):
            np.testing.assert_array_equal(raw[key], expected)
        y = raw["bands"]
        if (y.shape != (8, 10) or not np.isfinite(y).all() or np.any(np.diff(y, axis=1) < -1e-7)
                or raw["cpu"].sum() != record["cpu"] or raw["wall"].sum() != record["seconds"]):
            raise ValueError("bad spectrum or cost")
        obs = y[:, 7:9].astype(np.float32)
        if s < 2:
            diff = float(abs(obs-spectra[i, d, s]).max())
            if diff != record["max_control_error"] or diff > cfg["solver"]["max_difference"]:
                raise ValueError("failed control")
        else:
            if (i, d, s) in spectra or record["max_control_error"] is not None:
                raise ValueError("unexpected observation")
            spectra[i, d, s] = obs


def run(meter, pin=None):
    lock = meter / "lock.json"
    verify({lock: METER})
    locks = read(lock)
    verify(locks)
    cfg = yaml.safe_load((meter / "config.resolved.yaml").read_bytes())
    root = Path(cfg["source"])
    previous = Path(cfg["observations"])
    history = previous.with_name("history.csv")
    verify({history: HISTORY})
    with np.load(previous) as z:
        old = {k: z[k] for k in ("ids", "points", "sizes", "cells", "k", "children", "add", "parent", "targets")}
    new = load(root / "proposals.npz")
    design = load(meter / "design.npz")
    tasks, selected = schedule(old, new, cfg)
    np.testing.assert_array_equal(design["tasks"], tasks)
    np.testing.assert_array_equal(design["selected"], selected)
    spectra = {(i, d, s): old["children"][i, legacy(old["add"][i], d, s)]
               for i, d, s in selected if s < 2}
    replay = baseline(old, new, spectra, history)
    code = [Path(__file__), Path(__file__).with_name("direction_scores.py")]
    frozen = root / "decision_lock.json"
    if pin is None:
        if (meter / "started.json").exists():
            raise ValueError("cannot freeze after measurements")
        write(frozen, {history.as_posix(): HISTORY, lock.as_posix(): METER,
                       **{p.resolve().relative_to(Path.cwd()).as_posix(): digest(p) for p in code}})
        print("PASS 184 historical actions and 552 margins. No new observations.", digest(frozen))
        return
    verify({frozen: pin})
    verify(read(frozen))
    if (meter / "STOP.json").exists() or (meter / "PAUSE").exists():
        raise ValueError("paused")
    done = meter / "done.json"
    complete = read(done)
    verify(complete)
    expected = {**locks, lock.as_posix(): METER}
    start, costs = meter / "started.json", meter / "costs.json"
    for path in (start, costs):
        expected[path.as_posix()] = digest(path)
    totals = read(costs)
    records = totals["records"]
    names = [f"raw_{i}_{d}_{s}.npz" for i, d, s in tasks]
    if (read(start)["pin"] != METER or list(records) != names or totals["points"] != len(tasks)*8
            or not 0 < totals["seconds"] <= 60*cfg["budget"]["minutes"]
            or sum(r["cpu"] for r in records.values()) != totals["cpu"]):
        raise ValueError("measurement schedule or cost mismatch")
    expected.update({(meter / name).as_posix(): records[name]["sha256"] for name in names})
    if expected != complete:
        raise ValueError("incomplete measurement chain")
    consume(meter, cfg, old, new, tasks, records, spectra)
    if set(spectra) != set(map(tuple, selected)):
        raise ValueError("changed union")
    result = dict(ids=old["ids"], targets=old["targets"], selected=selected,
                  observations=np.stack([spectra[tuple(k)] for k in selected]))
    for policy in POLICIES:
        actions, scores = rank(old["parent"], old["targets"], old["add"], new[policy], spectra)
        if policy in replay:
            np.testing.assert_array_equal(actions, replay[policy])
        result["action/" + policy] = actions
        result["margin/" + policy] = scores
    output = root / "decisions.npz"
    save(output, **result)
    write(root / "sparse.json", dict(decision_lock=pin, measurements=digest(done), decisions=digest(output),
                                    points_per_policy_per_family=68, requests=old["targets"].size,
                                    physical_comparison=None))
    print("PASS sparse choices only", digest(output))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or Path(sys.prefix).name != "meep_env" or not __debug__:
        raise RuntimeError("expected Ubuntu meep_env and a measurement directory with optional lock digest")
    run(Path(sys.argv[1]), *sys.argv[2:])

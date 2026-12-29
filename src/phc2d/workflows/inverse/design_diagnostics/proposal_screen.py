"""EXP-INV-155 development screen. No solver calls, no inferred dense labels."""

from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import yaml

from .direction_scores import margins, paired
from .edit_direction import digest, verify
from .fresh_measurements import load
from .online_parent import read, write
from .proposal_decisions import METER, POLICIES, rank

CHOICES = "08baacdb8858d3bf250723ac661aba0cd140a4c6275fcc3abf0d1a93d188da5d"
PRIOR = Path("runs/20261215/EXP-INV-144_202612152355")
KNOWN = {
    "results.json": "ea8bf6dc95d502ac55814739fbab4a5891babdb0b441e7a6622283310b648532",
    "arm3/identity.json": "29c928bfd2a7de833c242bb760c7502a2cc15f63df33ce29bc97ea6b905faf57",
    "arm4/identity.json": "0b1ee14867396b863115adf17965476954eb5b78d7fc6709a70859730eba8a2b",
}
SEED = 202612161553


def reference(old, new, selected):
    """Identify cached children by family, direction, site and geometry."""
    prior = read(PRIOR / "results.json")
    cache = {}
    for i, d, s in selected:
        if s >= 2:
            continue
        key = (int(i), int(1 + d * 18 + s))
        if old["add"][i] == (d == 0):
            np.testing.assert_array_equal(new["banks"][i, d, s], old["cells"][i, 2 - s])
            cache[key] = "143"
        elif old["ids"][i] == prior["family"]:
            arm = str(4 - s)
            folder = PRIOR / ("arm" + arm)
            mask = new["banks"][i, d, s]
            if sha256(mask.tobytes()).hexdigest() != read(folder / "identity.json")["mask_sha256"]:
                raise ValueError("144 mask mismatch")
            verify({folder / "refined_spectrum.npz": prior["results"][arm]["sha"]})
            cache[key] = "144"
    if list(cache.values()).count("143") != 92 or list(cache.values()).count("144") != 2:
        raise ValueError("wrong reference coverage")
    return cache


def order(ids, available, cached, actions, values, parent_status):
    """Prioritize whole comparisons, including negative or unchanged counterparts."""
    n = len(ids)
    if (
        actions.shape != values.shape
        or actions.shape[1:] != (n, 2)
        or parent_status.shape != (n, 2)
        or not np.isfinite(values).all()
        or not set(cached) <= available
    ):
        raise ValueError("bad screen")
    high = (values > 0).any(0) | (parent_status == "hit")
    priority = {k: 2 for k in available - set(cached)}
    for method, i, t in np.ndindex(actions.shape):
        a = int(actions[method, i, t])
        if not a or (i, a) in cached:
            continue
        if (i, a) not in priority:
            raise ValueError("unavailable edit")
        priority[i, a] = min(priority[i, a], 0 if high[i, t] else 1)
    rng = np.random.default_rng(SEED)
    tie = {k: j for j, k in enumerate(map(tuple, rng.permutation(sorted(priority))))}
    keys = sorted(priority, key=lambda k: (priority[k], tie[k]))
    return [dict(family=int(ids[i]), action=a, phase=priority[i, a]) for i, a in keys]


def analyze(old, new, design, data, cached):
    for key in ("targets", "ids"):
        np.testing.assert_array_equal(old[key], data[key])
    np.testing.assert_array_equal(design["selected"], data["selected"])
    spectra = dict(zip(map(tuple, data["selected"]), data["observations"], strict=True))
    available = {(int(i), int(1 + d * 18 + s)) for i, d, s in data["selected"]}
    if len(spectra) != len(available) or len(available) != 348:
        raise ValueError("duplicate or missing observation")
    n = len(old["ids"])
    draws = np.random.default_rng(SEED).integers(n, size=(10000, n))
    parent = margins(old["edges"][:, :1], old["targets"])[:, :, 0]
    err = old["error"][:, 0:1]
    status = np.where(parent > err, "hit", np.where(parent < -err, "miss", "unresolved"))
    scores, actions, summary = {}, {}, {}
    for policy in POLICIES:
        a, m = rank(old["parent"], old["targets"], old["add"], new[policy], spectra)
        np.testing.assert_array_equal(a, data["action/" + policy])
        np.testing.assert_array_equal(m, data["margin/" + policy])
        scores[policy], actions[policy] = m.max(2), a
    baseline = scores["broad"]
    for policy, v in scores.items():
        a = actions[policy]
        positive = v > 0
        extra = (a > 0) & ((a - 1) % 18 >= 2)
        summary[policy] = dict(
            versus_broad=paired(v - baseline, draws),
            changed=int((a != actions["broad"]).sum()),
            positive=int(positive.sum()),
            gained=int((positive & (baseline <= 0)).sum()),
            lost=int((~positive & (baseline > 0)).sum()),
            new_site_selected=int(extra.sum()),
            new_site_positive_on_parent_miss=int((extra & positive & (status == "miss")).sum()),
        )
    tasks = order(
        old["ids"],
        available,
        cached,
        np.stack(list(actions.values())),
        np.stack(list(scores.values())),
        status,
    )
    rows = []
    for i, t in np.ndindex(n, 2):
        rows.append(
            dict(
                family=int(old["ids"][i]),
                target=float(old["targets"][i, t]),
                parent=status[i, t].item(),
                policies={
                    p: dict(action=int(actions[p][i, t]), sparse=float(scores[p][i, t]))
                    for p in POLICIES
                },
            )
        )
    return dict(summary=summary, requests=rows, dense_queue=tasks, confirmed_comparison=None)


def run(root, pin=None):
    meter = root / "measurements"
    lock = root / "screen_lock.json"
    paths = {
        root / "decision_lock.json": CHOICES,
        meter / "lock.json": METER,
        **{PRIOR / k: v for k, v in KNOWN.items()},
    }
    verify(paths)
    for path in (root / "decision_lock.json", meter / "lock.json"):
        verify(read(path))
    cfg = yaml.safe_load((meter / "config.resolved.yaml").read_bytes())
    old, new = load(Path(cfg["observations"])), load(root / "proposals.npz")
    design = load(meter / "design.npz")
    cached = reference(old, new, design["selected"])
    if pin is None:
        if (meter / "started.json").exists() or (root / "decisions.npz").exists():
            raise ValueError("too late to register")
        paths[Path(__file__)] = digest(Path(__file__))
        write(lock, {p.resolve().relative_to(Path.cwd()).as_posix(): v for p, v in paths.items()})
        print("Frozen 46 parents and 94 archived children. 254 pending. No solver.", digest(lock))
        return
    verify({lock: pin})
    verify(read(lock))
    if any((meter / f).exists() for f in ("STOP.json", "PAUSE")):
        raise ValueError("paused")
    meta = read(root / "sparse.json")
    if meta["decision_lock"] != CHOICES or meta["requests"] != 92:
        raise ValueError("wrong source")
    verify({meter / "done.json": meta["measurements"], root / "decisions.npz": meta["decisions"]})
    verify(read(meter / "done.json"))
    result = analyze(old, new, design, load(root / "decisions.npz"), cached)
    result.update(lock=pin, sparse=digest(root / "sparse.json"), bootstrap_seed=SEED, draws=10000)
    write(root / "screen.json", result)
    print("PASS sparse development only", digest(root / "screen.json"))


if __name__ == "__main__":
    if not __debug__ or Path(sys.prefix).name != "meep_env" or len(sys.argv) not in (2, 3):
        raise RuntimeError("expected Ubuntu meep_env, run directory and optional lock digest")
    run(Path(sys.argv[1]), *sys.argv[2:])

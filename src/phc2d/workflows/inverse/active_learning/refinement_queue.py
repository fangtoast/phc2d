"""Share frozen MPB refinement candidates across independent worker allocations.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import time
from pathlib import Path

from phc2d.workflows.inverse.active_learning.refinement_batch import run as run_pack


def _manifest_digest(inputs: Path) -> str:
    return hashlib.sha256((inputs / "manifest.json").read_bytes()).hexdigest()


def initialize(inputs: Path, queue: Path, *, lower_band: int, frequency: float) -> dict:
    """Freeze a new queue before workers start; never replace existing work."""
    manifest = json.loads((inputs / "manifest.json").read_text(encoding="utf8"))
    rows = manifest["candidates"]
    if (not rows or manifest["lower_band"] != lower_band or not math.isfinite(frequency)
            or [row["index"] for row in rows] != list(range(len(rows)))):
        raise ValueError("invalid refinement queue inputs")
    queue.mkdir(parents=True, exist_ok=False)
    (queue / "claims").mkdir()
    (queue / "results").mkdir()
    identity = {"schema": "phc2d.refine_queue.v1", "manifest_sha256": _manifest_digest(inputs),
                "count": len(rows), "lower_band": lower_band, "frequency": frequency}
    (queue / "identity.json").write_text(json.dumps(identity, indent=2), encoding="utf8")
    return identity


def _identity(inputs: Path, queue: Path) -> dict:
    identity = json.loads((queue / "identity.json").read_text(encoding="utf8"))
    if identity.get("schema") != "phc2d.refine_queue.v1" or identity["manifest_sha256"] != _manifest_digest(inputs):
        raise ValueError("refinement queue identity mismatch")
    return identity


def work(inputs: Path, queue: Path, *, workers: int) -> dict:
    """Atomically claim each candidate once; abandoned claims require explicit recovery."""
    identity = _identity(inputs, queue)
    if workers < 1:
        raise ValueError("workers must be positive")

    def consume() -> int:
        count = 0
        for index in range(identity["count"]):
            claim = queue / "claims" / f"candidate_{index:04d}"
            try:
                claim.mkdir()
            except FileExistsError:
                continue
            started = time.time()
            tick = time.monotonic()
            try:
                result = run_pack(inputs, queue / "results", start=index, stop=index + 1,
                                  workers=1, lower_band=identity["lower_band"], frequency=identity["frequency"])
                row = result["candidates"][0]
            except Exception as exc:
                row = {"index": index, "status": "failed", "error": f"{type(exc).__name__}: {exc}"}
            row = {**row, "started_unix": started, "elapsed_seconds": time.monotonic() - tick}
            temporary = claim / "outcome.tmp"
            temporary.write_text(json.dumps(row, indent=2), encoding="utf8")
            os.replace(temporary, claim / "outcome.json")
            count += 1
        return count

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        claimed = sum(executor.map(lambda _: consume(), range(workers)))
    return {"claimed_by_worker": claimed, **status(inputs, queue)}


def status(inputs: Path, queue: Path) -> dict:
    """Report complete, failed, in-flight or abandoned, and unclaimed candidates."""
    identity = _identity(inputs, queue)
    counts = {"unclaimed": 0, "claimed_without_outcome": 0, "completed": 0, "failed": 0}
    for index in range(identity["count"]):
        claim = queue / "claims" / f"candidate_{index:04d}"
        if not claim.is_dir():
            counts["unclaimed"] += 1
        elif not (claim / "outcome.json").is_file():
            counts["claimed_without_outcome"] += 1
        else:
            outcome = json.loads((claim / "outcome.json").read_text(encoding="utf8"))
            if outcome.get("index") != index or outcome.get("status") not in ("completed", "failed"):
                raise ValueError(f"invalid queue outcome for candidate {index}")
            counts[outcome["status"]] += 1
    return {"count": identity["count"], **counts}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--lower-band", type=int, required=True)
    init.add_argument("--frequency", type=float, required=True)
    worker = sub.add_parser("work")
    worker.add_argument("--workers", type=int, required=True)
    sub.add_parser("status")
    for command in (init, worker, sub.choices["status"]):
        command.add_argument("--inputs", type=Path, required=True)
        command.add_argument("--queue", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "init":
        result = initialize(args.inputs, args.queue, lower_band=args.lower_band, frequency=args.frequency)
    elif args.command == "work":
        result = work(args.inputs, args.queue, workers=args.workers)
    else:
        result = status(args.inputs, args.queue)
    print(json.dumps(result))
    if args.command == "work" and result["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

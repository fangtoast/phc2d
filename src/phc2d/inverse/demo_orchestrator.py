"""Run configured diffusion-demo stages with conservative resource reservations.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

import yaml


ALLOWED_STAGES = frozenset({"geometry", "geometry-audit", "train", "sample", "select", "random", "labels", "coarse", "select-refine", "reference", "refine", "refine-selected", "report", "report-selected", "summary"})


def _digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _save(path: Path, value: dict[str, Any]) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _stage_outputs_valid(action: str, outputs: list[Path]) -> bool:
    if any(not path.is_file() for path in outputs):
        return False
    if action in {"labels", "coarse"}:
        path = next((item for item in outputs if item.name in {"labels.json", "scores.json"}), None)
        if path is None:
            return False
        rows = json.loads(path.read_text(encoding="utf-8"))
        identity_path = path.parent / "identity.json"
        if not identity_path.is_file():
            return False
        identity = json.loads(identity_path.read_text(encoding="utf-8"))
        expected = len(identity["indices"]) if action == "labels" else int(identity["count"])
        return len(rows) == expected and len({row.get("sample_id") for row in rows}) == expected and all(
            row.get("status") == "solver_execution_failed"
            or (row.get("status") == "computed" and "gap" in row)
            for row in rows
        )
    if action == "select-refine":
        path = next((item for item in outputs if item.name == "selection.json"), None)
        return path is not None and isinstance(json.loads(path.read_text(encoding="utf-8"))["selected"], list)
    if action == "select":
        path = next((item for item in outputs if item.name == "selection.json"), None)
        return path is not None and json.loads(path.read_text(encoding="utf-8"))["selected_count"] >= 0
    return True


def run_pipeline(config_path: Path) -> dict[str, Any]:
    """Lock one orchestration identity and execute its configured stages."""
    if os.name != "posix" or not hasattr(os, "sched_setaffinity"):
        raise RuntimeError("budgeted demo orchestration requires Linux CPU affinity")
    import fcntl

    config_path = config_path.resolve()
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    root = Path(config["run_directory"]).resolve()
    root.parent.mkdir(parents=True, exist_ok=True)
    with root.with_name(root.name + ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("another orchestrator owns this run") from exc
        return _run_pipeline_unlocked(config_path)


def _run_pipeline_unlocked(config_path: Path) -> dict[str, Any]:
    """Run an explicitly enumerated stage list without exceeding reserved resource limits.

    Linux CPU affinity and single-card visibility bound the process group. If the
    supervisor disappears during a stage, its full reservation remains charged.
    """
    if os.name != "posix" or not hasattr(os, "sched_setaffinity"):
        raise RuntimeError("budgeted demo orchestration requires Linux CPU affinity")
    config_path = config_path.resolve()
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    stages = config["stages"]
    if not stages or len({item["id"] for item in stages}) != len(stages):
        raise ValueError("stages must have unique IDs and be nonempty")
    budget = config["budget"]
    cpu_limit = float(budget["cpu_core_hours"]) * 3600
    gpu_limit = float(budget["gpu_hours"]) * 3600
    if cpu_limit <= 0 or gpu_limit < 0:
        raise ValueError("invalid resource budget")
    root = Path(config["run_directory"]).resolve()
    root.mkdir(parents=True, exist_ok=True)
    ledger_path = root / "orchestration.json"
    identity = _digest(config_path)
    if ledger_path.exists():
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        if ledger["config_sha256"] != identity:
            raise ValueError("existing orchestration config identity differs")
        if ledger.get("running"):
            running = ledger["running"]
            receipt_path = root / f"{running['stage']}.receipt.json"
            if not receipt_path.exists():
                raise RuntimeError("previous stage has uncertain process state; reconcile its PID before resuming")
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            ledger["running"] = None
            ledger["status"] = "partial"
            ledger["last_failure"] = {"stage": running["stage"], "exit_code": receipt["exit_code"],
                                      "elapsed_seconds": receipt["elapsed_seconds"], "reservation_retained": True}
            _save(ledger_path, ledger)
    else:
        if any(root.iterdir()):
            raise ValueError("nonempty run directory has no orchestration ledger")
        ledger = {"config_sha256": identity, "cpu_seconds": 0.0, "gpu_seconds": 0.0,
                  "completed": {}, "running": None, "status": "running"}
        _save(ledger_path, ledger)
    available_cores = sorted(os.sched_getaffinity(0))
    for stage in stages:
        stage_id = str(stage["id"])
        action = str(stage["action"])
        if action not in ALLOWED_STAGES or not stage_id.replace("-", "").replace("_", "").isalnum():
            raise ValueError(f"invalid stage identity or action: {stage_id}")
        outputs = [Path(value) for value in stage["outputs"]]
        if not outputs:
            raise ValueError(f"stage {stage_id} must declare output files")
        if stage_id in ledger["completed"]:
            if {str(path): _digest(path) for path in outputs} != ledger["completed"][stage_id]:
                raise ValueError(f"completed stage output changed: {stage_id}")
            continue
        timeout = float(stage["timeout_seconds"])
        cpu_slots = int(stage["cpu_slots"])
        gpu_slots = int(stage.get("gpu_slots", 0))
        if timeout <= 0 or cpu_slots < 1 or cpu_slots > len(available_cores) or gpu_slots not in (0, 1):
            raise ValueError(f"invalid stage resources: {stage_id}")
        # Shorten a stage's allowance to the remaining budget when needed.
        timeout = min(timeout, (cpu_limit - ledger["cpu_seconds"]) / cpu_slots - 2.0)
        if gpu_slots:
            timeout = min(timeout, (gpu_limit - ledger["gpu_seconds"]) / gpu_slots - 2.0)
        if timeout <= 0:
            ledger["status"] = "budget_exhausted"
            _save(ledger_path, ledger)
            return ledger
        # Two extra seconds account for termination and wait after timeout.
        reservation = timeout + 2.0
        cpu_reservation = cpu_slots * reservation
        gpu_reservation = gpu_slots * reservation
        arguments = [str(value) for value in stage.get("args", [])]
        if action == "train" and "--resume" not in arguments:
            output = Path(arguments[arguments.index("--output") + 1])
            if (output / "checkpoint_last.pt").exists():
                arguments.append("--resume")
        environment = os.environ.copy()
        environment.update({name: "1" for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")})
        environment["CUDA_VISIBLE_DEVICES"] = str(config.get("cuda_visible_device", "0"))
        command = [sys.executable, "-c", "from phc2d.cli import main; main()", "inverse", "diffusion-demo", action, *arguments]
        receipt_path = root / f"{stage_id}.receipt.json"
        receipt_path.unlink(missing_ok=True)
        watchdog = [sys.executable, "-m", "phc2d.inverse.demo_watchdog", "--timeout", str(timeout),
                    "--receipt", str(receipt_path), "--", *command]
        ledger["cpu_seconds"] += cpu_reservation
        ledger["gpu_seconds"] += gpu_reservation
        ledger["running"] = {"stage": stage_id, "cpu_reservation": cpu_reservation,
                             "gpu_reservation": gpu_reservation, "pid": None}
        _save(ledger_path, ledger)
        started = time.monotonic()
        with (root / f"{stage_id}.log").open("a", encoding="utf-8") as log:
            process = subprocess.Popen(watchdog, stdout=log, stderr=subprocess.STDOUT, env=environment,
                                       start_new_session=True,
                                       preexec_fn=lambda: os.sched_setaffinity(0, set(available_cores[:cpu_slots])))
            ledger["running"]["pid"] = process.pid
            _save(ledger_path, ledger)
            process.wait()
        if not receipt_path.exists():
            ledger["status"] = "partial"
            ledger["last_failure"] = {"stage": stage_id, "reason": "watchdog_receipt_missing"}
            _save(ledger_path, ledger)
            return ledger
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        exit_code = int(receipt["exit_code"])
        elapsed = min(time.monotonic() - started, reservation)
        ledger["cpu_seconds"] -= cpu_reservation - cpu_slots * elapsed
        ledger["gpu_seconds"] -= gpu_reservation - gpu_slots * elapsed
        ledger["running"] = None
        if exit_code != 0 or not _stage_outputs_valid(action, outputs):
            ledger["status"] = "partial"
            ledger["last_failure"] = {"stage": stage_id, "exit_code": exit_code, "elapsed_seconds": elapsed}
            _save(ledger_path, ledger)
            return ledger
        ledger["completed"][stage_id] = {str(path): _digest(path) for path in outputs}
        ledger["status"] = "running"
        _save(ledger_path, ledger)
    ledger["status"] = "complete"
    _save(ledger_path, ledger)
    return ledger

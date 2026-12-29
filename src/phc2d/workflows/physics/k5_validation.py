"""Frozen development-only inputs shared by Bloch validation studies."""

import json
import subprocess
from datetime import datetime
from pathlib import Path

import yaml

from phc2d.hpc import sha256_file


def load_validation(path):
    import h5py

    config = yaml.safe_load(Path(path).read_text(encoding="utf8"))
    source = yaml.safe_load(Path(config["source"]).read_text(encoding="utf8"))
    dataset = source["dataset"]
    if sha256_file(Path(dataset["path"])) != dataset["expected_dataset_sha256"]:
        raise ValueError("K5 source hash mismatch")
    with h5py.File(dataset["path"]) as f:
        idx = f["idx_val"][:]
        truth = f["Wh"][idx]
        k = f["k_points"][:]
    config.update(dataset=dataset, train_size=source["training"]["train_size"])
    return config, idx, truth, k


def start_run(config):
    now = datetime.now()
    root = (
        Path("runs")
        / now.strftime("%Y%m%d")
        / (config["experiment_id"] + now.strftime("_%Y%m%d%H%M"))
    )
    root.mkdir(parents=True)
    (root / "config.resolved.yaml").write_text(yaml.safe_dump(config))
    (root / "run.meta.json").write_text(
        json.dumps(
            dict(
                started=now.isoformat(),
                commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                sources={
                    p.name: sha256_file(p)
                    for p in [
                        *Path(__file__).parent.glob("*.py"),
                        Path("src/phc2d/solvers/full_cell.py"),
                        Path("src/phc2d/physics/anisotropic_bloch_pwe.py"),
                    ]
                },
            )
        )
    )
    print(root, flush=True)
    return root


def gaps(w):
    return w[..., 1:].min(axis=-2) - w[..., :-1].max(axis=-2)


def pool_cpu_seconds(pool):
    """Combined WSL process CPU, including completed children."""
    import resource
    import os
    import time

    cpu = time.process_time()
    for worker in pool._pool:
        fields = Path(f"/proc/{worker.pid}/stat").read_text().split()
        cpu += sum(map(int, fields[13:15])) / os.sysconf("SC_CLK_TCK")
    prev = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu += prev.ru_utime + prev.ru_stime
    return cpu

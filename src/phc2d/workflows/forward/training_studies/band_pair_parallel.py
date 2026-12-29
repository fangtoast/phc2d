"""Execute independent paired training jobs and join only verified validation replays."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from time import perf_counter

import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.training.history import write_history
from phc2d.runs.core import (
    ensure_figures_dir,
    write_json,
    write_metrics,
    write_resolved_config,
    write_results,
    write_run_meta,
)
from phc2d.workflows.forward.training_studies.band_pair_campaign import (
    assess,
    campaign_arms,
    campaign_result,
    candidate_arms,
    check_arm,
    contrast,
    history_row,
    load_reference,
    run_arm,
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def tasks(cfg, phase):
    """Resolve the protocol before assigning array indices, independent of YAML key order."""
    rules = cfg["campaign"]
    pilot_arms, repeat_arms = campaign_arms(cfg)
    if phase == "pilot":
        return [(rules["pilot_seed"], arm) for arm in pilot_arms]
    if phase == "confirmation":
        return [(seed, arm) for seed in rules["confirmation_seeds"] for arm in repeat_arms]
    raise ValueError("invalid phase")


def array_concurrency(cfg, count):
    """The six-arm repeats may queue more tasks than available GPUs."""
    limit = cfg["parallel"].get("max_parallel")
    if type(limit) is not int or not 1 <= limit <= 8:
        raise ValueError("max_parallel must be an integer between 1 and 8")
    if count > limit and cfg["experiment_id"] not in {
        "EXP-FWD-045", "EXP-FWD-046", "EXP-FWD-050"
    }:
        raise ValueError("invalid parallel task list")
    return min(count, limit)


def prepare(profile, suite):
    job = yaml.safe_load(profile.read_text(encoding="utf-8"))
    base = Path(job["base"])
    if file_sha256(base) != job["base_sha256"]:
        raise ValueError("base config differs from frozen protocol")
    cfg = yaml.safe_load(base.read_text(encoding="utf-8"))
    cfg["parallel"] = job
    rules = cfg["campaign"]
    rules["gpu_name"] = job["gpu_name"]
    for phase in ("pilot", "confirmation"):
        group = tasks(cfg, phase)
        array_concurrency(cfg, len(group))
        if len(group) != len(set(group)):
            raise ValueError("invalid parallel task list")
        if len(group) * job["minutes_per_task"] > 60 * rules[phase + "_hours"]:
            raise ValueError("GPU budget exceeded")
    suite.mkdir(parents=True, exist_ok=False)
    snapshot = write_resolved_config(suite, yaml.safe_dump(cfg, sort_keys=True))
    ensure_figures_dir(suite)
    write_run_meta(
        suite,
        dict(
            experiment_id=cfg["experiment_id"],
            gpu=job["gpu_name"],
            torch=job["torch"],
            config_sha256=file_sha256(snapshot),
            split="validation",
            test_executed=False,
        ),
    )
    return cfg


def verified_config(suite):
    snapshot = suite / "config.resolved.yaml"
    meta = read(suite / "run.meta.json")
    if meta["git_commit"] != os.environ["PHC2D_DEPLOYED_GIT_COMMIT"] or meta[
        "config_sha256"
    ] != file_sha256(snapshot):
        raise ValueError("deployment or campaign changed")
    return yaml.safe_load(snapshot.read_text(encoding="utf-8"))


def require_pilot(cfg, suite):
    pilot = str(cfg["campaign"]["pilot_seed"])
    eligible = read(suite / "metrics.json")[pilot]["eligible"]
    if (not eligible or not set(eligible).issubset(candidate_arms(cfg["campaign"]))
            or (suite / "results.json").exists()):
        raise ValueError("confirmation requires a qualifying pilot")


def worker(suite, phase, index):
    import fcntl
    import torch

    cfg = verified_config(suite)
    if phase == "confirmation":
        require_pilot(cfg, suite)
    work = tasks(cfg, phase)
    if not 0 <= index < len(work):
        raise ValueError("invalid task index")
    seed, arm = work[index]
    dest = suite / f"seed_{seed}" / arm
    job = cfg["parallel"]
    if (
        os.environ["PHC2D_CLUSTER_ID"] != "paracloud_" + job["platform"]
        or torch.cuda.get_device_name(0) != job["gpu_name"]
        or str(torch.__version__) != job["torch"]
    ):
        raise ValueError("unexpected cluster, GPU or PyTorch")
    torch.backends.cuda.matmul.allow_tf32 = torch.backends.cudnn.allow_tf32 = False
    deadline = perf_counter() + 60 * (job["minutes_per_task"] - job["checkpoint_margin_minutes"])
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "worker.lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (dest / "complete.json").exists():
            raise FileExistsError(f"already assessed {dest}")
        reference, _ = load_reference(cfg)
        result = dest / "results.json"
        info = read(result) if result.exists() else run_arm(cfg, arm, seed, dest, deadline=deadline)
        check_arm(cfg, arm, seed, info, {})
        assess(cfg, dest, info, reference)
        hashes = {
            f: file_sha256(dest / f) for f in ("results.json", "metrics.json", "run.meta.json")
        }
        marker = write_json(
            dest / "complete.tmp", dict(job=os.environ["SLURM_JOB_ID"], hashes=hashes)
        )
        marker.replace(dest / "complete.json")


def collect(cfg, suite, phase):
    """Only merge small records. Checkpoints and spectra are verified on their owning GPU."""
    rules = cfg["campaign"]
    ref = cfg["reference"]
    source = Path(ref["run"]) / "metrics.json"
    if file_sha256(source) != ref["metrics_sha256"]:
        raise ValueError("reference metrics changed")
    frozen = read(source)["frozen"]
    reports, history = {}, []
    phases = ["pilot"]
    if phase == "confirmation":
        require_pilot(cfg, suite)
        phases.append(phase)
    for stage in phases:
        details, summaries = {}, {}
        for seed, arm in tasks(cfg, stage):
            dest = suite / f"seed_{seed}" / arm
            hashes = read(dest / "complete.json")["hashes"]
            for name in ("results.json", "metrics.json", "run.meta.json"):
                if file_sha256(dest / name) != hashes[name]:
                    raise ValueError(f"modified {dest / name}")
            meta = read(dest / "run.meta.json")
            if (
                meta["device_name"] != rules["gpu_name"]
                or meta["torch_version"] != cfg["parallel"]["torch"]
                or meta["git_commit"] != read(suite / "run.meta.json")["git_commit"]
            ):
                raise ValueError(f"mixed platform or source at {dest}")
            info = read(dest / "results.json")
            check_arm(cfg, arm, seed, info, details.setdefault(seed, {}))
            details[seed][arm] = info
            report = read(dest / "metrics.json")
            summaries.setdefault(seed, {})[arm] = report
            history.append(history_row(info, report))
        for seed, metrics in summaries.items():
            reports[str(seed)] = contrast(metrics, frozen, rules)
    write_history(suite / "history.csv", history)
    write_metrics(suite, reports)
    if phase == "pilot" and reports[str(rules["pilot_seed"])]["eligible"]:
        return True
    write_results(suite, campaign_result(rules, reports, len(history)))
    return False


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("suite", type=Path)
    cli.add_argument("phase", choices=["pilot", "confirmation"])
    args = cli.parse_args()
    worker(args.suite, args.phase, int(os.environ["SLURM_ARRAY_TASK_ID"]))

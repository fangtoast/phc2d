"""Submit the paired study on the login host. Poll Slurm without holding a GPU."""

import argparse
import json
import os
import subprocess
import time
from pathlib import Path

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.runs.core import write_json
from phc2d.workflows.forward.training_studies.band_pair_parallel import (
    array_concurrency,
    collect,
    prepare,
    require_pilot,
    tasks,
    verified_config,
)


def excluded_nodes(platform):
    extra = os.environ.get("SBATCH_EXCLUDE", "").strip()
    if platform != "n40":
        return extra
    defaults = ("g0697", "g0952", "g0956", "g0768")
    # Preserve Slurm hostlist expressions such as g[0010,0020].
    missing = [node for node in defaults if node not in extra.split(",")]
    return ",".join(filter(None, [extra, *missing]))


def submit(cfg, suite, phase):
    if phase == "confirmation":
        require_pilot(cfg, suite)
    profile = cfg["parallel"]
    worker = Path("jobs/paracloud_exp_fwd_041.sh")
    count = len(tasks(cfg, phase))
    concurrency = array_concurrency(cfg, count)
    # Some login wrappers ignore the environment setting. Keep the selection in the receipt.
    excluded = excluded_nodes(profile["platform"])
    export = dict(
        PHC2D_SUITE=str(suite),
        PHC2D_STAGE=phase,
        PHC2D_GPU_PLATFORM=profile["platform"],
        PHC2D_SUBMITTED_WORKER_SHA256=file_sha256(worker),
    )
    command = [
        "sbatch",
        "--parsable",
        "--no-requeue",
        *([f"--exclude={excluded}"] if excluded else []),
        "-p",
        profile["partition"],
        "--gres=gpu:1",
        "-c",
        str(profile["cpus_per_task"]),
        "-t",
        str(profile["minutes_per_task"]),
        "-J",
        f"f{cfg['experiment_id'].rsplit('-', 1)[-1]}_{phase}",
        f"--array=0-{count - 1}%{concurrency}",
        "-o",
        str(suite / (phase + "_%A_%a.out")),
        "-e",
        str(suite / (phase + "_%A_%a.err")),
        "--export=ALL," + ",".join(f"{k}={v}" for k, v in export.items()),
        str(worker),
    ]
    receipt = suite / f"submission_{phase}.json"
    if receipt.exists():
        return json.loads(receipt.read_text())["job_id"]
    with receipt.open("x") as stream:
        json.dump(dict(command=command, status="submission_intent"), stream)
    job = subprocess.run(command, capture_output=True, text=True)
    record = dict(command=command, returncode=job.returncode, stdout=job.stdout, stderr=job.stderr)
    job_id = job.stdout.strip().split(";")[0]
    if job.returncode or not job_id.isdecimal():
        write_json(receipt, dict(record, status="check_scheduler"))
        raise RuntimeError(record)
    write_json(receipt, dict(record, status="submitted", job_id=job_id))
    return job_id


def wait_for_array(suite, phase, job_id, count):
    expected = {f"{job_id}_{i}" for i in range(count)}
    for _ in range(120):
        time.sleep(180)
        try:
            status = subprocess.run(
                [
                    "sacct",
                    "-X",
                    "-n",
                    "-P",
                    "-j",
                    job_id,
                    "-o",
                    "JobID%48,State,ExitCode,Elapsed,NodeList",
                ],
                capture_output=True,
                text=True,
                timeout=60,
                check=True,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            print(error, flush=True)
            continue
        (suite / f"{phase}.sacct").write_text(status.stdout)
        rows = [row.split("|") for row in status.stdout.splitlines() if row]
        complete = {r[0] for r in rows if r[1:3] == ["COMPLETED", "0:0"]}
        print(
            time.strftime("%F %T"),
            phase,
            "complete",
            len(complete & expected),
            "/",
            count,
            flush=True,
        )
        if complete == expected:
            return
        if any(
            r[1].split()[0] in {"FAILED", "CANCELLED", "TIMEOUT", "OUT_OF_MEMORY", "NODE_FAIL"}
            for r in rows
        ):
            raise RuntimeError(f"{phase} task failed, inspect accounting and job logs")
    raise TimeoutError(f"{phase} accounting incomplete after 120 polls")


def main():
    import fcntl

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("suite", type=Path)
    cli.add_argument(
        "--profile", type=Path, help="Initialize a new suite. Omit to resume monitoring."
    )
    args = cli.parse_args()
    os.environ["PHC2D_DEPLOYED_GIT_COMMIT"] = Path("DEPLOYED_GIT_COMMIT").read_text().strip()
    suite = args.suite.resolve()
    if args.profile:
        prepare(args.profile, suite)
    with (suite / "run.log").open("a") as log:
        fcntl.flock(log, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for phase in ("pilot", "confirmation"):
            if (suite / "results.json").exists():
                break
            cfg = verified_config(suite)
            jobs = tasks(cfg, phase)
            job_id = submit(cfg, suite, phase)
            print(time.strftime("%F %T"), phase, job_id, jobs, file=log, flush=True)
            wait_for_array(suite, phase, job_id, len(jobs))
            advance = collect(verified_config(suite), suite, phase)
            print(time.strftime("%F %T"), phase, "continue", advance, file=log, flush=True)
            if not advance:
                break


if __name__ == "__main__":
    main()
